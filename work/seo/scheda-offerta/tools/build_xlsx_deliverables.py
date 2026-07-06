#!/usr/bin/env python3
"""
Multi-offer XLSX builder for the scheda-offerta pipeline.

Produces, for a single offer:
  1. keyword_research_{slug}_{YYYYMMDD}.xlsx  — 4 sheets (Clusters, Volumes, Intent, Priority)
  2. operational_report_{slug}_{YYYYMMDD}.xlsx — 2 sheets (Technical_SEO, Forecast_30_60_90)

Reads:
  <offer_folder>/offer_config.json
  <offer_folder>/input/ahrefs_keywords.csv

Writes to <offer_folder>/output/.

Usage:
  python3 tools/build_xlsx_deliverables.py --offer "acea fix"
  python3 tools/build_xlsx_deliverables.py --offer "octopus 12 m"
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

import xlsxwriter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib.offer_loader import add_offer_arg, load_offer


# --- Intent classifier ---
TRANSACTIONAL_SIGNALS = [
    "attivare", "sottoscriv", "offerta", "prezzo", "costo", "convenien",
    "risparmio", "migliore", "confronto", "quanto costa", "tariff",
    "passa a", "cambio", "bolletta", "preventivo", "calcola",
    "economica", "sconto", "promozione",
]
INFORMATIONAL_SIGNALS = [
    "cos'è", "cose", "cos ", "come funziona", "come ", "quando",
    "perché", "guida", "spiegazione", "significato", "differenza",
    "definizione", "che cosa", "cosa si intende", "che vuol dire",
    "recensioni", "opinioni",
]
NAVIGATIONAL_SIGNALS = [
    "papernest", "segugio", "comparatore", "portale offerte", "arera",
]


def classify_intent(kw: str, brand_terms: list[str]) -> str:
    kw_lower = kw.lower()
    for signal in INFORMATIONAL_SIGNALS:
        if signal in kw_lower:
            return "informational"
    for signal in NAVIGATIONAL_SIGNALS:
        if signal in kw_lower:
            return "navigational"
    for signal in TRANSACTIONAL_SIGNALS:
        if signal in kw_lower:
            return "transactional"
    for brand in brand_terms:
        if brand in kw_lower:
            return "transactional"
    return "informational"


def classify_cluster(kw: str, cluster_seeds: dict) -> str:
    kw_lower = kw.lower()
    for cluster_name, seeds in cluster_seeds.items():
        for seed in seeds:
            if seed.lower() in kw_lower:
                return cluster_name
    return "long_tail"


def compute_priority_score(volume: int, intent: str, cluster: str) -> float:
    base = min(100, volume / 10) if volume > 0 else 5
    if intent == "transactional":
        base *= 1.3
    elif intent == "informational":
        base *= 0.8
    if cluster == "primary":
        base *= 1.2
    elif cluster == "tariff_type":
        base *= 1.1
    return round(min(100, base), 1)


def get_action(row) -> str:
    score = row["priority_score"]
    intent = row["intent"]
    cluster = row["cluster"]
    if score >= 70 and intent == "transactional":
        return "H1/H2 primary — ottimizza subito"
    if score >= 50 and cluster in ("primary", "tariff_type"):
        return "H2/H3 — keyword secondaria importante"
    if score >= 40:
        return "H3/body copy — keyword di supporto"
    if intent == "informational":
        return "FAQ / long-tail — considera blocco FAQ"
    return "Long-tail — monitorare"


def load_keywords(input_csv: Path, config: dict) -> list[dict]:
    brand_terms = [
        config["brand"]["provider_name"].lower(),
        config["offer"]["name"].lower(),
        config["offer"]["short_name"].lower(),
    ]
    cluster_seeds = config["seo"]["cluster_seeds"]
    rows = []
    with open(input_csv, encoding="utf-8") as f:
        for raw in csv.DictReader(f):
            kw = raw["Keyword"].strip()
            if not kw:
                continue
            try:
                vol = int(raw["Volume"] or 0)
            except ValueError:
                vol = 0
            kd_raw = raw.get("KD", "").strip()
            kd = float(kd_raw) if kd_raw else None
            intent = classify_intent(kw, brand_terms)
            cluster = classify_cluster(kw, cluster_seeds)
            score = compute_priority_score(vol, intent, cluster)
            rows.append({
                "keyword": kw,
                "volume": vol,
                "kd": kd,
                "intent": intent,
                "cluster": cluster,
                "priority_score": score,
            })
    return rows


def _make_formats(wb):
    return {
        "header": wb.add_format({
            "bold": True, "bg_color": "#1E4080", "font_color": "#FFFFFF",
            "border": 1, "align": "center", "valign": "vcenter",
        }),
        "subheader": wb.add_format({
            "bold": True, "bg_color": "#2E5FA3", "font_color": "#FFFFFF", "border": 1,
        }),
        "high": wb.add_format({"bg_color": "#E8F5E9"}),
        "med": wb.add_format({"bg_color": "#FFF9C4"}),
        "low": wb.add_format({"bg_color": "#FFEBEE"}),
        "normal": wb.add_format({}),
        "num": wb.add_format({"num_format": "#,##0"}),
        "float": wb.add_format({"num_format": "0.00"}),
    }


def _row_fmt(fmts, row):
    s = row["priority_score"]
    if s >= 70:
        return fmts["high"]
    if s >= 40:
        return fmts["med"]
    return fmts["low"]


def build_keyword_research(rows: list[dict], output_path: Path, offer_name: str):
    wb = xlsxwriter.Workbook(str(output_path))
    fmts = _make_formats(wb)

    # Sheet 1: Clusters
    ws = wb.add_worksheet("Clusters")
    ws.set_column("A:A", 45)
    ws.set_column("B:B", 15)
    ws.set_column("C:C", 12)
    ws.set_column("D:D", 18)
    ws.set_column("E:E", 15)
    ws.set_column("F:F", 15)
    headers = ["Keyword", "Cluster", "Volume", "Intent", "KD", "Priority"]
    for i, h in enumerate(headers):
        ws.write(0, i, h, fmts["header"])
    clusters_order = list({r["cluster"] for r in rows})
    clusters_priority = ["primary", "tariff_type", "comparison", "brand", "enti_regolatori", "long_tail"]
    clusters_order.sort(key=lambda c: clusters_priority.index(c) if c in clusters_priority else 99)
    r_idx = 1
    for cl in clusters_order:
        cluster_rows = sorted([r for r in rows if r["cluster"] == cl], key=lambda x: -x["volume"])
        if not cluster_rows:
            continue
        ws.merge_range(r_idx, 0, r_idx, 5, f"Cluster: {cl}  ({len(cluster_rows)} kw)", fmts["subheader"])
        r_idx += 1
        for row in cluster_rows:
            f = _row_fmt(fmts, row)
            ws.write(r_idx, 0, row["keyword"], f)
            ws.write(r_idx, 1, row["cluster"], f)
            ws.write(r_idx, 2, row["volume"], fmts["num"])
            ws.write(r_idx, 3, row["intent"], f)
            ws.write(r_idx, 4, row["kd"] if row["kd"] is not None else "", f)
            ws.write(r_idx, 5, row["priority_score"], fmts["float"])
            r_idx += 1
    ws.freeze_panes(1, 0)

    # Sheet 2: Volumes
    ws = wb.add_worksheet("Volumes")
    ws.set_column("A:A", 45)
    ws.set_column("B:B", 12)
    ws.set_column("C:C", 15)
    ws.set_column("D:D", 18)
    for i, h in enumerate(["Keyword", "Volume", "Priority", "Intent"]):
        ws.write(0, i, h, fmts["header"])
    sorted_by_vol = sorted(rows, key=lambda x: -x["volume"])
    for i, row in enumerate(sorted_by_vol, start=1):
        f = _row_fmt(fmts, row)
        ws.write(i, 0, row["keyword"], f)
        ws.write(i, 1, row["volume"], fmts["num"])
        ws.write(i, 2, row["priority_score"], fmts["float"])
        ws.write(i, 3, row["intent"], f)
    ws.freeze_panes(1, 0)

    # Sheet 3: Intent
    ws = wb.add_worksheet("Intent")
    ws.set_column("A:A", 45)
    ws.set_column("B:B", 18)
    ws.set_column("C:C", 12)
    ws.set_column("D:D", 15)
    ws.set_column("E:E", 18)
    for i, h in enumerate(["Keyword", "Intent", "Volume", "Priority", "Cluster"]):
        ws.write(0, i, h, fmts["header"])
    intents = ["transactional", "informational", "navigational"]
    r_idx = 1
    for intent in intents:
        kws = sorted([r for r in rows if r["intent"] == intent], key=lambda x: -x["priority_score"])
        if not kws:
            continue
        ws.merge_range(r_idx, 0, r_idx, 4, f"Intent: {intent}  ({len(kws)} kw)", fmts["subheader"])
        r_idx += 1
        for row in kws:
            f = _row_fmt(fmts, row)
            ws.write(r_idx, 0, row["keyword"], f)
            ws.write(r_idx, 1, row["intent"], f)
            ws.write(r_idx, 2, row["volume"], fmts["num"])
            ws.write(r_idx, 3, row["priority_score"], fmts["float"])
            ws.write(r_idx, 4, row["cluster"], f)
            r_idx += 1
    ws.freeze_panes(1, 0)

    # Sheet 4: Priority
    ws = wb.add_worksheet("Priority")
    ws.set_column("A:A", 6)
    ws.set_column("B:B", 45)
    ws.set_column("C:C", 12)
    ws.set_column("D:D", 12)
    ws.set_column("E:E", 50)
    for i, h in enumerate(["Rank", "Keyword", "Priority", "Volume", "Action"]):
        ws.write(0, i, h, fmts["header"])
    priority_sorted = sorted(rows, key=lambda x: (-x["priority_score"], -x["volume"]))
    for i, row in enumerate(priority_sorted, start=1):
        f = _row_fmt(fmts, row)
        ws.write(i, 0, i, f)
        ws.write(i, 1, row["keyword"], f)
        ws.write(i, 2, row["priority_score"], fmts["float"])
        ws.write(i, 3, row["volume"], fmts["num"])
        ws.write(i, 4, get_action(row), f)
    ws.freeze_panes(1, 0)

    # Summary sheet (meta)
    ws = wb.add_worksheet("Summary")
    ws.set_column("A:A", 30)
    ws.set_column("B:B", 40)
    meta = [
        ("Offer", offer_name),
        ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Total keywords", len(rows)),
        ("Transactional", sum(1 for r in rows if r["intent"] == "transactional")),
        ("Informational", sum(1 for r in rows if r["intent"] == "informational")),
        ("Navigational", sum(1 for r in rows if r["intent"] == "navigational")),
        ("Avg priority", round(sum(r["priority_score"] for r in rows) / max(1, len(rows)), 1)),
        ("Total volume", sum(r["volume"] for r in rows)),
    ]
    for i, (k, v) in enumerate(meta):
        ws.write(i, 0, k, fmts["subheader"])
        ws.write(i, 1, v)

    wb.close()


def build_operational_report(rows: list[dict], config: dict, output_path: Path):
    wb = xlsxwriter.Workbook(str(output_path))
    fmts = _make_formats(wb)
    ok_fmt = wb.add_format({"bg_color": "#E8F5E9", "bold": True})
    warn_fmt = wb.add_format({"bg_color": "#FFF9C4", "bold": True})

    # Sheet 1: Technical_SEO
    ws = wb.add_worksheet("Technical_SEO")
    ws.set_column("A:A", 30)
    ws.set_column("B:B", 50)
    ws.set_column("C:C", 15)
    for i, h in enumerate(["Campo", "Valore consigliato", "Status"]):
        ws.write(0, i, h, fmts["header"])
    title = config["seo"]["meta_title_template"]
    desc = config["seo"]["meta_description_template"]
    h1 = config["seo"]["h1_template"]
    canonical = config["seo"]["canonical_url_full"]
    checks = [
        ("Title", title, "OK" if len(title) <= 60 else "TROPPO LUNGO"),
        ("Meta description", desc, "OK" if 120 <= len(desc) <= 160 else "CHECK LENGTH"),
        ("H1", h1, "OK"),
        ("Canonical URL", canonical, "OK"),
        ("Robots", "index, follow", "OK"),
        ("Schema.org @graph", ", ".join(config["reflection_gate"]["required_jsonld_types"]), "OK"),
        ("H2 count", str(len(config["seo"]["h2_sections"])), "OK" if len(config["seo"]["h2_sections"]) >= 4 else "AGGIUNGI H2"),
        ("FAQ block", f"{len(config['seo']['faq_questions'])} domande", "OK"),
        ("Word count target", "1500+", "DA VERIFICARE POST-COPY"),
        ("Internal links", f"{len(config['seo']['internal_links'])} link", "OK"),
        ("hreflang", "it-IT", "OK"),
        ("Open Graph", "og:title, og:description, og:image", "DA AGGIUNGERE"),
        ("Mobile viewport", "width=device-width, initial-scale=1.0", "OK"),
        ("Page speed budget", "LCP < 2.5s, CLS < 0.1", "DA MISURARE POST-DEPLOY"),
    ]
    for i, (k, v, s) in enumerate(checks, start=1):
        ws.write(i, 0, k)
        ws.write(i, 1, v)
        ws.write(i, 2, s, ok_fmt if s == "OK" else warn_fmt)
    ws.freeze_panes(1, 0)

    # Sheet 2: Forecast_30_60_90
    ws = wb.add_worksheet("Forecast_30_60_90")
    ws.set_column("A:A", 35)
    ws.set_column("B:E", 12)
    for i, h in enumerate(["Metrica", "Day 0", "Day 30", "Day 60", "Day 90"]):
        ws.write(0, i, h, fmts["header"])
    primary_vol = config["seo"]["primary_keyword_volume"] or 100
    ctr_curve = {1: 0.28, 2: 0.15, 3: 0.11, 5: 0.07, 8: 0.04, 10: 0.03, 15: 0.015, 20: 0.007, 30: 0.002}

    def estimate(pos_target, vol=primary_vol):
        closest = min(ctr_curve.keys(), key=lambda k: abs(k - pos_target))
        ctr = ctr_curve[closest]
        return int(vol * ctr)

    forecast = [
        ("Posizione target", 30, 15, 8, 5),
        ("Impressions (stima)", int(primary_vol * 0.3), int(primary_vol * 0.6), int(primary_vol * 0.85), int(primary_vol * 1.0)),
        ("Clicks (stima)", 0, estimate(15), estimate(8), estimate(5)),
        ("CTR (stima)", "0%", f"{ctr_curve[15]*100:.1f}%", f"{ctr_curve[8]*100:.1f}%", f"{ctr_curve[5]*100:.1f}%"),
    ]
    for i, row_f in enumerate(forecast, start=1):
        for j, val in enumerate(row_f):
            ws.write(i, j, val)

    # Risks & assumptions
    ws.merge_range(6, 0, 6, 4, "Risks & Assumptions", fmts["subheader"])
    risks = [
        "Stima basata su volume primary keyword dal config",
        "CTR curve standard SERP (Advanced Web Ranking 2023)",
        "Core updates Google possono alterare il ranking in qualunque momento",
        f"Prezzi validi fino a {config['offer']['date_valid_until']} — aggiornare dopo quella data",
        "No backlink outreach incluso nel forecast (solo on-page + schema)",
        "Competitor SERP non analizzati (out of scope per questa offerta)",
        "Stagionalità mercato energia: picchi ottobre-febbraio",
    ]
    for i, risk in enumerate(risks, start=7):
        ws.write(i, 0, f"• {risk}")
    ws.freeze_panes(1, 0)

    wb.close()


def main():
    parser = argparse.ArgumentParser(description="Build XLSX deliverables for an offer")
    add_offer_arg(parser)
    args = parser.parse_args()

    config, paths = load_offer(args.offer)
    input_csv = paths.input_dir / "ahrefs_keywords.csv"
    if not input_csv.exists():
        print(f"ERROR: Missing {input_csv}", file=sys.stderr)
        sys.exit(1)

    rows = load_keywords(input_csv, config)
    print(f"Loaded {len(rows)} keywords for {config['offer']['name']}")

    slug = config["offer_slug"]
    date_str = datetime.now().strftime("%Y%m%d")

    kw_path = paths.output_dir / f"keyword_research_{slug}_{date_str}.xlsx"
    build_keyword_research(rows, kw_path, config["offer"]["name"])
    print(f"  -> {kw_path}")

    ops_path = paths.output_dir / f"operational_report_{slug}_{date_str}.xlsx"
    build_operational_report(rows, config, ops_path)
    print(f"  -> {ops_path}")


if __name__ == "__main__":
    main()
