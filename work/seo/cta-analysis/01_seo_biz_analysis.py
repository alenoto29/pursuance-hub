"""
Step 1 — SEO × Biz analysis on 407 URLs from cluster report
Input:
  - input2/cta_cluster_report_finale.xlsx                (407 URL target)
  - input2/CTA ANALISI -KPIs.csv                         (business KPIs)
  - input2/https___...-2026-04-13/Pages.csv              (GSC chunk 1)
  - input2/https___...-2026-04-13 (1)/Pages.csv          (GSC chunk 2)

Output:
  - .tmp/seo_biz_merged.csv              — tutte le 407 con dati merged
  - .tmp/seo_biz_analysis.xlsx           — tab per action group
"""

import csv
import re
from pathlib import Path
from collections import Counter
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from statistics import median

ROOT = Path(__file__).parent
IN = ROOT / "input2"
TMP = ROOT / ".tmp"
TMP.mkdir(exist_ok=True)

CLUSTER_XLSX = IN / "cta_cluster_report_finale.xlsx"
KPIS_CSV = IN / "CTA ANALISI -KPIs.csv"
GSC_1 = IN / "https___www.papernest.it_-Performance-on-Search-2026-04-13" / "Pages.csv"
GSC_2 = IN / "https___www.papernest.it_-Performance-on-Search-2026-04-13 (1)" / "Pages.csv"

SIMULATOR_URL = "https://www.papernest.it/luce-gas/compara/simulatore-bolletta-luce-gas/"


def norm_url(u: str) -> str:
    """Normalize URL for cross-dataset matching (GSC has www+https, KPI has no proto/www)."""
    u = u.strip()
    for p in ("https://www.", "http://www.", "https://", "http://"):
        if u.startswith(p):
            u = u[len(p):]
            break
    return u.rstrip("/")

# ---------------------------------------------------------------------------
# Intent classification (same logic as 00_classify_and_score.py)
# ---------------------------------------------------------------------------
NAV_PATTERNS = [r"numero-verde", r"contatti", r"area-clienti", r"modulistica",
    r"login", r"accesso", r"registrazione", r"app-mobile", r"bolletta-online",
    r"autolettura", r"servizio-clienti", r"sede-legale", r"reclamo",
    r"codice-cliente", r"codice-pod", r"codice-pdr"]
TRANS_PATTERNS = [r"voltura", r"subentro", r"allacci", r"disdetta", r"recesso",
    r"cambio-fornitore", r"cambio-operatore", r"attivazione",
    r"trasloco", r"chiudere-contratto", r"cessazione",
    r"come-passare", r"passaggio", r"switch",
    r"contratto", r"stipulare", r"sottoscri", r"preventivo", r"richiesta"]
COMP_PATTERNS = [r"offert[aei]", r"tariff[aei]", r"recensioni", r"opinioni",
    r"confronto", r"-vs-", r"-o-", r"migliori",
    r"conviene", r"vantaggi", r"svantaggi", r"classifica", r"comparazione"]


def classify_intent(url: str) -> str:
    u = url.lower()
    for p in NAV_PATTERNS:
        if re.search(p, u): return "navigazionale"
    for p in TRANS_PATTERNS:
        if re.search(p, u): return "transazionale"
    for p in COMP_PATTERNS:
        if re.search(p, u): return "comparativa"
    return "informazionale"


# ---------------------------------------------------------------------------
# 1. Load target URLs from cluster report
# ---------------------------------------------------------------------------
wb = openpyxl.load_workbook(CLUSTER_XLSX, data_only=True)
ws = wb[wb.sheetnames[0]]
target_urls = set()  # original (canonical: https://www...) form
for row in ws.iter_rows(values_only=True):
    for c in row:
        if isinstance(c, str) and c.startswith("http"):
            target_urls.add(c.strip())

target_urls.discard(SIMULATOR_URL)
# Lookup by normalized key
target_by_norm = {norm_url(u): u for u in target_urls}
target_norm_set = set(target_by_norm.keys())
print(f"Target URLs from cluster report: {len(target_urls)} (simulator excluded)")


# ---------------------------------------------------------------------------
# 2. Load GSC data (both chunks merged)
# ---------------------------------------------------------------------------
def parse_pct(s: str) -> float:
    if not s: return 0.0
    return float(s.replace("%", "").replace(",", ".").strip()) / 100


def load_gsc(path: Path) -> dict:
    out = {}
    with open(path, encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        for row in r:
            url = row["Top pages"].strip()
            out[norm_url(url)] = {
                "clicks": int(row["Clicks"] or 0),
                "impressions": int(row["Impressions"] or 0),
                "ctr": parse_pct(row["CTR"]),
                "position": float((row["Position"] or "0").replace(",", ".")),
            }
    return out


gsc = {**load_gsc(GSC_1), **load_gsc(GSC_2)}
print(f"GSC pages loaded: {len(gsc)}")
matched_gsc = target_norm_set & set(gsc.keys())
print(f"  matched with target: {len(matched_gsc)} / {len(target_urls)}")


# ---------------------------------------------------------------------------
# 3. Load business KPIs
# ---------------------------------------------------------------------------
def sf(v, d=0.0):
    if not v or v == "null": return d
    try: return float(v)
    except ValueError: return d


kpis = {}
with open(KPIS_CSV, encoding="utf-8-sig") as f:
    r = csv.DictReader(f)
    for row in r:
        url = row["url"].strip()
        if not url or url == "null": continue
        kpis[norm_url(url)] = {
            "clicks_gsc_kpi": sf(row["clicks_gsc"]),
            "clicks_ga": sf(row["clicks_ga"]),
            "Ps": sf(row["Ps"]),
            "PPs": sf(row["PPs"]),
            "APs": sf(row["APs"]),
            "clients_e": sf(row["clients_e"]),
            "CM1_e": sf(row["CM1_e"]),
            "CM3_e": sf(row["CM3_e"]),
            "C2P": sf(row["C2P"]),
            "C2PP": sf(row["C2PP"]),
            "TR": sf(row["TR"]),
        }

matched_kpi = target_norm_set & set(kpis.keys())
print(f"KPIs loaded: {len(kpis)}")
print(f"  matched with target: {len(matched_kpi)} / {len(target_urls)}")

missing_kpi = target_norm_set - set(kpis.keys())
missing_gsc = target_norm_set - set(gsc.keys())
if missing_kpi:
    print(f"  ⚠ {len(missing_kpi)} target URL senza KPI")
if missing_gsc:
    print(f"  ⚠ {len(missing_gsc)} target URL senza GSC")


# ---------------------------------------------------------------------------
# 4. Merge into unified rows
# ---------------------------------------------------------------------------
rows = []
for url in sorted(target_urls):
    nk = norm_url(url)
    k = kpis.get(nk, {})
    g = gsc.get(nk, {})
    rows.append({
        "url": url,
        "intent": classify_intent(url),
        # GSC
        "gsc_clicks": g.get("clicks", 0),
        "gsc_impressions": g.get("impressions", 0),
        "gsc_ctr": g.get("ctr", 0.0),
        "gsc_position": g.get("position", 0.0),
        # Biz
        "PPs": k.get("PPs", 0.0),
        "TR": k.get("TR", 0.0),
        "clicks_ga": k.get("clicks_ga", 0.0),
        "CM3_e": k.get("CM3_e", 0.0),
        "Ps": k.get("Ps", 0.0),
        "APs": k.get("APs", 0.0),
        "clients_e": k.get("clients_e", 0.0),
        "C2P": k.get("C2P", 0.0),
        "has_kpi": nk in kpis,
        "has_gsc": nk in gsc,
    })


# ---------------------------------------------------------------------------
# 5. Business score (weights as SPEC, normalized WITHIN intent group)
# ---------------------------------------------------------------------------
W_PPS, W_TR, W_GA, W_CM3 = 0.35, 0.25, 0.25, 0.15

intents = {r["intent"] for r in rows}
for intent in intents:
    group = [r for r in rows if r["intent"] == intent]
    for col in ["PPs", "TR", "clicks_ga", "CM3_e"]:
        vals = [g[col] for g in group]
        mx = max(vals) if vals else 1
        if mx <= 0: mx = 1
        for g in group:
            g[f"{col}_norm"] = g[col] / mx

for r in rows:
    r["biz_score"] = (
        W_PPS * r.get("PPs_norm", 0) +
        W_TR * r.get("TR_norm", 0) +
        W_GA * r.get("clicks_ga_norm", 0) +
        W_CM3 * r.get("CM3_e_norm", 0)
    )


# ---------------------------------------------------------------------------
# 6. SEO score (global normalization on 407, weights from user)
#    0.40 clicks + 0.30 impressions + 0.20 (1 - position_norm) + 0.10 ctr
# ---------------------------------------------------------------------------
W_CLICKS, W_IMPR, W_POS, W_CTR = 0.40, 0.30, 0.20, 0.10

max_clicks = max((r["gsc_clicks"] for r in rows), default=1) or 1
max_impr = max((r["gsc_impressions"] for r in rows), default=1) or 1
# position: clip to [1, 100], lower is better
POS_CAP = 100

for r in rows:
    r["clicks_norm"] = r["gsc_clicks"] / max_clicks
    r["impr_norm"] = r["gsc_impressions"] / max_impr
    pos = r["gsc_position"] if r["gsc_position"] > 0 else POS_CAP
    r["pos_norm"] = min(pos, POS_CAP) / POS_CAP
    r["ctr_norm"] = min(r["gsc_ctr"], 1.0)
    r["seo_score"] = (
        W_CLICKS * r["clicks_norm"] +
        W_IMPR * r["impr_norm"] +
        W_POS * (1 - r["pos_norm"]) +
        W_CTR * r["ctr_norm"]
    )


# ---------------------------------------------------------------------------
# 7. SEO qualitative flags (on pages that have GSC data)
# ---------------------------------------------------------------------------
def pctile(vals: list[float], p: float) -> float:
    if not vals: return 0
    s = sorted(vals)
    k = int(len(s) * p)
    k = min(k, len(s) - 1)
    return s[k]


impr_vals = [r["gsc_impressions"] for r in rows if r["gsc_impressions"] > 0]
clicks_vals = [r["gsc_clicks"] for r in rows if r["gsc_clicks"] > 0]
ctr_vals = [r["gsc_ctr"] for r in rows if r["gsc_ctr"] > 0]

p10_impr = pctile(impr_vals, 0.10)
p50_impr = pctile(impr_vals, 0.50)
p75_impr = pctile(impr_vals, 0.75)
p25_ctr = pctile(ctr_vals, 0.25)
p75_clicks = pctile(clicks_vals, 0.75)

for r in rows:
    flags = []
    if not r["has_gsc"] or r["gsc_impressions"] == 0:
        flags.append("NO_GSC_DATA")
    else:
        if r["gsc_impressions"] < p10_impr:
            flags.append("DEAD")
        if r["gsc_impressions"] > p75_impr and r["gsc_ctr"] < p25_ctr:
            flags.append("SEO_OPPORTUNITY")
        if r["gsc_position"] > 15 and r["gsc_impressions"] > p50_impr:
            flags.append("RANKING_GAP")
        if r["gsc_position"] < 10 and r["gsc_clicks"] > p75_clicks and r["gsc_position"] > 0:
            flags.append("STRONG")
    r["seo_flags"] = "|".join(flags)


# ---------------------------------------------------------------------------
# 8. Quadrant + action assignment
#    Cut at median of the 407 pool (separately for biz and seo)
# ---------------------------------------------------------------------------
biz_median = median(r["biz_score"] for r in rows)
seo_median = median(r["seo_score"] for r in rows)
print(f"\nBiz median: {biz_median:.4f}")
print(f"SEO median: {seo_median:.4f}")


def assign_action(r: dict) -> tuple[str, str, int]:
    """Return (action_code, quadrant, priority). Lower priority number = higher urgency."""
    biz_bad = r["biz_score"] < biz_median
    seo_bad = r["seo_score"] < seo_median
    if biz_bad and not seo_bad:
        # Biz scarsa + SEO buona → PRIMARY: traffico sprecato, CTA non converte
        return ("A1a_REPLACE_CTA_HIGH_PRIORITY", "Biz↓ SEO↑", 1)
    if biz_bad and seo_bad:
        # Biz scarsa + SEO scarsa → PRIMARY (lower urgency): doppio flop
        return ("A1b_REPLACE_CTA_LOW_PRIORITY", "Biz↓ SEO↓", 2)
    if not biz_bad and seo_bad:
        # Biz buona + SEO scarsa → SECONDARY
        return ("A2_REVIEW_SEO_ONLY", "Biz↑ SEO↓", 3)
    # Biz buona + SEO buona
    return ("A3_KEEP", "Biz↑ SEO↑", 4)


for r in rows:
    action, quadrant, priority = assign_action(r)
    r["action"] = action
    r["quadrant"] = quadrant
    r["priority"] = priority


# ---------------------------------------------------------------------------
# 9. Sort + output CSV
# ---------------------------------------------------------------------------
rows.sort(key=lambda r: (r["priority"], -r["seo_score"], -r["biz_score"]))

CSV_COLS = [
    "priority", "action", "quadrant", "url", "intent",
    "biz_score", "seo_score",
    "PPs", "TR", "clicks_ga", "CM3_e",
    "gsc_clicks", "gsc_impressions", "gsc_ctr", "gsc_position",
    "seo_flags", "has_kpi", "has_gsc",
]

CSV_OUT = TMP / "seo_biz_merged.csv"
with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=CSV_COLS, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        out = {}
        for c in CSV_COLS:
            v = r.get(c, "")
            if isinstance(v, float):
                if c in ("biz_score", "seo_score", "TR", "gsc_ctr", "C2P"):
                    out[c] = round(v, 4)
                else:
                    out[c] = round(v, 2)
            else:
                out[c] = v
        w.writerow(out)
print(f"\nSaved: {CSV_OUT} ({len(rows)} rows)")


# ---------------------------------------------------------------------------
# 10. XLSX output — one tab per action group
# ---------------------------------------------------------------------------
XLSX_OUT = TMP / "seo_biz_analysis.xlsx"
wb_out = openpyxl.Workbook()
wb_out.remove(wb_out.active)

ACTION_LABELS = {
    "A1a_REPLACE_CTA_HIGH_PRIORITY": ("A1a · Biz↓ SEO↑ (priorità 1)", "FFC7CE"),
    "A1b_REPLACE_CTA_LOW_PRIORITY":  ("A1b · Biz↓ SEO↓ (priorità 2)", "FFE699"),
    "A2_REVIEW_SEO_ONLY":            ("A2 · Biz↑ SEO↓ (priorità 3)", "BDD7EE"),
    "A3_KEEP":                       ("A3 · Biz↑ SEO↑ keep",          "C6E0B4"),
}

header_fill = PatternFill("solid", fgColor="305496")
header_font = Font(bold=True, color="FFFFFF")

XLSX_COLS = CSV_COLS

# Summary sheet first
summary = wb_out.create_sheet("Summary")
summary.append(["Action", "Label", "# URL", "% sul totale"])
for c in summary[1]:
    c.font = header_font; c.fill = header_fill

action_counts = Counter(r["action"] for r in rows)
total = len(rows)
for act, (label, _) in ACTION_LABELS.items():
    n = action_counts.get(act, 0)
    summary.append([act, label, n, f"{n/total*100:.1f}%"])

summary.append([])
summary.append(["Biz score median", round(biz_median, 4)])
summary.append(["SEO score median", round(seo_median, 4)])
summary.append(["Totale URL analizzate", total])
summary.append(["URL con KPI", sum(1 for r in rows if r["has_kpi"])])
summary.append(["URL con GSC", sum(1 for r in rows if r["has_gsc"])])

summary.append([])
summary.append(["Intent distribution"])
for k, v in Counter(r["intent"] for r in rows).most_common():
    summary.append([k, v])

summary.append([])
summary.append(["SEO flag distribution"])
flag_counter = Counter()
for r in rows:
    for f in r["seo_flags"].split("|"):
        if f: flag_counter[f] += 1
for k, v in flag_counter.most_common():
    summary.append([k, v])

for col in summary.columns:
    mx = max(len(str(c.value)) for c in col if c.value is not None)
    summary.column_dimensions[col[0].column_letter].width = min(mx + 2, 50)


# Per-action sheets
def write_sheet(ws, rs):
    ws.append(XLSX_COLS)
    for c in ws[1]:
        c.font = header_font; c.fill = header_fill
        c.alignment = Alignment(horizontal="center")
    for r in rs:
        row = []
        for c in XLSX_COLS:
            v = r.get(c, "")
            if isinstance(v, float):
                if c in ("biz_score", "seo_score", "TR", "gsc_ctr"):
                    v = round(v, 4)
                else:
                    v = round(v, 2)
            row.append(v)
        ws.append(row)
    # Column widths
    widths = {"url": 70, "seo_flags": 28, "action": 32, "quadrant": 12, "intent": 16}
    for i, c in enumerate(XLSX_COLS, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = widths.get(c, 12)
    ws.freeze_panes = "A2"


for act, (label, color) in ACTION_LABELS.items():
    tab_rows = [r for r in rows if r["action"] == act]
    if not tab_rows: continue
    name = act.split("_")[0]
    ws = wb_out.create_sheet(name)
    ws.sheet_properties.tabColor = color
    write_sheet(ws, tab_rows)

# All-in-one sheet
ws_all = wb_out.create_sheet("ALL")
write_sheet(ws_all, rows)

wb_out.save(XLSX_OUT)
print(f"Saved: {XLSX_OUT}")

# Console summary
print("\n=== ACTION DISTRIBUTION ===")
for act, (label, _) in ACTION_LABELS.items():
    n = action_counts.get(act, 0)
    print(f"  {label:<45} {n:>4}  ({n/total*100:>5.1f}%)")

print("\n=== TOP 10 A1a (Biz↓ SEO↑ — priorità massima) ===")
a1a = [r for r in rows if r["action"] == "A1a_REPLACE_CTA_HIGH_PRIORITY"][:10]
for r in a1a:
    u = r["url"][-65:] if len(r["url"]) > 65 else r["url"]
    print(f"  {u:<65} biz={r['biz_score']:.3f} seo={r['seo_score']:.3f} PPs={r['PPs']:.0f} clicks={r['gsc_clicks']}")
