#!/usr/bin/env python3
"""02_apply_updates.py — Step 2 della pipeline work/seo/costanti.

Legge:
  - work/seo/costanti/output/[date]/report.json (prodotto da 01_build_report.py)
  - CSV costanti WP
  - work/seo/costanti/output/[date]/anomalie_decisions.json (opzionale)

Produce 3 CSV in work/seo/costanti/output/[date]/:
  - updates_only.csv          (solo righe con prezzi cambiati, con old+new per diff)
  - added_only.csv            (solo nuove righe con naming pattern)
  - costanti_full_updated.csv (CSV completo aggiornato)
"""
from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lib import costanti_io, naming, price_format  # noqa: E402
from lib.costanti_io import (  # noqa: E402
    COL_CCV_ANN, COL_CCV_MEN, COL_CONSTANT_PRICE, COL_CONSTANT_TEXT,
    COL_CONTENT_TEXT, COL_FORNITORE, COL_ID_PRICE, COL_ID_TEXT, COL_K, COL_L,
    COL_M, COL_N, COL_STATUS_PRICE, COL_STATUS_TEXT, COL_STIMA_CCV,
    COL_STIMA_MEN, COL_TITLE_PRICE, COL_TITLE_TEXT,
)

REPO_ROOT = ROOT.parent.parent


def load_config(config_path: Path) -> dict:
    """Minimal YAML loader (same as 01_build_report.py)."""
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
            if "#" in val and not val.startswith(('"', "'")):
                val = val.split("#", 1)[0].strip()
            val = val.strip('"').strip("'")
            if not val:
                new_dict: dict = {}
                parent[key] = new_dict
                stack.append((indent, new_dict))
            else:
                try:
                    if "." in val or "e" in val.lower():
                        parent[key] = float(val)
                    else:
                        parent[key] = int(val)
                except ValueError:
                    parent[key] = val
    return cfg


def apply_changed(
    rows: list[list[str]],
    changed: list[dict],
) -> tuple[int, int, list[dict]]:
    """Apply `changed` entries to rows in-place (rows is already a deep copy).

    Returns (n_success, n_skipped, list_of_updated_row_indices_with_info).
    """
    success = 0
    skipped = 0
    updated_info: list[dict] = []

    for entry in changed:
        commodity = entry["commodity"]
        for fascia, diff in entry["fasce"].items():
            row_idx = diff["row_idx"]
            if row_idx >= len(rows):
                skipped += 1
                continue
            row = rows[row_idx]
            # Sanity check: title matches
            if row[COL_TITLE_PRICE].strip() != diff["title"]:
                skipped += 1
                continue

            new_val = diff["new"]
            kind = diff["kind"]
            old_content = row[COL_K]

            new_k = price_format.format_price_k(new_val, kind, commodity)
            new_lmn = price_format.format_price_lmn(new_val, kind, commodity)

            row[COL_K] = new_k
            row[COL_L] = new_lmn
            row[COL_M] = new_lmn
            row[COL_N] = new_lmn

            updated_info.append({
                "row_idx": row_idx,
                "title": diff["title"],
                "fornitore": entry["fornitore"],
                "nome_offerta": entry["nome_offerta"],
                "fascia": fascia,
                "old_k": old_content,
                "new_k": new_k,
                "delta": diff.get("delta"),
            })
            success += 1

        # Update CCV on ALL fascia rows (not just price-changed ones) — use all_fasce if present
        if entry.get("quota_fissa_new") is not None:
            new_q = entry["quota_fissa_new"]
            ccv_fasce = entry.get("all_fasce") or entry["fasce"]
            for _fascia, fascia_data in ccv_fasce.items():
                row_idx = fascia_data["row_idx"]
                if row_idx < len(rows):
                    rows[row_idx][COL_CCV_ANN] = price_format.format_ccv_annual(new_q)
                    rows[row_idx][COL_CCV_MEN] = price_format.format_ccv_monthly(new_q)

    return success, skipped, updated_info


def apply_unchanged_ccv(rows: list[list[str]], unchanged: list[dict]) -> int:
    """Fill CCV for unchanged entries where original CSV had empty CCV but ARERA has a value."""
    n = 0
    for entry in unchanged:
        new_qf = entry.get("quota_fissa_portale")
        if new_qf is None:
            continue
        for _fascia, fascia_data in entry.get("fasce", {}).items():
            row_idx = fascia_data.get("row_idx")
            if row_idx is None or row_idx >= len(rows):
                continue
            if rows[row_idx][COL_CCV_ANN].strip():
                continue  # already has CCV → don't overwrite
            rows[row_idx][COL_CCV_ANN] = price_format.format_ccv_annual(new_qf)
            rows[row_idx][COL_CCV_MEN] = price_format.format_ccv_monthly(new_qf)
            n += 1
    return n


def build_added_rows(
    added: list[dict],
    rows: list[list[str]],
    display_to_simple: dict[str, str],
    simple_to_display: dict[str, str],
    ambiguous_simplified: set[str],
    progressivi: dict[tuple[str, str], int],
    max_id_text: int,
    max_id_price: int,
    anomalie_decisions: dict[str, str],
) -> tuple[list[list[str]], list[dict], int, int]:
    """Generate new rows for `added` entries.

    Returns (new_rows, added_info, new_max_id_text, new_max_id_price).
    """
    new_rows: list[list[str]] = []
    info: list[dict] = []

    # Sort added by (fornitore, commodity, nome) for stable output
    added_sorted = sorted(
        added,
        key=lambda a: (a["fornitore"], a["commodity"], a["nome_offerta"]),
    )

    for entry in added_sorted:
        decision_key = f"added::{entry['fornitore']}::{entry['nome_offerta']}"
        if anomalie_decisions.get(decision_key) == "reject":
            continue

        fornitore_display = (entry["fornitore"] or "").strip()

        # Guard: skip entries where fornitore is empty or numeric-only (PIVA fallback).
        # These would generate invalid Titles like IT_01016870329_GAS_01_Text.
        # They need manual review — user can add the supplier mapping and re-run.
        if not fornitore_display or fornitore_display.replace(" ", "").isdigit():
            info.append({
                "nome_offerta": entry["nome_offerta"],
                "status": "skip",
                "reason": f"fornitore mancante o numerico (PIVA): '{fornitore_display}'",
                "piva": fornitore_display,
                "commodity": entry["commodity"],
            })
            continue

        # Try to find existing display name match (case-insensitive)
        matched_display = None
        for disp in display_to_simple:
            if disp.lower() == fornitore_display.lower():
                matched_display = disp
                break

        # Case A: supplier already in CSV WP → reuse existing simplified IF not ambiguous
        if matched_display and display_to_simple[matched_display] not in ambiguous_simplified:
            provider = display_to_simple[matched_display]
            fornitore_out = matched_display
        else:
            # Case B: either the supplier is NEW, or its existing simplified is AMBIGUOUS
            # (shared with other distinct display names in the CSV). In both cases we
            # regenerate a distinct name via simplify_supplier so the new progressivo NN
            # starts from a fresh clean bucket.
            provider = naming.simplify_supplier(fornitore_display)
            if not provider or provider.isdigit() or len(provider) < 3:
                info.append({
                    "nome_offerta": entry["nome_offerta"],
                    "status": "skip",
                    "reason": f"cannot derive clean provider for '{fornitore_display}'",
                })
                continue

            # Collision check: is this simplified already used by a DIFFERENT supplier
            # in the non-ambiguous part of the CSV? If yes, skip — would pollute.
            if provider in simple_to_display and provider not in ambiguous_simplified:
                existing_display = simple_to_display[provider]
                if existing_display.lower() != fornitore_display.lower():
                    info.append({
                        "nome_offerta": entry["nome_offerta"],
                        "status": "skip",
                        "reason": (
                            f"collision: simplified '{provider}' già usato da "
                            f"'{existing_display}' (non-ambiguo)"
                        ),
                    })
                    continue

            fornitore_out = fornitore_display
            # Register the new mapping so subsequent added entries for the same
            # supplier get consistent naming in this run
            display_to_simple[fornitore_out] = provider
            simple_to_display[provider] = fornitore_out

        commodity = entry["commodity"]
        nn = naming.next_nn(provider, commodity, progressivi)
        nome = entry["nome_offerta"]

        # Determine tipo offerta kind from portale data
        tipo = entry.get("tipo_offerta", "fissa")
        is_var = "var" in tipo.lower()
        base_kind = (
            "variabile_pun" if is_var and commodity == "NRJ"
            else "variabile_psv" if is_var and commodity == "GAS"
            else "fisso"
        )

        quota_fissa = entry.get("quota_fissa")

        # Generate a row per fascia present in the offer
        fasce_keys = list(entry["fasce"].keys())
        if not fasce_keys:
            info.append({"nome_offerta": nome, "status": "skip", "reason": "no fasce"})
            continue

        # Gas with single "unica" → no fascia suffix; otherwise one row per fascia
        if commodity == "GAS" and set(fasce_keys) == {"unica"}:
            fascia_for_title_list = ["unica"]
        else:
            fascia_for_title_list = [f for f in fasce_keys if f != "unica"] or fasce_keys

        for fascia_key in fascia_for_title_list:
            max_id_text += 1
            max_id_price += 1

            fascia_data = entry["fasce"][fascia_key]
            value = fascia_data["prezzo"]

            title_text = costanti_io.build_title(provider, commodity, nn, fascia_key, "Text")
            title_price = costanti_io.build_title(provider, commodity, nn, fascia_key, "Prezzo")

            content_k = price_format.format_price_k(value, base_kind, commodity)
            content_lmn = price_format.format_price_lmn(value, base_kind, commodity)

            row = [""] * costanti_io.NUM_COLS
            row[COL_FORNITORE] = fornitore_out
            row[COL_ID_TEXT] = str(max_id_text)
            row[COL_TITLE_TEXT] = title_text
            row[COL_CONSTANT_TEXT] = f"${title_text}$"
            row[COL_CONTENT_TEXT] = nome
            row[COL_STATUS_TEXT] = "New to Import"
            row[COL_ID_PRICE] = str(max_id_price)
            row[COL_TITLE_PRICE] = title_price
            row[COL_CONSTANT_PRICE] = f"${title_price}$"
            row[COL_K] = content_k
            row[COL_L] = content_lmn
            row[COL_M] = content_lmn
            row[COL_N] = content_lmn
            row[COL_STATUS_PRICE] = "New to Import"
            row[COL_CCV_ANN] = price_format.format_ccv_annual(quota_fissa)
            row[COL_CCV_MEN] = price_format.format_ccv_monthly(quota_fissa)
            row[COL_STIMA_MEN] = "0"
            row[COL_STIMA_CCV] = "0"

            new_rows.append(row)
            info.append({
                "title": title_price,
                "fornitore": fornitore_out,
                "nome_offerta": nome,
                "fascia": fascia_key,
                "new_k": content_k,
                "status": "added",
            })

    return new_rows, info, max_id_text, max_id_price


def propagate_ccv_to_duplicate_titles(rows: list[list[str]]) -> int:
    """Copy CCV from rows that have it to rows with the same title price that don't.

    The original WP CSV has duplicate title rows (same title, same K). Only one gets
    CCV written by apply_changed/apply_unchanged_ccv because costanti_map stores one
    row_idx per fascia. This pass propagates to the missed duplicates.
    Case-insensitive lookup handles mixed-case titles (e.g. IT_Metamer vs IT_metamer).
    """
    # Collect best CCV keyed by lowercase title (first non-empty, non-zero value wins)
    title_ann: dict[str, str] = {}
    title_men: dict[str, str] = {}
    for row in rows:
        title = row[COL_TITLE_PRICE].strip()
        if not title:
            continue
        key = title.lower()
        ann = row[COL_CCV_ANN].strip()
        men = row[COL_CCV_MEN].strip()
        if ann and key not in title_ann:
            title_ann[key] = ann
        if men and key not in title_men:
            title_men[key] = men

    n = 0
    for row in rows:
        title = row[COL_TITLE_PRICE].strip()
        if not title:
            continue
        key = title.lower()
        if not row[COL_CCV_ANN].strip() and key in title_ann:
            row[COL_CCV_ANN] = title_ann[key]
            n += 1
        if not row[COL_CCV_MEN].strip() and key in title_men:
            row[COL_CCV_MEN] = title_men[key]
    return n


def write_updates_only_csv(path: Path, header: list[str], updated_info: list[dict], full_rows: list[list[str]]) -> None:
    """Write a CSV with only the updated rows + extra 'old_k' column for diff."""
    ext_header = header + ["prezzo_precedente"]
    ext_rows: list[list[str]] = []
    for info in updated_info:
        row = list(full_rows[info["row_idx"]]) + [info["old_k"]]
        ext_rows.append(row)
    costanti_io.save(path, ext_header, ext_rows)


def write_added_only_csv(path: Path, header: list[str], new_rows: list[list[str]]) -> None:
    costanti_io.save(path, header, new_rows)


def write_full_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    costanti_io.save(path, header, rows)


def self_check(
    original_rows: list[list[str]],
    updated_rows: list[list[str]],
    changed: list[dict],
    removed: list[dict],
    n_added_rows: int,
) -> list[tuple[str, bool, str]]:
    """Run 5 self-check criteria. Returns list of (name, pass, detail)."""
    results: list[tuple[str, bool, str]] = []

    # 1) Row count
    expected = len(original_rows) + n_added_rows
    actual = len(updated_rows)
    results.append((
        "row_count",
        actual == expected,
        f"expected={expected}, actual={actual}",
    ))

    # 2) Changed prices correct (compare via reformatted strings to avoid
    #    rounding mismatch between source precision and italian format precision)
    incorrect = 0
    for c in changed:
        commodity = c["commodity"]
        for _fascia, diff in c["fasce"].items():
            row_idx = diff["row_idx"]
            if row_idx >= len(updated_rows):
                incorrect += 1
                continue
            expected_k = price_format.format_price_k(diff["new"], diff["kind"], commodity)
            actual_k = updated_rows[row_idx][COL_K]
            if expected_k != actual_k:
                incorrect += 1
    results.append((
        "changed_prices_correct",
        incorrect == 0,
        f"{incorrect} fasce con K formattato diverso dall'atteso",
    ))

    # 3) Removed intact
    removed_broken = 0
    for r in removed:
        title = r.get("title_costanti", "")
        if not title:
            continue
        # Find in both original and updated by title
        orig_idx = None
        for i, row in enumerate(original_rows):
            if row[COL_TITLE_PRICE].strip() == title:
                orig_idx = i
                break
        if orig_idx is None:
            continue
        if orig_idx >= len(updated_rows):
            removed_broken += 1
            continue
        if original_rows[orig_idx][COL_K] != updated_rows[orig_idx][COL_K]:
            removed_broken += 1
    results.append((
        "removed_intact",
        removed_broken == 0,
        f"{removed_broken} removed con K modificata",
    ))

    # 4) Added rows have 20 cols
    bad_added = 0
    for r in updated_rows[-n_added_rows:] if n_added_rows > 0 else []:
        if len(r) != costanti_io.NUM_COLS:
            bad_added += 1
    results.append((
        "added_row_shape",
        bad_added == 0,
        f"{bad_added} added con != 20 campi",
    ))

    # 5) Format validity (all rows exactly 20 cols)
    bad_rows = sum(1 for r in updated_rows if len(r) != costanti_io.NUM_COLS)
    results.append((
        "format_validity",
        bad_rows == 0,
        f"{bad_rows} righe con != 20 campi",
    ))

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply report updates to costanti CSV.")
    parser.add_argument("--date", required=False, help="Snapshot date (YYYY-MM-DD)")
    parser.add_argument("--config", default=str(ROOT / "config.yaml"))
    parser.add_argument("--force", action="store_true", help="Bypass guardrail su percentuale changed")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    csv_path = Path(cfg["csv_costanti"]).expanduser()
    output_dir = (REPO_ROOT / cfg["output_dir"]).resolve()
    arera_dir = (REPO_ROOT / cfg["arera_dir"]).resolve()

    # Resolve snapshot date
    snapshot_date = args.date
    if not snapshot_date:
        snapshot_default = cfg.get("snapshot_default", "")
        if snapshot_default:
            snapshot_date = snapshot_default
        else:
            dates = sorted(p.name for p in arera_dir.iterdir() if p.is_dir() and p.name[:4].isdigit())
            if not dates:
                print(f"ERRORE: nessuno snapshot in {arera_dir}", file=sys.stderr)
                return 1
            snapshot_date = dates[-1]

    out_dir = output_dir / snapshot_date
    report_path = out_dir / "report.json"
    if not report_path.exists():
        print(f"ERRORE: report.json non trovato: {report_path}", file=sys.stderr)
        print("Eseguire prima: python3 work/seo/costanti/tools/01_build_report.py --date", snapshot_date, file=sys.stderr)
        return 1

    report = json.loads(report_path.read_text(encoding="utf-8"))
    changed = report["changed"]
    added = report["added"]
    removed = report["removed"]
    unchanged = report.get("unchanged", [])

    print(f"[02_apply_updates] Snapshot: {snapshot_date}")
    print(f"[02_apply_updates] Report: {report_path}")
    print(f"[02_apply_updates] CSV: {csv_path}")

    # Load anomalie decisions if present
    decisions_path = out_dir / "anomalie_decisions.json"
    anomalie_decisions: dict[str, str] = {}
    if decisions_path.exists():
        anomalie_decisions = json.loads(decisions_path.read_text(encoding="utf-8"))
        print(f"[02_apply_updates] Decisioni anomalie: {len(anomalie_decisions)}")

    # Guardrail su % changed
    total = report["metadata"]["totale_costanti"]
    pct_changed = len(changed) / total if total else 0
    max_pct = float(cfg.get("quality", {}).get("max_changed_pct", 0.50))
    if pct_changed > max_pct and not args.force:
        print(f"\n⚠️  STOP: {pct_changed*100:.1f}% delle costanti sarebbero modificate (soglia: {max_pct*100:.0f}%).", file=sys.stderr)
        print("Verifica il report prima di procedere. Usa --force per bypassare la guardrail.", file=sys.stderr)
        return 1
    if pct_changed > max_pct and args.force:
        print(f"\n⚠️  WARNING (--force): {pct_changed*100:.1f}% delle costanti sarebbero modificate.")

    # Load CSV
    header, original_rows = costanti_io.load(csv_path)
    print(f"[02_apply_updates] CSV caricato: {len(original_rows)} righe")

    # Deep copy rows to avoid mutating original
    rows = deepcopy(original_rows)

    # Apply changed
    n_success, n_skipped, updated_info = apply_changed(rows, changed)
    print(f"[02_apply_updates] Changed applicati: {n_success} fasce, skip: {n_skipped}")

    # Fill CCV for unchanged entries that had empty CCV in original CSV
    n_ccv_filled = apply_unchanged_ccv(rows, unchanged)
    if n_ccv_filled:
        print(f"[02_apply_updates] CCV riempito per unchanged: {n_ccv_filled} fasce")

    # Propagate CCV to duplicate-title rows not reached by costanti_map (1 row_idx per fascia)
    n_ccv_propagated = propagate_ccv_to_duplicate_titles(rows)
    if n_ccv_propagated:
        print(f"[02_apply_updates] CCV propagato a duplicati: {n_ccv_propagated} righe")

    # Build maps for added
    display_to_simple, simple_to_display = costanti_io.build_provider_map(rows)
    ambiguous_simplified = costanti_io.build_ambiguous_providers(rows)
    progressivi = costanti_io.max_progressivo(rows)
    max_id_text = costanti_io.max_id(rows, COL_ID_TEXT)
    max_id_price = costanti_io.max_id(rows, COL_ID_PRICE)
    print(f"[02_apply_updates] Max ID text: {max_id_text}, Max ID price: {max_id_price}")
    print(f"[02_apply_updates] Simplified ambigui nel CSV: {len(ambiguous_simplified)} "
          f"(sample: {sorted(ambiguous_simplified)[:5]})")

    new_rows, added_info, max_id_text, max_id_price = build_added_rows(
        added, rows, display_to_simple, simple_to_display, ambiguous_simplified,
        progressivi, max_id_text, max_id_price, anomalie_decisions,
    )
    n_added_rows = len(new_rows)
    n_added_skipped = sum(1 for i in added_info if i["status"] == "skip")
    print(f"[02_apply_updates] Added generati: {n_added_rows} righe (skip: {n_added_skipped})")

    # Append new rows
    rows.extend(new_rows)

    # Self-check
    checks = self_check(original_rows, rows, changed, removed, n_added_rows)
    print("\n[02_apply_updates] Self-check:")
    all_ok = True
    for name, ok, detail in checks:
        status = "✅" if ok else "❌"
        print(f"  {status} {name}: {detail}")
        if not ok:
            all_ok = False
    if not all_ok:
        print("\n⚠️  Self-check fallito. CSV non scritti.", file=sys.stderr)
        return 2

    # Write 3 output CSVs
    out_dir.mkdir(parents=True, exist_ok=True)
    updates_path = out_dir / "updates_only.csv"
    added_path = out_dir / "added_only.csv"
    full_path = out_dir / "costanti_full_updated.csv"

    write_updates_only_csv(updates_path, header, updated_info, rows)
    write_added_only_csv(added_path, header, new_rows)
    write_full_csv(full_path, header, rows)

    # Write apply summary
    summary_path = out_dir / "apply_summary.json"
    summary = {
        "snapshot_date": snapshot_date,
        "n_changed_success": n_success,
        "n_changed_skipped": n_skipped,
        "n_added_rows": n_added_rows,
        "n_added_skipped": n_added_skipped,
        "rows_in": len(original_rows),
        "rows_out": len(rows),
        "self_check": [{"name": n, "pass": ok, "detail": d} for n, ok, d in checks],
    }
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n" + "=" * 60)
    print(f"✅ Costanti aggiornate — snapshot {snapshot_date}")
    print("=" * 60)
    print(f"  Changed applicati: {n_success} fasce")
    print(f"  Added generate:    {n_added_rows} righe")
    print(f"  Rows in/out:       {len(original_rows)} → {len(rows)}")
    print(f"\nOutput:")
    print(f"  - {updates_path.relative_to(REPO_ROOT)}")
    print(f"  - {added_path.relative_to(REPO_ROOT)}")
    print(f"  - {full_path.relative_to(REPO_ROOT)}")
    print(f"\nProssimo step: copia-incolla {full_path.name} nel Google Sheet WP")

    return 0


if __name__ == "__main__":
    sys.exit(main())
