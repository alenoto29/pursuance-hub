#!/usr/bin/env python3
"""01_build_report.py — Step 1 della pipeline work/seo/costanti.

Legge:
  - CSV costanti WP (path da config.yaml)
  - Snapshot ARERA in work/seo/arera/[date]/ (4 file)

Produce:
  - work/seo/costanti/output/[date]/report.json
  - work/seo/costanti/output/[date]/report.md

Schema report.json:
  {
    "metadata": {...},
    "summary": {"changed": N, "added": N, "removed": N, "unchanged": N, "anomalie": N, "coverage": 0.XX},
    "changed":   [...],
    "added":     [...],
    "removed":   [...],
    "unchanged": [...],
    "anomalie":  [...]
  }
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# Make lib/ importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lib import arera_parsers, costanti_io, price_format, text_match  # noqa: E402
from lib.text_match import precompute_tokens, score_match_cached  # noqa: E402

REPO_ROOT = ROOT.parent.parent


def load_config(config_path: Path) -> dict:
    """Minimal YAML loader (no PyYAML dependency). Handles only our config."""
    cfg: dict = {}
    stack: list[tuple[int, dict]] = [(-1, cfg)]
    for raw in config_path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1] if stack else cfg
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip()
            # Strip inline comment (everything after #, but not inside quotes)
            if "#" in val and not val.startswith(('"', "'")):
                val = val.split("#", 1)[0].strip()
            val = val.strip('"').strip("'")
            if not val:
                new_dict: dict = {}
                parent[key] = new_dict
                stack.append((indent, new_dict))
            else:
                # Try to parse as number
                try:
                    if "." in val or "e" in val.lower():
                        parent[key] = float(val)
                    else:
                        parent[key] = int(val)
                except ValueError:
                    parent[key] = val
    return cfg


def apply_skip_rules(
    offers: list[dict],
    min_ccv: float,
    min_fascia: float,
    max_gas_price: float | None = None,
    max_luce_price: float | None = None,
) -> tuple[list[dict], list[dict]]:
    """Apply R1/R2/R3/FLAT skip rules per ADR `2026-05-19_costanti-skip-rules-ccv-fascia.md`.

    - FLAT (TIPO_OFFERTA=03): always skipped (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`).
    - R1: CCV annuale < min_ccv → skipped (tutte: fisse + variabili).
    - R2: prezzo componente fascia minimo < min_fascia → skipped SOLO se tipo=fissa.
      R2-exc: variabili NON soggette a R2 (spread basso intrinseco).
    - R3: prezzo componente fascia MASSIMO oltre soglia assoluta → skipped SOLO se tipo=fissa
      (offerte civetta PLACET con prezzo gonfiato, es. gas 4 €/Smc). Soglia per commodity:
      max_gas_price (€/Smc) per GAS, max_luce_price (€/kWh) per luce/NRJ.
      R3-exc: variabili NON soggette (alpha = spread su PUN/PSV, non prezzo assoluto).
      Soglia None = R3 disattivata per quella commodity.

    CCV None / fascia None = no signal → not skipped.

    Returns (kept_offers, skipped_entries).
    """
    kept: list[dict] = []
    skipped: list[dict] = []

    def summary_fields(o: dict) -> dict:
        return {
            "fornitore": o.get("supplier_name") or o.get("piva", ""),
            "nome_offerta": o.get("nome_offerta", ""),
            "cod_offerta": o.get("cod_offerta", ""),
            "commodity": o.get("commodity", ""),
            "segmento": o.get("segmento", ""),
            "tipo_offerta": o.get("tipo_offerta", ""),
        }

    for o in offers:
        tipo = (o.get("tipo_offerta") or "").lower()

        # FLAT skip (ADR flat-skip-dual-ignore)
        if tipo == "flat":
            skipped.append({**summary_fields(o), "reason": "flat_not_supported"})
            continue

        # R1: CCV annuale < min_ccv (tutte offerte)
        qf = extract_quota_fissa(o)
        if qf is not None and qf < min_ccv:
            skipped.append({
                **summary_fields(o),
                "reason": "ccv_below_threshold",
                "ccv_annuale": qf,
                "threshold": min_ccv,
            })
            continue

        # R2/R3: prezzo fascia min/max fuori soglia (SOLO fisse). Exc: variabili pass.
        if tipo == "fissa":
            fasce = components_by_fascia(o)
            fascia_prices = [c["prezzo"] for c in fasce.values() if c.get("prezzo") is not None]
            if fascia_prices:
                # R2: prezzo minimo sotto soglia (componente quasi-zero).
                min_price = min(fascia_prices)
                if min_price < min_fascia:
                    skipped.append({
                        **summary_fields(o),
                        "reason": "fascia_below_threshold",
                        "min_fascia_price": min_price,
                        "threshold": min_fascia,
                    })
                    continue
                # R3: prezzo massimo oltre soglia assoluta (offerta civetta).
                comm = (o.get("commodity") or "").upper()
                ceiling = max_gas_price if comm == "GAS" else max_luce_price
                if ceiling is not None:
                    max_price = max(fascia_prices)
                    if max_price > ceiling:
                        skipped.append({
                            **summary_fields(o),
                            "reason": "price_above_ceiling",
                            "max_fascia_price": max_price,
                            "threshold": ceiling,
                        })
                        continue

        kept.append(o)

    return kept, skipped


def resolve_snapshot(arera_dir: Path, date_arg: str | None, default: str) -> str:
    """Pick snapshot date: CLI > config default > latest dir in arera_dir."""
    if date_arg:
        return date_arg
    if default:
        return default
    dates = sorted(
        p.name for p in arera_dir.iterdir()
        if p.is_dir() and p.name[:4].isdigit()
    )
    if not dates:
        raise FileNotFoundError(f"Nessun snapshot in {arera_dir}")
    return dates[-1]


def pick_primary_component(offer: dict) -> dict | None:
    """Return the 'main' volumetric component (kWh/Smc) from an ARERA offer.

    Per MLIBERO XML: primo componente con macroarea 'Corrispettivo energia/gas'
    oppure 'Spread indicizzato'.
    Per PLACET CSV: il primo componente con um €/kWh o €/Smc.
    """
    for c in offer["components"]:
        if c["um"] in ("€/kWh", "€/Smc"):
            return c
    return None


def components_by_fascia(offer: dict) -> dict[str, dict]:
    """Group offer components by fascia key. Only volumetric (€/kWh or €/Smc).

    For gas (single-fascia) returns {"unica": comp}.
    For light returns {"F1": comp, "F2": comp, ...} or {"F0": comp}.
    """
    out: dict[str, dict] = {}
    for c in offer["components"]:
        if c["um"] not in ("€/kWh", "€/Smc"):
            continue
        fascia = c["fascia"] or "unica"
        if fascia == "—":
            fascia = "unica"
        if fascia not in out:  # first wins
            out[fascia] = c
    return out


def extract_quota_fissa(offer: dict) -> float | None:
    """Return €/anno quota fissa from offer components, or None."""
    for c in offer["components"]:
        if c["um"] == "€/anno" and c["prezzo"] is not None:
            return c["prezzo"]
    return None


def build_costanti_map(rows: list[list[str]]) -> dict[tuple[str, str], dict]:
    """Build {(provider_simplified, commodity, nn): entry} from CSV WP rows.

    entry = {
        "provider": "a2a",
        "commodity": "NRJ",
        "nn": "02",
        "fornitore_display": "A2A Energia",
        "nome_offerta": "A2A PLACET FISSA Luce Domestico",
        "nome_norm": "a2a placet fissa",
        "fasce": {
            "F1": {"row_idx": 42, "title": "IT_a2a_NRJ_02_F1_Prezzo",
                    "content_k": "0,19100 €/kWh", "value": 0.19100, "kind": "fisso"},
            ...
        },
        "quota_fissa": 144.0 or None,
        "ccv_raw": "144 €",
    }
    """
    result: dict[tuple[str, str, str], dict] = {}
    for idx, row in enumerate(rows):
        title = row[costanti_io.COL_TITLE_PRICE].strip()
        parsed = costanti_io.parse_title(title)
        if not parsed or parsed["side"] != "Prezzo":
            continue
        key = (parsed["provider"], parsed["commodity"], parsed["nn"])
        content_k = row[costanti_io.COL_K].strip()
        value, kind, _unit = price_format.parse_price(content_k)
        fascia = parsed["fascia"]
        if key not in result:
            nome = row[costanti_io.COL_CONTENT_TEXT].strip()
            ccv_raw = row[costanti_io.COL_CCV_ANN].strip()
            # Extract numeric CCV from "144 €" or "144,00 €"
            ccv_value, _, _ = price_format.parse_price(ccv_raw)
            result[key] = {
                "provider": parsed["provider"],
                "commodity": parsed["commodity"],
                "nn": parsed["nn"],
                "fornitore_display": row[costanti_io.COL_FORNITORE].strip(),
                "nome_offerta": nome,
                "nome_norm": text_match.norm(nome),
                "fasce": {},
                "quota_fissa": ccv_value,
                "ccv_raw": ccv_raw,
            }
        result[key]["fasce"][fascia] = {
            "row_idx": idx,
            "title": title,
            "content_k": content_k,
            "value": value,
            "kind": kind,
        }
    return result


def build_portale_index(offers: list[dict]) -> dict[str, dict[str, list[dict]]]:
    """Index ARERA offers by (commodity, supplier_token) for fast filtered lookup.

    Each offer is augmented with `_cache` (pre-computed tokens) and added to
    one bucket per significant supplier token (>=2 chars). A costanti entry
    is then matched only against offers in the buckets corresponding to its
    own supplier tokens — this prevents false matches across different suppliers.
    """
    idx: dict[str, dict[str, list[dict]]] = {"NRJ": {}, "GAS": {}}
    for o in offers:
        o["_cache"] = precompute_tokens(o["nome_offerta"], o["supplier_name"])
        sup_tokens = o["_cache"]["sup_tok"]
        commodity = o["commodity"]
        # Place offer in every bucket of its supplier's significant tokens
        sig_tokens = {t for t in sup_tokens if len(t) >= 2}
        if not sig_tokens:
            sig_tokens = {"__no_supplier__"}
        for tok in sig_tokens:
            idx[commodity].setdefault(tok, []).append(o)
    return idx


def candidates_for_entry(entry_cache: dict, commodity: str, portale_idx: dict[str, dict[str, list[dict]]]) -> list[dict]:
    """Return ARERA offers matching the entry's supplier (any shared sig token).

    De-duplicates offers that appear in multiple buckets.
    """
    sup_sig = {t for t in entry_cache["sup_tok"] if len(t) >= 2}
    seen: set[int] = set()
    result: list[dict] = []
    bucket_map = portale_idx.get(commodity, {})
    for tok in sup_sig:
        for o in bucket_map.get(tok, []):
            oid = id(o)
            if oid not in seen:
                seen.add(oid)
                result.append(o)
    return result


def classify(
    costanti_map: dict,
    portale_idx: dict[str, dict[str, list[dict]]],
    match_threshold: float,
    anomalia_threshold: float,
    price_tolerance: float,
) -> dict:
    """Run fuzzy matching and classify every costanti entry.

    Returns a dict with keys: changed, added, removed, unchanged, anomalie.
    """
    changed: list[dict] = []
    removed: list[dict] = []
    unchanged: list[dict] = []
    anomalie: list[dict] = []

    matched_portale_ids: set[int] = set()

    # Pre-compute query caches once per costanti entry
    for entry in costanti_map.values():
        entry["_cache"] = precompute_tokens(entry["nome_offerta"], entry["fornitore_display"])

    for key, entry in costanti_map.items():
        q_cache = entry["_cache"]
        candidates = candidates_for_entry(q_cache, entry["commodity"], portale_idx)
        best_score = 0.0
        best_offer: dict | None = None
        for offer in candidates:
            s = score_match_cached(q_cache, offer["_cache"])
            if s > best_score:
                best_score = s
                best_offer = offer

        if best_offer is None or best_score < anomalia_threshold:
            removed.append({
                "provider": entry["provider"],
                "commodity": entry["commodity"],
                "nn": entry["nn"],
                "fornitore": entry["fornitore_display"],
                "nome_offerta": entry["nome_offerta"],
                "title_costanti": next(iter(entry["fasce"].values()))["title"] if entry["fasce"] else "",
                "note": "Nessun match fuzzy sopra soglia",
            })
            continue

        if best_score < match_threshold:
            # Anomalia: low confidence, needs manual review.
            # Mark portale offer as "claimed" so it doesn't end up in `added`.
            matched_portale_ids.add(id(best_offer))
            anomalie.append({
                "score": round(best_score, 3),
                "provider": entry["provider"],
                "commodity": entry["commodity"],
                "nn": entry["nn"],
                "fornitore_costanti": entry["fornitore_display"],
                "nome_costanti": entry["nome_offerta"],
                "fornitore_portale": best_offer["supplier_name"],
                "nome_portale": best_offer["nome_offerta"],
                "cod_offerta_portale": best_offer["cod_offerta"],
                "suggested_action": "review",
            })
            continue

        # Confirmed match → diff fasce
        matched_portale_ids.add(id(best_offer))
        portale_fasce = components_by_fascia(best_offer)
        fasce_diff: dict[str, dict] = {}
        any_changed = False

        for fascia, costanti_val in entry["fasce"].items():
            p_comp = portale_fasce.get(fascia) or portale_fasce.get("unica")
            if p_comp is None:
                continue
            old_val = costanti_val["value"]
            new_val = p_comp["prezzo"]
            if price_format.prices_equal(old_val, new_val, price_tolerance):
                continue
            any_changed = True
            # Determine kind for the NEW value:
            # if portale offer is variabile → variabile_pun/psv; else fisso.
            # Inherit the old kind only when types match.
            portale_is_var = (best_offer["tipo_offerta"] or "").startswith("var")
            if portale_is_var:
                new_kind = "variabile_pun" if entry["commodity"] == "NRJ" else "variabile_psv"
            else:
                new_kind = "fisso"
            fasce_diff[fascia] = {
                "old": old_val,
                "new": new_val,
                "old_raw": costanti_val["content_k"],
                "new_raw": p_comp["prezzo_raw"],
                "delta": (new_val - old_val) if (old_val is not None and new_val is not None) else None,
                "kind": new_kind,
                "row_idx": costanti_val["row_idx"],
                "title": costanti_val["title"],
            }

        # Quota fissa
        new_qf = extract_quota_fissa(best_offer)
        # Bug fix: also trigger when old CCV was empty but ARERA now has a value
        qf_changed = (
            new_qf is not None
            and (entry["quota_fissa"] is None
                 or not price_format.prices_equal(entry["quota_fissa"], new_qf, 0.01))
        )

        # all_fasce: full row_idx map for all fasce (needed for CCV update on all rows)
        all_fasce = {
            fascia: {"row_idx": v["row_idx"], "title": v["title"]}
            for fascia, v in entry["fasce"].items()
        }

        if any_changed or qf_changed:
            changed.append({
                "score": round(best_score, 3),
                "provider": entry["provider"],
                "commodity": entry["commodity"],
                "nn": entry["nn"],
                "fornitore": entry["fornitore_display"],
                "nome_offerta": entry["nome_offerta"],
                "nome_portale": best_offer["nome_offerta"],
                "cod_offerta_portale": best_offer["cod_offerta"],
                "fasce": fasce_diff,
                "all_fasce": all_fasce,
                "quota_fissa_old": entry["quota_fissa"],
                "quota_fissa_new": new_qf if qf_changed else None,
            })
        else:
            unchanged.append({
                "provider": entry["provider"],
                "commodity": entry["commodity"],
                "nn": entry["nn"],
                "fornitore": entry["fornitore_display"],
                "nome_offerta": entry["nome_offerta"],
                "quota_fissa_portale": new_qf,
                "quota_fissa_old": entry["quota_fissa"],
                "fasce": all_fasce,
            })

    # Added: portale offerte not matched (matched_portale_ids contains id()s)
    added: list[dict] = []
    # Flatten unique offers across all supplier buckets
    seen_offer_ids: set[int] = set()
    all_offers: list[dict] = []
    for commodity, buckets in portale_idx.items():
        for _tok, bucket in buckets.items():
            for o in bucket:
                if id(o) not in seen_offer_ids:
                    seen_offer_ids.add(id(o))
                    all_offers.append(o)
    for offer in all_offers:
        if id(offer) in matched_portale_ids:
            continue
        fasce_raw = components_by_fascia(offer)
        if not fasce_raw:
            continue
        fasce_out: dict[str, dict] = {}
        for fascia, comp in fasce_raw.items():
            fasce_out[fascia] = {
                "prezzo": comp["prezzo"],
                "prezzo_raw": comp["prezzo_raw"],
                "um": comp["um"],
            }
        added.append({
            "commodity": offer["commodity"],
            "segmento": offer["segmento"],
            # Gotcha #1: NEVER fall back to PIVA as the supplier name. If no name was
            # recovered (PLACET map / URL), leave it empty so step 02 skips the entry.
            "fornitore": offer["supplier_name"],
            "nome_offerta": offer["nome_offerta"],
            "cod_offerta": offer["cod_offerta"],
            "tipo_offerta": offer["tipo_offerta"],
            "tipo_cliente": offer["tipo_cliente"],
            "fasce": fasce_out,
            "quota_fissa": extract_quota_fissa(offer),
        })

    return {
        "changed": changed,
        "added": added,
        "removed": removed,
        "unchanged": unchanged,
        "anomalie": anomalie,
    }


def write_report_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def write_report_md(path: Path, data: dict) -> None:
    m = data["metadata"]
    s = data["summary"]
    lines: list[str] = []
    lines.append(f"# Report Costanti ↔ ARERA {m['snapshot_date']}\n")
    lines.append(f"- **Data analisi**: {m['analysis_time']}")
    lines.append(f"- **CSV input**: `{m['csv_input']}`")
    lines.append(f"- **Snapshot ARERA**: `{m['snapshot_dir']}`")
    lines.append(f"- **Totale costanti analizzate**: {m['totale_costanti']}")
    totale_portale = m.get('totale_portale_kept', m.get('totale_portale', 0))
    totale_parsed = m.get('totale_portale_parsed', totale_portale)
    lines.append(f"- **Offerte portale parsate**: {totale_parsed}")
    lines.append(f"- **Offerte portale kept (post skip)**: {totale_portale}")
    if m.get('rebrand_aliases_loaded'):
        lines.append(f"- **Rebrand alias attivi**: {m['rebrand_aliases_loaded']}")
    lines.append("")

    lines.append("## Riepilogo\n")
    lines.append("| Categoria | Conteggio |")
    lines.append("|---|---|")
    lines.append(f"| Changed (prezzi cambiati) | **{s['changed']}** |")
    lines.append(f"| Added (nuove in ARERA) | **{s['added']}** |")
    lines.append(f"| Removed (non più in ARERA) | **{s['removed']}** |")
    lines.append(f"| Unchanged | {s['unchanged']} |")
    lines.append(f"| Anomalie (low confidence) | **{s['anomalie']}** |")
    if s.get('skipped'):
        lines.append(f"| Skipped (R1/R2/FLAT) | **{s['skipped']}** |")
    lines.append(f"| Coverage | **{s['coverage']*100:.1f}%** |\n")

    if s.get('skipped_by_reason'):
        lines.append("## Skipped — breakdown\n")
        lines.append("| Reason | Conteggio |")
        lines.append("|---|---|")
        for reason, n in s['skipped_by_reason'].items():
            lines.append(f"| `{reason}` | {n} |")
        lines.append("\n_Dettaglio: `skipped.json` nella stessa cartella._\n")

    # Top 10 changed per fornitore
    by_fornitore: dict[str, int] = defaultdict(int)
    deltas: list[tuple[str, str, float]] = []
    for c in data["changed"]:
        by_fornitore[c["fornitore"]] += 1
        for fascia, diff in c["fasce"].items():
            if diff["delta"] is not None and diff["old"]:
                pct = (diff["delta"] / diff["old"]) * 100 if diff["old"] else 0
                deltas.append((c["nome_offerta"], fascia, pct))
    deltas.sort(key=lambda x: abs(x[2]), reverse=True)

    if by_fornitore:
        lines.append("## Changed per fornitore (top 15)\n")
        lines.append("| Fornitore | Offerte cambiate |")
        lines.append("|---|---|")
        for forn, n in sorted(by_fornitore.items(), key=lambda x: -x[1])[:15]:
            lines.append(f"| {forn} | {n} |")
        lines.append("")

    if deltas:
        lines.append("## Top 10 delta più grossi (%)\n")
        lines.append("| Offerta | Fascia | Delta % |")
        lines.append("|---|---|---|")
        for nome, fascia, pct in deltas[:10]:
            sign = "+" if pct >= 0 else ""
            lines.append(f"| {nome} | {fascia} | {sign}{pct:.2f}% |")
        lines.append("")

    if data["changed"]:
        lines.append("## Dettaglio Changed\n")
        for c in data["changed"][:50]:
            lines.append(f"### {c['nome_offerta']} — {c['fornitore']} ({c['commodity']})")
            lines.append(f"_title base: `IT_{c['provider']}_{c['commodity']}_{c['nn']}`_")
            lines.append("")
            lines.append("| Fascia | Vecchio | Nuovo | Delta |")
            lines.append("|---|---|---|---|")
            for fascia, diff in c["fasce"].items():
                old = diff["old_raw"] or "—"
                new = diff["new_raw"] or "—"
                delta = f"{diff['delta']:+.6f}" if diff["delta"] is not None else "—"
                lines.append(f"| {fascia} | {old} | {new} | {delta} |")
            if c.get("quota_fissa_new") is not None:
                lines.append(f"\n_CCV: {c['quota_fissa_old']} € → {c['quota_fissa_new']} €_")
            lines.append("")
        if len(data["changed"]) > 50:
            lines.append(f"... e altre {len(data['changed']) - 50} offerte changed (vedi report.json)\n")

    if data["added"]:
        lines.append("## Added (prime 30)\n")
        lines.append("| Fornitore | Offerta | Commodity | Tipo | Fasce |")
        lines.append("|---|---|---|---|---|")
        for a in data["added"][:30]:
            fasce_str = ", ".join(a["fasce"].keys())
            lines.append(f"| {a['fornitore']} | {a['nome_offerta']} | {a['commodity']} | {a['tipo_offerta']} | {fasce_str} |")
        if len(data["added"]) > 30:
            lines.append(f"\n... e altre {len(data['added']) - 30} added (vedi report.json)\n")
        lines.append("")

    if data["anomalie"]:
        lines.append("## Anomalie — review richiesta\n")
        lines.append("| Score | Costanti | Portale |")
        lines.append("|---|---|---|")
        for a in data["anomalie"][:50]:
            lines.append(f"| {a['score']} | {a['fornitore_costanti']} — {a['nome_costanti']} | {a['fornitore_portale']} — {a['nome_portale']} |")
        lines.append("")

    if data["removed"]:
        lines.append(f"## Removed (primi 30 di {len(data['removed'])})\n")
        lines.append("| Fornitore | Offerta | Title |")
        lines.append("|---|---|---|")
        for r in data["removed"][:30]:
            lines.append(f"| {r['fornitore']} | {r['nome_offerta']} | `{r['title_costanti']}` |")
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build costanti vs ARERA report.")
    parser.add_argument("--date", help="Snapshot date YYYY-MM-DD (default: latest)")
    parser.add_argument("--config", default=str(ROOT / "config.yaml"))
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    csv_path = Path(cfg["csv_costanti"]).expanduser()
    arera_dir = (REPO_ROOT / cfg["arera_dir"]).resolve()
    output_dir = (REPO_ROOT / cfg["output_dir"]).resolve()

    if not csv_path.exists():
        print(f"ERRORE: CSV costanti non trovato: {csv_path}", file=sys.stderr)
        return 1
    if not arera_dir.exists():
        print(f"ERRORE: directory ARERA non trovata: {arera_dir}", file=sys.stderr)
        return 1

    snapshot_date = resolve_snapshot(arera_dir, args.date, cfg.get("snapshot_default", ""))
    snapshot_dir = arera_dir / snapshot_date
    if not snapshot_dir.exists():
        print(f"ERRORE: snapshot {snapshot_date} non esiste in {arera_dir}", file=sys.stderr)
        return 1

    out_dir = output_dir / snapshot_date
    print(f"[01_build_report] Snapshot: {snapshot_date}")
    print(f"[01_build_report] CSV: {csv_path}")
    print(f"[01_build_report] Output: {out_dir}")

    # Load costanti CSV
    header, rows = costanti_io.load(csv_path)
    print(f"[01_build_report] CSV caricato: {len(rows)} righe")

    # Build costanti map
    costanti_map = build_costanti_map(rows)
    print(f"[01_build_report] Offerte distinte nelle costanti: {len(costanti_map)}")

    # Load rebrand map (Gotcha #9)
    rebrand_map = arera_parsers.load_rebrand_map()
    if rebrand_map:
        print(f"[01_build_report] Rebrand alias caricati: {len(rebrand_map)} entries")

    # Load ARERA snapshot (applica rebrand alias)
    print("[01_build_report] Parsing snapshot ARERA...")
    offers_raw = arera_parsers.load_snapshot(snapshot_dir, rebrand_map=rebrand_map)
    print(f"[01_build_report] Offerte ARERA parsate: {len(offers_raw)}")

    # Apply skip rules R1/R2/R3/FLAT (ADR skip-rules-ccv-fascia)
    skip_rules = cfg.get("skip_rules", {})

    def _opt_float(key: str) -> float | None:
        v = skip_rules.get(key)
        return float(v) if v is not None else None

    offers, skipped_entries = apply_skip_rules(
        offers_raw,
        min_ccv=float(skip_rules.get("min_ccv_annuale", 10.0)),
        min_fascia=float(skip_rules.get("min_fascia_price", 0.001)),
        max_gas_price=_opt_float("max_gas_price_smc"),
        max_luce_price=_opt_float("max_luce_price_kwh"),
    )
    print(f"[01_build_report] Skipped: {len(skipped_entries)} (FLAT/R1/R2/R3)")
    print(f"[01_build_report] Offerte tenute per match: {len(offers)}")

    # Write skipped.json (consumed by QA agent)
    skipped_by_reason: dict[str, int] = defaultdict(int)
    for s in skipped_entries:
        skipped_by_reason[s["reason"]] += 1
    skipped_doc = {
        "metadata": {
            "snapshot_date": snapshot_date,
            "total_parsed": len(offers_raw),
            "total_skipped": len(skipped_entries),
            "skip_rate": round(len(skipped_entries) / len(offers_raw), 4) if offers_raw else 0.0,
        },
        "by_reason": dict(skipped_by_reason),
        "entries": skipped_entries,
    }
    skipped_path = out_dir / "skipped.json"
    skipped_path.parent.mkdir(parents=True, exist_ok=True)
    skipped_path.write_text(
        json.dumps(skipped_doc, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    portale_idx = build_portale_index(offers)

    # Classify
    fuzzy = cfg.get("fuzzy", {})
    quality = cfg.get("quality", {})
    results = classify(
        costanti_map,
        portale_idx,
        match_threshold=float(fuzzy.get("match_threshold", 0.85)),
        anomalia_threshold=float(fuzzy.get("anomalia_threshold", 0.75)),
        price_tolerance=float(quality.get("price_tolerance", 1e-6)),
    )

    total = len(costanti_map)
    matched = len(results["changed"]) + len(results["unchanged"]) + len(results["anomalie"])
    coverage = matched / total if total else 0.0

    summary = {
        "changed": len(results["changed"]),
        "added": len(results["added"]),
        "removed": len(results["removed"]),
        "unchanged": len(results["unchanged"]),
        "anomalie": len(results["anomalie"]),
        "skipped": len(skipped_entries),
        "skipped_by_reason": dict(skipped_by_reason),
        "coverage": round(coverage, 4),
    }

    report = {
        "metadata": {
            "snapshot_date": snapshot_date,
            "snapshot_dir": str(snapshot_dir.relative_to(REPO_ROOT)),
            "csv_input": str(csv_path),
            "analysis_time": datetime.now().isoformat(timespec="seconds"),
            "totale_costanti": total,
            "totale_portale_parsed": len(offers_raw),
            "totale_portale_kept": len(offers),
            "rebrand_aliases_loaded": len(rebrand_map),
        },
        "summary": summary,
        **results,
    }

    write_report_json(out_dir / "report.json", report)
    write_report_md(out_dir / "report.md", report)

    print("\n" + "=" * 60)
    print(f"REPORT {snapshot_date}")
    print(f"  Changed:   {summary['changed']}")
    print(f"  Added:     {summary['added']}")
    print(f"  Removed:   {summary['removed']}")
    print(f"  Unchanged: {summary['unchanged']}")
    print(f"  Anomalie:  {summary['anomalie']}")
    print(f"  Skipped:   {summary['skipped']} (R1/R2/FLAT) → skipped.json")
    if summary['skipped_by_reason']:
        for reason, n in summary['skipped_by_reason'].items():
            print(f"    - {reason}: {n}")
    print(f"  Coverage:  {summary['coverage']*100:.1f}%")
    print("=" * 60)
    print(f"\nJSON:    {out_dir / 'report.json'}")
    print(f"MD:      {out_dir / 'report.md'}")
    print(f"Skipped: {out_dir / 'skipped.json'}")

    min_cov = float(quality.get("min_coverage", 0.70))
    if coverage < min_cov:
        print(f"\n⚠️  WARNING: coverage {coverage*100:.1f}% < soglia {min_cov*100:.0f}%")
        return 2  # non-fatal warning

    return 0


if __name__ == "__main__":
    sys.exit(main())
