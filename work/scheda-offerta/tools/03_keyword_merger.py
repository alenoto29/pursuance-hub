#!/usr/bin/env python3
"""
Tool 03: Keyword Merger
Carica e unifica GSC export + Ahrefs exports in un keyword master JSON.
Applica cluster detection, intent classification, e priority scoring.

Input obbligatori:
  input/gsc_export.csv       — colonne: Query, Clicks, Impressions, CTR, Position
  input/ahrefs_keywords.csv  — colonne: Keyword, Volume, KD, CPC, Current position
  input/ahrefs_content_gap.csv — colonne: Keyword, Volume, KD, + colonne competitor

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/03_keyword_merger.py
"""

import csv
import json
import os
import sys
from datetime import datetime

GSC_CSV = "input/gsc_export.csv"
AHREFS_KW_CSV = "input/ahrefs_keywords.csv"
AHREFS_GAP_CSV = "input/ahrefs_content_gap.csv"
PAPERNEST_ORGANIC_CSV = "input/papernest_organic.csv"   # optional extra source
COMPETITOR_PARSED = ".tmp/competitor_parsed.json"
OUTPUT_PATH = ".tmp/keyword_master.json"


# --- Intent classifier ---
TRANSACTIONAL_SIGNALS = [
    "attivare", "sottoscriv", "offerta", "prezzo", "costo", "convenien",
    "risparmio", "migliore", "confronto", "quanto costa", "tariff",
    "passa a", "cambio", "switch", "bolletta", "preventivo", "calcola",
    "economica", "sconto", "promozione", "fixa time", "plenitude",
]
INFORMATIONAL_SIGNALS = [
    "cos'è", "cose", "cos ", "come funziona", "come", "quando",
    "perché", "guida", "spiegazione", "significato", "differenza",
    "definizione", "che cosa", "cosa si intende", "che vuol dire",
]
NAVIGATIONAL_SIGNALS = [
    "plenitude", "eni luce", "eniplenitude", "papernest", "segugio",
    "comparatore", "portale offerte", "arera",
]


def classify_intent(kw):
    kw_lower = kw.lower()
    for signal in INFORMATIONAL_SIGNALS:
        if signal in kw_lower:
            return "informational"
    for signal in NAVIGATIONAL_SIGNALS:
        if signal in kw_lower and len(kw_lower.split()) <= 3:
            return "navigational"
    for signal in TRANSACTIONAL_SIGNALS:
        if signal in kw_lower:
            return "transactional"
    return "informational"


# --- Cluster mapper ---
CLUSTER_SEEDS = {
    "primary": [
        "plenitude fixa time", "fixa time luce", "offerta fixa time",
        "fixa time web luce", "plenitude fixa", "fixa time plenitude",
    ],
    "tariff_type": [
        "prezzo fisso luce", "tariffa fissa luce", "luce prezzo fisso",
        "tariffa bioraria", "fascia f1", "fascia f91", "fascia oraria",
        "monoraria", "bioraria", "tariff", "prezzo bloccato",
    ],
    "comparison": [
        "migliore offerta luce", "offerte luce mercato libero",
        "confronto offerte luce", "comparatore offerte", "offerte luce",
        "offerta luce conveniente", "offerte energia", "confronta offerte",
        "classifica offerte luce", "top offerte luce",
        "conviene", "vale la pena", "è buona", "alternativa", "vs ",
        "confronto", "recensioni", "recensione", "opinioni", "parere",
        "forum", "scheda", "affidabile", "giudizi",
    ],
    "brand": [
        "plenitude offerte", "eni luce", "eniplenitude", "plenitude energia",
        "plenitude gas", "plenitude luce", "offerte plenitude",
    ],
    "enti_regolatori": [
        "arera", "pun", "mercato libero energia", "mercato tutelato",
        "servizio di maggior tutela", "mercato libero luce",
        "prezzo unico nazionale", "tutele graduali",
    ],
    "cost_calculation": [
        "quanto pago luce", "calcola bolletta", "stima bolletta",
        "bolletta luce media", "consumi medi luce", "kwh prezzo",
        "costo kwh", "prezzo kwh luce", "tariffe luce 2026",
        " prezzo", " costo", "quanto costa", "euro kwh", "euro al kwh",
        "prezzo fisso", "prezzo bloccato", "costi fissi",
    ],
}


def assign_cluster(kw):
    kw_lower = kw.lower()
    for cluster, seeds in CLUSTER_SEEDS.items():
        if any(seed in kw_lower for seed in seeds):
            return cluster
    return "long_tail"


def score_priority(kw_row):
    """Priority score 0-100 based on volume, KD, position, intent, CPC."""
    score = 0.0

    # Volume / impressions weight (up to 30 pts)
    volume = kw_row.get("volume") or kw_row.get("impressions") or 0
    score += min(30, volume / 50)

    # KD inverse weight (lower KD = easier = higher priority, up to 20 pts)
    kd = kw_row.get("kd") or 50
    score += max(0, 20 - kd / 5)

    # Position weight (striking distance 4-20 = 25 pts; position 1-3 = 8 pts)
    pos = kw_row.get("position_gsc") or kw_row.get("position_ahrefs") or 99
    if 4 <= pos <= 20:
        score += 25
    elif pos < 4:
        score += 8

    # Intent bonus (transactional = +15)
    if kw_row.get("intent") == "transactional":
        score += 15

    # CPC proxy for commercial value (up to 10 pts)
    cpc = kw_row.get("cpc") or 0
    score += min(10, cpc * 3)

    # Content gap bonus (+5)
    if kw_row.get("content_gap"):
        score += 5

    return round(min(100, score), 1)


def safe_float(val, default=None):
    if val is None:
        return default
    try:
        return float(str(val).replace(",", ".").replace("%", "").strip())
    except (ValueError, AttributeError):
        return default


def safe_int(val, default=0):
    try:
        return int(str(val).replace(",", "").replace(".", "").strip())
    except (ValueError, AttributeError):
        return default


def check_inputs():
    """Check required input files exist."""
    missing = []
    for path in [GSC_CSV, AHREFS_KW_CSV, AHREFS_GAP_CSV]:
        if not os.path.exists(path):
            missing.append(path)
    if missing:
        print("ERRORE: File input mancanti:")
        for m in missing:
            print(f"  MISSING: {m}")
        print("\nFornire i file CSV prima di eseguire questo tool.")
        print("Vedi workflows/seo-scheda-offerta.md per istruzioni.")
        sys.exit(1)


def load_gsc(path):
    """Load GSC export CSV. Returns list of keyword dicts."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        # Normalize column names (GSC uses different names in different locales)
        header_map = {}
        for h in headers:
            h_lower = h.lower().strip()
            if "query" in h_lower or "keyword" in h_lower:
                header_map["query"] = h
            elif "click" in h_lower:
                header_map["clicks"] = h
            elif "impression" in h_lower:
                header_map["impressions"] = h
            elif "ctr" in h_lower:
                header_map["ctr"] = h
            elif "posiz" in h_lower or "position" in h_lower or "pos" in h_lower:
                header_map["position"] = h

        for raw in reader:
            kw = (raw.get(header_map.get("query", ""), "") or "").strip().lower()
            if not kw:
                continue
            rows.append({
                "keyword": kw,
                "clicks": safe_int(raw.get(header_map.get("clicks", ""), 0)),
                "impressions": safe_int(raw.get(header_map.get("impressions", ""), 0)),
                "ctr": safe_float(raw.get(header_map.get("ctr", ""), "0")) or 0.0,
                "position_gsc": safe_float(raw.get(header_map.get("position", ""), "99")) or 99.0,
                "source": "GSC",
            })
    return rows


def load_ahrefs_kw(path):
    """Load Ahrefs Keyword Explorer export."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        header_map = {}
        for h in headers:
            h_lower = h.lower().strip()
            if "keyword" in h_lower:
                header_map["keyword"] = h
            elif "volume" in h_lower:
                header_map["volume"] = h
            elif "difficulty" in h_lower or h_lower == "kd":
                header_map["kd"] = h
            elif "cpc" in h_lower:
                header_map["cpc"] = h
            elif "position" in h_lower or "posiz" in h_lower:
                header_map["position"] = h

        for raw in reader:
            kw = (raw.get(header_map.get("keyword", ""), "") or "").strip().lower()
            if not kw:
                continue
            rows.append({
                "keyword": kw,
                "volume": safe_int(raw.get(header_map.get("volume", ""), 0)),
                "kd": safe_float(raw.get(header_map.get("kd", ""), "50")) or 50.0,
                "cpc": safe_float(raw.get(header_map.get("cpc", ""), "0")) or 0.0,
                "position_ahrefs": safe_float(raw.get(header_map.get("position", ""), "99")) or 99.0,
                "source": "AHREFS_KW",
            })
    return rows


def load_ahrefs_gap(path):
    """Load Ahrefs Content Gap export. Marks as content_gap=True."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        header_map = {}
        for h in headers:
            h_lower = h.lower().strip()
            if h_lower == "keyword":
                header_map["keyword"] = h
            elif "volume" in h_lower:
                header_map["volume"] = h
            elif "difficulty" in h_lower or h_lower == "kd":
                header_map["kd"] = h
            elif h_lower == "cpc":
                header_map["cpc"] = h
            # Competitor positions (written by 00b_prepare_inputs.py)
            elif h_lower == "segugio_pos":
                header_map["segugio_pos"] = h
            elif h_lower == "selectra_pos":
                header_map["selectra_pos"] = h

        for raw in reader:
            kw = (raw.get(header_map.get("keyword", ""), "") or "").strip().lower()
            if not kw:
                continue
            rows.append({
                "keyword": kw,
                "volume": safe_int(raw.get(header_map.get("volume", ""), 0)),
                "kd": safe_float(raw.get(header_map.get("kd", ""), "50")) or 50.0,
                "cpc": safe_float(raw.get(header_map.get("cpc", ""), "0")) or 0.0,
                "content_gap": True,
                "source": "AHREFS_GAP",
                # competitor positions for context (not used in scoring)
                "competitor_segugio_pos": safe_float(raw.get(header_map.get("segugio_pos", ""), "")),
                "competitor_selectra_pos": safe_float(raw.get(header_map.get("selectra_pos", ""), "")),
            })
    return rows


def load_papernest_organic(path):
    """Load papernest.it organic keywords (Fixa Time filtered). Optional source."""
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        header_map = {}
        for h in headers:
            h_lower = h.lower().strip()
            if h_lower == "keyword":
                header_map["keyword"] = h
            elif "volume" in h_lower:
                header_map["volume"] = h
            elif "difficulty" in h_lower or h_lower == "kd":
                header_map["kd"] = h
            elif h_lower == "cpc":
                header_map["cpc"] = h
            elif "current position" in h_lower:
                header_map["position"] = h

        for raw in reader:
            kw = (raw.get(header_map.get("keyword", ""), "") or "").strip().lower()
            if not kw:
                continue
            rows.append({
                "keyword": kw,
                "volume": safe_int(raw.get(header_map.get("volume", ""), 0)),
                "kd": safe_float(raw.get(header_map.get("kd", ""), "50")) or 50.0,
                "cpc": safe_float(raw.get(header_map.get("cpc", ""), "0")) or 0.0,
                "position_ahrefs": safe_float(raw.get(header_map.get("position", ""), "99")) or 99.0,
                "source": "PAPERNEST_ORGANIC",
            })
    return rows


def merge_keywords(gsc_rows, ahrefs_rows, gap_rows, organic_rows=None):
    """Merge all sources, deduplicate by keyword, enrich fields."""
    master = {}

    for row in gsc_rows:
        kw = row["keyword"]
        if kw not in master:
            master[kw] = {
                "keyword": kw,
                "cluster": assign_cluster(kw),
                "intent": classify_intent(kw),
                "volume": 0,
                "kd": None,
                "cpc": None,
                "position_gsc": row["position_gsc"],
                "position_ahrefs": None,
                "clicks": row["clicks"],
                "impressions": row["impressions"],
                "ctr": row["ctr"],
                "content_gap": False,
                "sources": ["GSC"],
                "priority_score": 0,
            }
        else:
            existing = master[kw]
            existing["clicks"] = max(existing.get("clicks", 0), row["clicks"])
            existing["impressions"] = max(existing.get("impressions", 0), row["impressions"])
            existing["position_gsc"] = row["position_gsc"]
            if "GSC" not in existing["sources"]:
                existing["sources"].append("GSC")

    for row in ahrefs_rows:
        kw = row["keyword"]
        if kw not in master:
            master[kw] = {
                "keyword": kw,
                "cluster": assign_cluster(kw),
                "intent": classify_intent(kw),
                "volume": row["volume"],
                "kd": row["kd"],
                "cpc": row["cpc"],
                "position_gsc": None,
                "position_ahrefs": row["position_ahrefs"],
                "clicks": 0,
                "impressions": 0,
                "ctr": None,
                "content_gap": False,
                "sources": ["AHREFS_KW"],
                "priority_score": 0,
            }
        else:
            existing = master[kw]
            if row["volume"]:
                existing["volume"] = row["volume"]
            if row["kd"] is not None:
                existing["kd"] = row["kd"]
            if row["cpc"] is not None:
                existing["cpc"] = row["cpc"]
            existing["position_ahrefs"] = row["position_ahrefs"]
            if "AHREFS_KW" not in existing["sources"]:
                existing["sources"].append("AHREFS_KW")

    for row in gap_rows:
        kw = row["keyword"]
        if kw not in master:
            master[kw] = {
                "keyword": kw,
                "cluster": assign_cluster(kw),
                "intent": classify_intent(kw),
                "volume": row["volume"],
                "kd": row["kd"],
                "cpc": row.get("cpc"),
                "position_gsc": None,
                "position_ahrefs": None,
                "clicks": 0,
                "impressions": 0,
                "ctr": None,
                "content_gap": True,
                "sources": ["AHREFS_GAP"],
                "priority_score": 0,
            }
        else:
            existing = master[kw]
            existing["content_gap"] = True
            if row["volume"] and not existing.get("volume"):
                existing["volume"] = row["volume"]
            if row.get("cpc") and not existing.get("cpc"):
                existing["cpc"] = row["cpc"]
            if "AHREFS_GAP" not in existing["sources"]:
                existing["sources"].append("AHREFS_GAP")

    # Merge papernest organic (extra signal — adds position data for papernest.it rankings)
    if organic_rows:
        for row in organic_rows:
            kw = row["keyword"]
            if kw not in master:
                master[kw] = {
                    "keyword": kw,
                    "cluster": assign_cluster(kw),
                    "intent": classify_intent(kw),
                    "volume": row["volume"],
                    "kd": row["kd"],
                    "cpc": row.get("cpc"),
                    "position_gsc": None,
                    "position_ahrefs": row.get("position_ahrefs"),
                    "clicks": 0,
                    "impressions": 0,
                    "ctr": None,
                    "content_gap": False,
                    "sources": ["PAPERNEST_ORGANIC"],
                    "priority_score": 0,
                }
            else:
                existing = master[kw]
                # Enrich with position if we don't have ahrefs position yet
                if row.get("position_ahrefs") and not existing.get("position_ahrefs"):
                    existing["position_ahrefs"] = row["position_ahrefs"]
                if row["volume"] and not existing.get("volume"):
                    existing["volume"] = row["volume"]
                if "PAPERNEST_ORGANIC" not in existing["sources"]:
                    existing["sources"].append("PAPERNEST_ORGANIC")

    # Compute priority scores
    result = list(master.values())
    for row in result:
        row["priority_score"] = score_priority(row)

    # Sort by priority descending
    result.sort(key=lambda r: r["priority_score"], reverse=True)
    return result


def run():
    check_inputs()
    os.makedirs(".tmp", exist_ok=True)

    print("Carico GSC export...")
    gsc_rows = load_gsc(GSC_CSV)
    print(f"  {len(gsc_rows)} keyword da GSC")

    print("Carico Ahrefs Keyword Explorer...")
    ahrefs_rows = load_ahrefs_kw(AHREFS_KW_CSV)
    print(f"  {len(ahrefs_rows)} keyword da Ahrefs KW")

    print("Carico Ahrefs Content Gap...")
    gap_rows = load_ahrefs_gap(AHREFS_GAP_CSV)
    print(f"  {len(gap_rows)} keyword da Content Gap")

    print("Carico Papernest Organic (opzionale)...")
    organic_rows = load_papernest_organic(PAPERNEST_ORGANIC_CSV)
    if organic_rows:
        print(f"  {len(organic_rows)} keyword da Papernest Organic")
    else:
        print("  (file non trovato o vuoto — skipped)")

    print("Unificazione e enrichment...")
    keywords = merge_keywords(gsc_rows, ahrefs_rows, gap_rows, organic_rows)

    # Build cluster summary
    cluster_counts = {}
    for row in keywords:
        c = row["cluster"]
        cluster_counts[c] = cluster_counts.get(c, 0) + 1

    output = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "total_keywords": len(keywords),
        "cluster_summary": cluster_counts,
        "keywords": keywords,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nKeyword master: {len(keywords)} keyword totali")
    print(f"Cluster distribution:")
    for cluster, count in sorted(cluster_counts.items(), key=lambda x: -x[1]):
        print(f"  {cluster}: {count}")
    print(f"\nTop 10 per priority score:")
    for row in keywords[:10]:
        print(f"  [{row['priority_score']:5.1f}] {row['keyword']} ({row['cluster']}, {row['intent']})")
    print(f"\nOutput: {OUTPUT_PATH}")


if __name__ == "__main__":
    run()
