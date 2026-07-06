"""
Step 0 — Classify pages by intent + score + assign CTA pattern + select top 150
Output: .tmp/top150_patterns.csv  (50 info + 50 trans + 50 nav with CTA pattern)
        .tmp/all_classified.csv   (tutte le 777 pagine classificate)
"""

import csv
import re
from pathlib import Path
from collections import Counter

INPUT = Path("input2/CTA ANALISI -KPIs.csv")
TMP = Path(".tmp")
TMP.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Intent classification via URL patterns
# ---------------------------------------------------------------------------

NAV_PATTERNS = [
    r"numero-verde", r"contatti", r"area-clienti", r"modulistica",
    r"login", r"accesso", r"registrazione", r"app-mobile", r"bolletta-online",
    r"autolettura", r"servizio-clienti", r"sede-legale", r"reclamo",
    r"codice-cliente", r"codice-pod", r"codice-pdr",
]

TRANS_PATTERNS = [
    r"voltura", r"subentro", r"allacci", r"disdetta", r"recesso",
    r"cambio-fornitore", r"cambio-operatore", r"attivazione",
    r"trasloco", r"chiudere-contratto", r"cessazione",
    r"come-passare", r"passaggio", r"switch",
    r"contratto", r"stipulare", r"sottoscri",
    r"preventivo", r"richiesta",
]

COMP_PATTERNS = [
    r"offert[aei]", r"tariff[aei]", r"recensioni", r"opinioni",
    r"confronto", r"-vs-", r"-o-", r"migliori",
    r"conviene", r"vantaggi", r"svantaggi",
    r"classifica", r"comparazione",
]


def classify_intent(url: str) -> str:
    url_lower = url.lower()
    for p in NAV_PATTERNS:
        if re.search(p, url_lower):
            return "navigazionale"
    for p in TRANS_PATTERNS:
        if re.search(p, url_lower):
            return "transazionale"
    for p in COMP_PATTERNS:
        if re.search(p, url_lower):
            return "comparativa"
    return "informazionale"


# ---------------------------------------------------------------------------
# 2. Load data
# ---------------------------------------------------------------------------

def safe_float(val, default=0.0):
    if not val or val == "null":
        return default
    try:
        return float(val)
    except ValueError:
        return default


rows = []
with open(INPUT, encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for r in reader:
        url = r["url"].strip()
        if not url or url == "null":
            continue
        rows.append({
            "url": url,
            "clicks_gsc": safe_float(r["clicks_gsc"]),
            "clicks_ga": safe_float(r["clicks_ga"]),
            "Ps": safe_float(r["Ps"]),
            "PPs": safe_float(r["PPs"]),
            "APs": safe_float(r["APs"]),
            "clients_e": safe_float(r["clients_e"]),
            "CM1_e": safe_float(r["CM1_e"]),
            "CM3_e": safe_float(r["CM3_e"]),
            "C2P": safe_float(r["C2P"]),
            "C2PP": safe_float(r["C2PP"]),
            "TR": safe_float(r["TR"]),
            "intent": classify_intent(url),
        })

print(f"Loaded {len(rows)} pages (excluded null URLs)")

intent_counts = Counter(r["intent"] for r in rows)
print("\nIntent distribution:")
for intent, count in intent_counts.most_common():
    print(f"  {intent}: {count}")

# ---------------------------------------------------------------------------
# 3. Scoring
# ---------------------------------------------------------------------------
# Weights: PPs 35%, TR 25%, clicks_ga 25%, CM3 15%

def normalize_column(data: list[dict], col: str) -> None:
    values = [d[col] for d in data]
    max_val = max(values) if values else 1
    if max_val == 0:
        max_val = 1
    for d in data:
        d[f"{col}_norm"] = d[col] / max_val


for intent in intent_counts:
    group = [r for r in rows if r["intent"] == intent]
    for col in ["PPs", "TR", "clicks_ga", "CM3_e"]:
        normalize_column(group, col)
    for g in group:
        for r in rows:
            if r["url"] == g["url"]:
                for col in ["PPs", "TR", "clicks_ga", "CM3_e"]:
                    r[f"{col}_norm"] = g[f"{col}_norm"]

W_PPS = 0.35
W_TR = 0.25
W_CLICKS = 0.25
W_CM3 = 0.15

for r in rows:
    r["score"] = (
        W_PPS * r.get("PPs_norm", 0) +
        W_TR * r.get("TR_norm", 0) +
        W_CLICKS * r.get("clicks_ga_norm", 0) +
        W_CM3 * r.get("CM3_e_norm", 0)
    )

# ---------------------------------------------------------------------------
# 4. CTA Pattern assignment
# ---------------------------------------------------------------------------
# 8 patterns — see SPEC_CTA_PATTERNS.md for full docs
#
# P1: Call (mid) + X-or-Y (fine)         → Nav standard
# P2: Call (mid) + Tool (3/4)            → Nav high-PPs, low-TR (leaky funnel)
# P3: Landing statica (mid) + X-or-Y (fine) → Info basso traffico
# P4: Landing statica (mid) + Tool (3/4)    → Info alto traffico
# P5: Call (mid) + Landing statica (3/4)    → Trans standard
# P6: Tool (3/4) + X-or-Y (fine)           → Comp / Info engaged
# P7: Landing statica (mid) + Landing statica (3/4) → Info zero-PPs, alto traffico
# P8: Tool (mid) + Call (3/4)              → Trans high-intent

def assign_pattern(r: dict) -> str:
    intent = r["intent"]
    pps = r["PPs"]
    tr = r["TR"]
    ga = r["clicks_ga"]

    if intent == "navigazionale":
        # P2 if leaky funnel (many PPs but low TR), else P1
        if pps >= 10 and tr < 0.10:
            return "P2"
        return "P1"

    elif intent == "transazionale":
        # P8 if high-intent (decent TR or high GA), else P5
        if tr >= 0.15 or (ga > 500 and pps >= 2):
            return "P8"
        return "P5"

    elif intent == "comparativa":
        # Always P6: Tool + X-or-Y (user is comparing)
        return "P6"

    else:  # informazionale
        # P7 if zero PPs + decent traffic (untapped)
        if pps == 0 and ga > 200:
            return "P7"
        # P4 if high traffic (GA > 500) or high internal traffic (GA >> GSC)
        gsc = r["clicks_gsc"]
        if ga > 500:
            return "P4"
        if gsc > 0 and ga / gsc > 3 and ga > 200:
            return "P4"
        # P3 default for info
        return "P3"


for r in rows:
    r["pattern"] = assign_pattern(r)

# Pattern distribution
pattern_counts = Counter(r["pattern"] for r in rows)
print("\nPattern distribution (all 777 pages):")
for p in sorted(pattern_counts):
    print(f"  {p}: {pattern_counts[p]}")

# ---------------------------------------------------------------------------
# 5. Select top 50 per intent group
# ---------------------------------------------------------------------------

info_pages = sorted([r for r in rows if r["intent"] == "informazionale"],
                    key=lambda x: x["score"], reverse=True)
trans_pages = sorted([r for r in rows if r["intent"] == "transazionale"],
                     key=lambda x: x["score"], reverse=True)
nav_pages = sorted([r for r in rows if r["intent"] == "navigazionale"],
                   key=lambda x: x["score"], reverse=True)
comp_pages = sorted([r for r in rows if r["intent"] == "comparativa"],
                    key=lambda x: x["score"], reverse=True)

top50_info = info_pages[:50]
top50_trans = trans_pages[:50]
top50_nav = nav_pages[:50]

top150 = top50_info + top50_trans + top50_nav

print(f"\nSelected 150 pages:")
print(f"  50 informazionali (score: {top50_info[0]['score']:.3f} → {top50_info[-1]['score']:.3f})")
print(f"  50 transazionali  (score: {top50_trans[0]['score']:.3f} → {top50_trans[-1]['score']:.3f})")
print(f"  50 navigazionali  (score: {top50_nav[0]['score']:.3f} → {top50_nav[-1]['score']:.3f})")

# Pattern distribution within top 150
top_pattern_counts = Counter(r["pattern"] for r in top150)
print(f"\nPattern distribution (top 150):")
for p in sorted(top_pattern_counts):
    print(f"  {p}: {top_pattern_counts[p]}")

# ---------------------------------------------------------------------------
# 6. Output
# ---------------------------------------------------------------------------

OUT_COLS = ["url", "intent", "pattern", "score", "clicks_gsc", "clicks_ga",
            "PPs", "TR", "CM3_e", "C2P"]

def write_csv(path, data, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        writer.writeheader()
        for d in data:
            out = {}
            for c in cols:
                v = d.get(c, "")
                if isinstance(v, float):
                    out[c] = round(v, 4) if c in ("score", "C2P", "TR", "C2PP") else round(v, 2)
                else:
                    out[c] = v
            writer.writerow(out)


# All classified
write_csv(TMP / "all_classified.csv",
          sorted(rows, key=lambda x: x["score"], reverse=True), OUT_COLS)
print(f"\nSaved: {TMP / 'all_classified.csv'} ({len(rows)} rows)")

# Top 150 with patterns
write_csv(TMP / "top150_patterns.csv",
          sorted(top150, key=lambda x: (x["intent"], -x["score"])), OUT_COLS)
print(f"Saved: {TMP / 'top150_patterns.csv'} ({len(top150)} rows)")

# ---------------------------------------------------------------------------
# 7. Summary tables
# ---------------------------------------------------------------------------

PATTERN_LABELS = {
    "P1": "Call + X-or-Y",
    "P2": "Call + Tool",
    "P3": "L.Statica + X-or-Y",
    "P4": "L.Statica + Tool",
    "P5": "Call + L.Statica",
    "P6": "Tool + X-or-Y",
    "P7": "L.Statica × 2",
    "P8": "Tool + Call",
}

for label, group_name, group in [
    ("INFORMAZIONALI", "info", top50_info),
    ("TRANSAZIONALI", "trans", top50_trans),
    ("NAVIGAZIONALI", "nav", top50_nav),
]:
    print(f"\n--- TOP 15 {label} ---")
    print(f"{'URL':<72} {'Pat':>4} {'PPs':>5} {'TR':>6} {'GA':>6} {'Score':>6}")
    for r in group[:15]:
        u = r['url'][-67:] if len(r['url']) > 67 else r['url']
        print(f"{u:<72} {r['pattern']:>4} {r['PPs']:>5.0f} {r['TR']:>6.1%} {r['clicks_ga']:>6.0f} {r['score']:>6.3f}")

# Comparative for reference
print(f"\n--- TOP 5 COMPARATIVE (non selezionate) ---")
for r in comp_pages[:5]:
    u = r['url'][-67:] if len(r['url']) > 67 else r['url']
    print(f"  {u:<67} {r['pattern']:>4} score={r['score']:.3f} PPs={r['PPs']:.0f}")
