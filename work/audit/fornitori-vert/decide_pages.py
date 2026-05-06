#!/usr/bin/env python3
"""
decide_pages.py — Pipeline 1: scelta pagine verticali per fornitore energia.

Input: cartella {fornitore}/input/ con CSV Ahrefs + GSC.
Output: {fornitore}/output/decision_report.md

Usage:
    python3 decide_pages.py {fornitore_slug} [--input-subdir SUBDIR]

Esempio:
    python3 decide_pages.py a2a --input-subdir gsc_a2a_offerte_madre
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
from datetime import date


# --- CONFIG ----------------------------------------------------------------

CANDIDATE_URLS = [
    "/{fornitore}/offerte/luce/",
    "/{fornitore}/offerte/luce/prezzo-fisso/",
    "/{fornitore}/offerte/luce/prezzo-variabile/",
    "/{fornitore}/offerte/gas/",
    "/{fornitore}/offerte/gas/prezzo-fisso/",
    "/{fornitore}/offerte/gas/prezzo-variabile/",
    "/{fornitore}/offerte/prezzo-fisso/",
    "/{fornitore}/offerte/prezzo-variabile/",
]

INTENT_BONUS = {
    "luce_fisso": 0.20,
    "luce_variabile": 0.20,
    "gas_fisso": 0.20,
    "gas_variabile": 0.20,
    "fisso_generic": 0.20,
    "variabile_generic": 0.20,
    "luce": 0.10,
    "gas": 0.10,
}

# stop-list intent NON commerciale
STOP_PATTERNS = [
    r"\blavoro\b", r"\bposizion[ie]\b", r"\bcv\b",
    r"\bbolletta\b", r"\bbollett[aei]\b", r"\bpaga\w*\b", r"\bpagamento\b",
    r"\barea client[ei]\b", r"\baccedi\b", r"\blogin\b", r"\bregistr\w*\b",
    r"\bnumero verde\b", r"\bcontatt[oi]\b", r"\bassistenz[ae]\b", r"\bcall center\b",
    r"\bdisdett[ae]\b", r"\brecess[oi]\b", r"\bcambio fornitore\b", r"\bvolturare?\b",
    r"\bfac[\s-]?simile\b", r"\bbolletta esempio\b",
    r"\bsede\b", r"\bsedi\b", r"\bindirizzo\b", r"\bufficio\b", r"\bfilial[ei]\b",
    r"\bborsa\b", r"\bazion[ei]\b", r"\bquotazion[ei]\b", r"\bdividendo\b",
    r"\bcoupon\b", r"\bgift\b", r"\bcodice promo\b", r"\bsconto\b",
    r"\bapp\b", r"\bsmart meter\b",
    r"\bguasto\b", r"\bblackout\b", r"\binterruzion[ei]\b",
    r"\bautoletter[ae]\b", r"\bautoletture\b",
    r"\bibonus\b", r"\bbonus\b",  # bonus sociale, irrilevante per intent commerciale
    r"\bteleriscaldamento\b",
    r"\bambiente\b", r"\bsostenibil\w+\b",
    r"\bmetano\b.*\bsicurezza\b",
]

KEEP_PATTERNS = [
    r"\boffert[ae]\b", r"\btariff[ae]\b", r"\bprezz[oi]\b",
    r"\bluce\b", r"\bgas\b", r"\bdual\b", r"\bdoppio\b",
    r"\bfiss[oa]\b", r"\bvariabil[ei]\b",
    r"\bkwh\b", r"\bsmc\b", r"\bcost[oi]\b",
    r"\bmercat[oi]\b", r"\benergi[ae]\b", r"\belettric[ae]\b",
    r"\bplacet\b", r"\btutelat[oa]\b",
]


# --- LOADERS ---------------------------------------------------------------

def _open_smart(path: Path):
    """Open CSV con encoding auto: UTF-16 (Ahrefs) o UTF-8 (GSC)."""
    with open(path, "rb") as f:
        head = f.read(4)
    if head[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return open(path, "r", encoding="utf-16")
    return open(path, "r", encoding="utf-8-sig")


def _detect_delimiter(path: Path) -> str:
    with _open_smart(path) as f:
        sample = f.readline()
    return "\t" if "\t" in sample else ","


def load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    delim = _detect_delimiter(path)
    with _open_smart(path) as f:
        return list(csv.DictReader(f, delimiter=delim))


def to_int(v, default=0):
    try:
        return int(float(str(v).replace(",", ".").replace("%", "").strip()))
    except (ValueError, TypeError):
        return default


def to_float(v, default=0.0):
    try:
        return float(str(v).replace(",", ".").replace("%", "").strip())
    except (ValueError, TypeError):
        return default


# --- KEYWORD CLASSIFICATION ------------------------------------------------

def kw_is_commercial(kw: str) -> bool:
    """True se kw passa stop-list e ha almeno un keep pattern."""
    kw_low = kw.lower()
    for pat in STOP_PATTERNS:
        if re.search(pat, kw_low):
            return False
    for pat in KEEP_PATTERNS:
        if re.search(pat, kw_low):
            return True
    return False


def map_kw_to_url(kw: str, fornitore: str) -> str | None:
    """
    Mappa kw → candidate URL slug.
    Ritorna chiave URL (es. 'luce_fisso') o None se generica/mother.
    """
    kw_low = kw.lower()

    has_luce = bool(re.search(r"\bluce\b|\belettric\w+\b|\bkwh\b", kw_low))
    has_gas = bool(re.search(r"\bgas\b|\bsmc\b|\bmetano\b", kw_low))
    has_fisso = bool(re.search(r"\bfiss[oa]\b|\btariff[ae]?\s*fiss\w*\b", kw_low))
    has_var = bool(re.search(r"\bvariabil[ei]\b|\bindicizzat\w+\b", kw_low))

    # ordine: più specifico prima
    if has_luce and has_fisso:
        return "luce_fisso"
    if has_luce and has_var:
        return "luce_variabile"
    if has_gas and has_fisso:
        return "gas_fisso"
    if has_gas and has_var:
        return "gas_variabile"
    if has_fisso and not has_luce and not has_gas:
        return "fisso_generic"
    if has_var and not has_luce and not has_gas:
        return "variabile_generic"
    if has_luce:
        return "luce"
    if has_gas:
        return "gas"
    return None  # brand+offerte generica → mother page, non candidate


# --- DATA AGGREGATION ------------------------------------------------------

def build_kw_dataset(
    ahrefs_kw: list[dict],
    content_gap: list[dict],
    facile: list[dict],
    segugio: list[dict],
    gsc_mother: list[dict],
    gsc_all: list[dict],
) -> dict[str, dict]:
    """
    Per ogni keyword unica → dict con:
      volume, kd, ppn_pos, ppn_traffic,
      seg_pos, fac_pos, gsc_clicks, gsc_impr, gsc_pos
    """
    db: dict[str, dict] = defaultdict(lambda: {
        "volume": 0, "kd": None,
        "ppn_pos": None, "ppn_traffic": 0,
        "seg_pos": None, "seg_traffic": 0,
        "fac_pos": None, "fac_traffic": 0,
        "gsc_clicks": 0, "gsc_impr": 0, "gsc_pos": None,
        "sources": set(),
    })

    # Ahrefs main kw (papernest perspective)
    for r in ahrefs_kw:
        kw = (r.get("Keyword") or "").strip().lower()
        if not kw:
            continue
        db[kw]["volume"] = max(db[kw]["volume"], to_int(r.get("Volume")))
        db[kw]["kd"] = to_int(r.get("Difficulty"), default=db[kw]["kd"] or 0)
        db[kw]["sources"].add("ahrefs_kw")

    # Content gap (vs segugio + facile)
    for r in content_gap:
        kw = (r.get("Keyword") or "").strip().lower()
        if not kw:
            continue
        if not db[kw]["volume"]:
            db[kw]["volume"] = to_int(r.get("Volume"))
        if db[kw]["kd"] is None:
            db[kw]["kd"] = to_int(r.get("KD"))
        # papernest URL position (col contiene 'papernest.it' + 'Organic Position')
        for k, v in r.items():
            if not v:
                continue
            if "papernest.it" in k and "Organic Position" in k:
                db[kw]["ppn_pos"] = to_int(v) or db[kw]["ppn_pos"]
            if "segugio" in k and "Organic Position" in k:
                db[kw]["seg_pos"] = to_int(v) or db[kw]["seg_pos"]
            if "facile" in k and "Organic Position" in k:
                db[kw]["fac_pos"] = to_int(v) or db[kw]["fac_pos"]
            if "papernest.it" in k and "Organic Traffic" in k:
                db[kw]["ppn_traffic"] = max(db[kw]["ppn_traffic"], to_int(v))
            if "segugio" in k and "Organic Traffic" in k:
                db[kw]["seg_traffic"] = max(db[kw]["seg_traffic"], to_int(v))
            if "facile" in k and "Organic Traffic" in k:
                db[kw]["fac_traffic"] = max(db[kw]["fac_traffic"], to_int(v))
        db[kw]["sources"].add("content_gap")

    # Facile / Segugio standalone — può aggiungere kw mancanti
    for r in facile:
        kw = (r.get("Keyword") or "").strip().lower()
        if not kw:
            continue
        if not db[kw]["volume"]:
            db[kw]["volume"] = to_int(r.get("Volume"))
        if db[kw]["fac_pos"] is None:
            db[kw]["fac_pos"] = to_int(r.get("Current average position"))
        db[kw]["fac_traffic"] = max(db[kw]["fac_traffic"], to_int(r.get("Current organic traffic")))
        db[kw]["sources"].add("facile_ahrefs")

    for r in segugio:
        kw = (r.get("Keyword") or "").strip().lower()
        if not kw:
            continue
        if not db[kw]["volume"]:
            db[kw]["volume"] = to_int(r.get("Volume"))
        if db[kw]["seg_pos"] is None:
            db[kw]["seg_pos"] = to_int(r.get("Current average position"))
        db[kw]["seg_traffic"] = max(db[kw]["seg_traffic"], to_int(r.get("Current organic traffic")))
        db[kw]["sources"].add("segugio_ahrefs")

    # GSC mother
    for r in gsc_mother:
        kw = (r.get("Top queries") or "").strip().lower()
        if not kw:
            continue
        db[kw]["gsc_clicks"] = max(db[kw]["gsc_clicks"], to_int(r.get("Clicks")))
        db[kw]["gsc_impr"] = max(db[kw]["gsc_impr"], to_int(r.get("Impressions")))
        db[kw]["gsc_pos"] = to_float(r.get("Position"))
        db[kw]["sources"].add("gsc_mother")

    # GSC all (pattern)
    for r in gsc_all:
        kw = (r.get("Top queries") or "").strip().lower()
        if not kw:
            continue
        # solo aggiunge se gsc non già popolato dal mother
        if db[kw]["gsc_clicks"] == 0:
            db[kw]["gsc_clicks"] = to_int(r.get("Clicks"))
        if db[kw]["gsc_impr"] == 0:
            db[kw]["gsc_impr"] = to_int(r.get("Impressions"))
        if db[kw]["gsc_pos"] is None:
            db[kw]["gsc_pos"] = to_float(r.get("Position"))
        db[kw]["sources"].add("gsc_all")

    return dict(db)


# --- SCORING ---------------------------------------------------------------

def score_kw(kw: str, data: dict) -> float:
    """Opportunity score di una singola kw."""
    vol = data["volume"]
    kd = data["kd"] if data["kd"] is not None else 30
    impressions = data["gsc_impr"]

    if vol == 0 and impressions == 0:
        return 0.0

    opportunity = vol * (100 - min(kd, 100)) / 100
    gsc_boost = impressions / 10
    return opportunity + gsc_boost


def assign_kw_to_urls(
    kw_db: dict[str, dict], fornitore: str
) -> dict[str, list[tuple[str, dict, float]]]:
    """
    Mappa ogni kw all'URL key. Ritorna {url_key: [(kw, data, score), ...]}.
    """
    buckets: dict[str, list] = defaultdict(list)
    for kw, data in kw_db.items():
        if not kw_is_commercial(kw):
            continue
        url_key = map_kw_to_url(kw, fornitore)
        if url_key is None:
            continue
        s = score_kw(kw, data)
        if s <= 0:
            continue
        buckets[url_key].append((kw, data, s))
    return buckets


URL_KEY_TO_PATH = {
    "luce": "/{fornitore}/offerte/luce/",
    "luce_fisso": "/{fornitore}/offerte/luce/prezzo-fisso/",
    "luce_variabile": "/{fornitore}/offerte/luce/prezzo-variabile/",
    "gas": "/{fornitore}/offerte/gas/",
    "gas_fisso": "/{fornitore}/offerte/gas/prezzo-fisso/",
    "gas_variabile": "/{fornitore}/offerte/gas/prezzo-variabile/",
    "fisso_generic": "/{fornitore}/offerte/prezzo-fisso/",
    "variabile_generic": "/{fornitore}/offerte/prezzo-variabile/",
}


def compute_url_scores(buckets: dict, fornitore: str) -> dict[str, dict]:
    """Per ogni URL key → dict con score totale + intent bonus + dati aggregati."""
    out = {}
    for url_key, kws in buckets.items():
        raw_score = sum(s for _, _, s in kws)
        bonus = INTENT_BONUS.get(url_key, 0)
        final_score = raw_score * (1 + bonus)
        total_vol = sum(d["volume"] for _, d, _ in kws)
        kds = [d["kd"] for _, d, _ in kws if d["kd"] is not None]
        avg_kd = sum(kds) / len(kds) if kds else 0
        total_impr = sum(d["gsc_impr"] for _, d, _ in kws)
        total_clicks = sum(d["gsc_clicks"] for _, d, _ in kws)
        out[url_key] = {
            "url": URL_KEY_TO_PATH[url_key].replace("{fornitore}", fornitore),
            "raw_score": raw_score,
            "intent_bonus_pct": bonus * 100,
            "score": final_score,
            "total_volume": total_vol,
            "avg_kd": avg_kd,
            "total_impressions": total_impr,
            "total_clicks": total_clicks,
            "kw_count": len(kws),
            "kws": sorted(kws, key=lambda x: -x[2]),  # by score desc
        }
    return out


# --- ANTI-OVERLAP / ANTI-CANNIBALIZATION -----------------------------------

def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


HORIZONTAL_PAIRS = [
    ("luce_fisso", "fisso_generic"),
    ("gas_fisso", "fisso_generic"),
    ("luce_variabile", "variabile_generic"),
    ("gas_variabile", "variabile_generic"),
]


def apply_anti_overlap(scores: dict, kw_threshold=0.30) -> tuple[dict, list[str]]:
    """
    Rimuove URL con overlap orizzontale > threshold.
    Tieni quella con score più alto.
    """
    notes = []
    discarded = set()
    for a, b in HORIZONTAL_PAIRS:
        if a not in scores or b not in scores:
            continue
        if a in discarded or b in discarded:
            continue
        kws_a = {kw for kw, _, _ in scores[a]["kws"]}
        kws_b = {kw for kw, _, _ in scores[b]["kws"]}
        j = jaccard(kws_a, kws_b)
        if j > kw_threshold:
            loser = a if scores[a]["score"] < scores[b]["score"] else b
            winner = b if loser == a else a
            discarded.add(loser)
            notes.append(
                f"Overlap orizzontale {scores[a]['url']} ↔ {scores[b]['url']} "
                f"(Jaccard {j:.2f}). Tenuto {scores[winner]['url']} (score {scores[winner]['score']:.0f}), "
                f"scartato {scores[loser]['url']} (score {scores[loser]['score']:.0f})."
            )
    for k in discarded:
        scores[k]["status"] = "discarded_overlap"
    return scores, notes


PARENT_CHILD = [
    ("luce", ["luce_fisso", "luce_variabile"]),
    ("gas", ["gas_fisso", "gas_variabile"]),
]


def apply_anti_cannibalization(scores: dict) -> tuple[dict, list[str]]:
    """
    Regola parent/child verticale:
      - parent_score > sum(children) → solo parent
      - both children > 0.6 * parent → 2 figli, no parent
      - else parent + figlio più forte
    """
    notes = []
    for parent, children in PARENT_CHILD:
        if parent not in scores:
            # parent assente → figli passano standalone se presenti
            continue
        present_children = [c for c in children if c in scores and scores[c].get("status") != "discarded_overlap"]
        if not present_children:
            continue

        p_score = scores[parent]["score"]
        c_scores = {c: scores[c]["score"] for c in present_children}
        c_total = sum(c_scores.values())

        if p_score > c_total:
            for c in present_children:
                scores[c]["status"] = "discarded_cannib_parent_wins"
            notes.append(
                f"Parent {scores[parent]['url']} (score {p_score:.0f}) > somma figli "
                f"({c_total:.0f}). Solo parent, scartati: {', '.join(scores[c]['url'] for c in present_children)}."
            )
        elif len(present_children) == 2 and all(s > 0.6 * p_score for s in c_scores.values()):
            scores[parent]["status"] = "discarded_cannib_split_wins"
            notes.append(
                f"Split su figli {', '.join(scores[c]['url'] for c in present_children)} "
                f"(entrambi > 60% del parent {scores[parent]['url']}). Scartato parent."
            )
        else:
            # parent + figlio più forte
            if len(present_children) == 1:
                # parent + l'unico figlio, no overlap da risolvere
                pass
            else:
                weaker = min(c_scores, key=lambda k: c_scores[k])
                scores[weaker]["status"] = "discarded_cannib_weaker_child"
                notes.append(
                    f"Parent {scores[parent]['url']} + figlio più forte. "
                    f"Scartato figlio più debole {scores[weaker]['url']} (score {scores[weaker]['score']:.0f})."
                )
    return scores, notes


# --- REPORT ---------------------------------------------------------------

def generate_report(
    fornitore: str,
    scores: dict,
    overlap_notes: list[str],
    cannib_notes: list[str],
    inputs_meta: dict,
    soft_cap: int = 4,
    min_score: float = 500.0,
) -> str:
    today = date.today().isoformat()

    # Status: keep / sub_min / discarded_*
    for k, s in scores.items():
        if s.get("status"):
            continue
        if s["score"] < min_score:
            s["status"] = "discarded_below_min"
        else:
            s["status"] = "keep_candidate"

    keepers = [k for k, s in scores.items() if s["status"] == "keep_candidate"]
    keepers_sorted = sorted(keepers, key=lambda k: -scores[k]["score"])
    chosen = keepers_sorted[:soft_cap]
    overflow = keepers_sorted[soft_cap:]

    lines = []
    lines.append(f"# Decision report — {fornitore.upper()}")
    lines.append("")
    lines.append(f"**Data:** {today}")
    lines.append(f"**Fornitore:** {fornitore}")
    lines.append(f"**Pagine consigliate:** {len(chosen)} (di 8 candidate, soft cap {soft_cap})")
    lines.append(f"**Soglia minima score:** {min_score:.0f}")
    lines.append("")

    lines.append("## TL;DR")
    if not chosen:
        lines.append("- Nessuna pagina supera la soglia minima. Vedere sezione `Pagine scartate` per dettagli.")
    else:
        for k in chosen:
            s = scores[k]
            top_kw = s["kws"][0][0] if s["kws"] else "n/a"
            lines.append(
                f"- `{s['url']}` — score **{s['score']:.0f}** "
                f"(vol {s['total_volume']}, KD avg {s['avg_kd']:.1f}, kw top: `{top_kw}`)"
            )
    lines.append("")

    lines.append("## Dati input")
    for k, v in inputs_meta.items():
        lines.append(f"- {k}: {v}")
    lines.append("- Top 2 competitors (fissi): `tariffe.segugio.it`, `www.facile.it`")
    lines.append("")

    lines.append("## Scoring per candidate URL")
    lines.append("")
    lines.append("| URL | Score | Vol tot | KD avg | GSC impr | KW | Verdict |")
    lines.append("|---|---:|---:|---:|---:|---:|---|")
    all_keys_sorted = sorted(scores.keys(), key=lambda k: -scores[k]["score"])
    for k in all_keys_sorted:
        s = scores[k]
        verdict_map = {
            "keep_candidate": "TIENI" if k in chosen else "SOPRA SOGLIA — fuori cap",
            "discarded_overlap": "SCARTA — overlap orizzontale",
            "discarded_cannib_parent_wins": "SCARTA — parent vince",
            "discarded_cannib_split_wins": "SCARTA — split su figli",
            "discarded_cannib_weaker_child": "SCARTA — figlio più debole",
            "discarded_below_min": "SCARTA — sotto soglia",
        }
        verdict = verdict_map.get(s["status"], s["status"])
        lines.append(
            f"| `{s['url']}` | {s['score']:.0f} | {s['total_volume']} | "
            f"{s['avg_kd']:.1f} | {s['total_impressions']} | {s['kw_count']} | {verdict} |"
        )
    # URL non presenti nei dati (no kw assegnata)
    all_url_keys = set(URL_KEY_TO_PATH.keys())
    missing = all_url_keys - set(scores.keys())
    for k in sorted(missing):
        url = URL_KEY_TO_PATH[k].replace("{fornitore}", fornitore)
        lines.append(f"| `{url}` | 0 | 0 | n/a | 0 | 0 | SCARTA — nessuna kw assegnata |")
    lines.append("")

    if chosen:
        lines.append("## Pagine scelte (con motivazione)")
        lines.append("")
        for i, k in enumerate(chosen, 1):
            s = scores[k]
            lines.append(f"### {i}. `{s['url']}`")
            lines.append("")
            lines.append(f"- **Score finale:** {s['score']:.0f} (raw {s['raw_score']:.0f} + intent bonus {s['intent_bonus_pct']:.0f}%)")
            lines.append(f"- **Volume tot kw:** {s['total_volume']}")
            lines.append(f"- **KD medio:** {s['avg_kd']:.1f}")
            lines.append(f"- **GSC clicks/impr:** {s['total_clicks']} / {s['total_impressions']}")
            lines.append(f"- **N° kw assegnate:** {s['kw_count']}")
            lines.append("- **Top kw target:**")
            for kw, data, sc in s["kws"][:8]:
                pos_str = f"papernest pos {data['ppn_pos']}" if data['ppn_pos'] else "papernest non in top 100"
                comp_str = f"seg {data['seg_pos'] or '-'} / fac {data['fac_pos'] or '-'}"
                lines.append(
                    f"  - `{kw}` — vol {data['volume']}, KD {data['kd']}, "
                    f"score {sc:.0f}, {pos_str}, comp: {comp_str}"
                )
            # motivazione qualitativa
            motivazione = build_motivazione(k, s)
            lines.append(f"- **Perché tieni:** {motivazione}")
            lines.append("")

    lines.append("## Pagine scartate")
    lines.append("")
    discarded_keys = [k for k in all_keys_sorted if scores[k]["status"].startswith("discarded")]
    overflow_keys = overflow
    if not discarded_keys and not overflow_keys and not missing:
        lines.append("Nessuna pagina scartata.")
    else:
        for k in discarded_keys:
            s = scores[k]
            reason_map = {
                "discarded_overlap": "overlap orizzontale > 30% Jaccard con altra candidate",
                "discarded_cannib_parent_wins": "parent ha score > somma figli — solo parent vince",
                "discarded_cannib_split_wins": "split su figli vince — parent ridondante",
                "discarded_cannib_weaker_child": "figlio più debole, parent + figlio più forte già coperti",
                "discarded_below_min": f"score {s['score']:.0f} sotto soglia {min_score:.0f}",
            }
            lines.append(f"- `{s['url']}` (score {s['score']:.0f}) — {reason_map.get(s['status'], s['status'])}")
        for k in overflow_keys:
            s = scores[k]
            lines.append(
                f"- `{s['url']}` (score {s['score']:.0f}) — sopra soglia ma fuori soft cap {soft_cap}. "
                f"Considerare in seconda ondata."
            )
        for k in sorted(missing):
            url = URL_KEY_TO_PATH[k].replace("{fornitore}", fornitore)
            lines.append(f"- `{url}` — nessuna kw del dataset si mappa su questa URL.")
    lines.append("")

    if overlap_notes or cannib_notes:
        lines.append("## Note logiche applicate")
        lines.append("")
        for n in overlap_notes:
            lines.append(f"- {n}")
        for n in cannib_notes:
            lines.append(f"- {n}")
        lines.append("")

    lines.append("## Note Pipeline 2 (template)")
    lines.append("")
    if chosen:
        for k in chosen:
            s = scores[k]
            lines.append(f"- `{s['url']}` → {pipeline2_hint(k)}")
    lines.append("")

    return "\n".join(lines)


def build_motivazione(url_key: str, s: dict) -> str:
    pieces = []
    if s["total_volume"] > 2000:
        pieces.append(f"alto volume aggregato ({s['total_volume']} ricerche/mese)")
    elif s["total_volume"] > 500:
        pieces.append(f"volume medio ({s['total_volume']} ricerche/mese)")
    if s["avg_kd"] < 20:
        pieces.append(f"KD basso ({s['avg_kd']:.1f}) — rankabile rapidamente")
    elif s["avg_kd"] < 35:
        pieces.append(f"KD medio ({s['avg_kd']:.1f}) — fattibile con buon contenuto")
    if s["total_impressions"] > 1000:
        pieces.append(f"GSC mostra già {s['total_impressions']} impressions intercettate (intent confermato)")
    if "fisso" in url_key or "variabile" in url_key:
        pieces.append("intent transazionale specifico (utente sa cosa cerca)")
    return ". ".join(pieces).capitalize() + "." if pieces else "Sopra soglia minima."


def pipeline2_hint(url_key: str) -> str:
    hints = {
        "luce": "tabella offerte luce A2A + comparatore + FAQ tariffe luce",
        "luce_fisso": "focus prezzo bloccato 12/24 mesi + simulatore costo annuo + comparativa con prezzo libero",
        "luce_variabile": "spiegazione meccanismo PUN/indicizzato + storico prezzo variabile + chi conviene",
        "gas": "tabella offerte gas + meccanismo PSV/Smc + costo standard medio",
        "gas_fisso": "prezzo Smc bloccato + scenari riscaldamento + comparativa tutela",
        "gas_variabile": "indice PSV + storico mercato gas + breakdown spesa annua",
        "fisso_generic": "vantaggi prezzo fisso cross-categoria + offerte luce+gas dual fisso + FAQ",
        "variabile_generic": "vantaggi prezzo variabile + scenari mercato + per chi conviene + FAQ",
    }
    return hints.get(url_key, "template generico")


# --- MAIN ------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fornitore", help="slug fornitore (es. a2a, enel, eni)")
    ap.add_argument("--input-subdir", default="", help="sottocartella in input/ (opzionale)")
    ap.add_argument("--soft-cap", type=int, default=4)
    ap.add_argument("--min-score", type=float, default=500.0)
    args = ap.parse_args()

    base = Path(__file__).parent / args.fornitore
    input_dir = base / "input"
    if args.input_subdir:
        input_dir = input_dir / args.input_subdir
    output_dir = base / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_dir.exists():
        print(f"ERROR: input dir not found: {input_dir}", file=sys.stderr)
        sys.exit(1)

    # Path mapping (file naming flessibile)
    files = {p.name.lower(): p for p in input_dir.iterdir() if p.is_file()}

    def find(*candidates):
        for c in candidates:
            for name, path in files.items():
                if c.lower() in name:
                    return path
        return None

    p_ahrefs_kw = find("ahrefs_kw", "ahrefs_main_kw")
    p_content_gap = find("content_gap", "content-gap", "ahrefs_content_gap")
    p_facile = find("facile_ahrefs", "facile.it", "ahrefs_facile")
    p_segugio = find("segugio_ahrefs", "segugio.it", "ahrefs_segugio")
    p_gsc_mother = find("queries_mother", "gsc_mother_page")
    p_gsc_all = find("queries_all", "gsc_supplier_pattern")

    print(f"Loading inputs from: {input_dir}")
    print(f"  ahrefs_kw       → {p_ahrefs_kw}")
    print(f"  content_gap     → {p_content_gap}")
    print(f"  facile_ahrefs   → {p_facile}")
    print(f"  segugio_ahrefs  → {p_segugio}")
    print(f"  gsc_mother      → {p_gsc_mother}")
    print(f"  gsc_all         → {p_gsc_all}")

    ahrefs_kw = load_csv(p_ahrefs_kw) if p_ahrefs_kw else []
    content_gap = load_csv(p_content_gap) if p_content_gap else []
    facile = load_csv(p_facile) if p_facile else []
    segugio = load_csv(p_segugio) if p_segugio else []
    gsc_mother = load_csv(p_gsc_mother) if p_gsc_mother else []
    gsc_all = load_csv(p_gsc_all) if p_gsc_all else []

    print(f"Rows loaded: ahrefs={len(ahrefs_kw)} gap={len(content_gap)} "
          f"facile={len(facile)} segugio={len(segugio)} gsc_m={len(gsc_mother)} gsc_all={len(gsc_all)}")

    kw_db = build_kw_dataset(ahrefs_kw, content_gap, facile, segugio, gsc_mother, gsc_all)
    print(f"Unique keywords: {len(kw_db)}")

    buckets = assign_kw_to_urls(kw_db, args.fornitore)
    for url_key, kws in buckets.items():
        print(f"  {url_key}: {len(kws)} kw assigned")

    scores = compute_url_scores(buckets, args.fornitore)
    scores, overlap_notes = apply_anti_overlap(scores)
    scores, cannib_notes = apply_anti_cannibalization(scores)

    inputs_meta = {
        "Ahrefs main kw rows": len(ahrefs_kw),
        "Content gap rows": len(content_gap),
        "Facile rows": len(facile),
        "Segugio rows": len(segugio),
        "GSC mother queries": len(gsc_mother),
        "GSC all queries": len(gsc_all),
        "Keywords totali analizzate": len(kw_db),
        "Keywords commerciali (post stop-list)": sum(1 for kw in kw_db if kw_is_commercial(kw)),
    }

    report = generate_report(
        fornitore=args.fornitore,
        scores=scores,
        overlap_notes=overlap_notes,
        cannib_notes=cannib_notes,
        inputs_meta=inputs_meta,
        soft_cap=args.soft_cap,
        min_score=args.min_score,
    )

    out_path = output_dir / "decision_report.md"
    out_path.write_text(report, encoding="utf-8")
    print(f"\nReport written: {out_path}")


if __name__ == "__main__":
    main()
