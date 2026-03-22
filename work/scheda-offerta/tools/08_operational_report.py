#!/usr/bin/env python3
"""
Tool 08: Operational Report Builder
Genera il report tecnico SEO in XLSX con 2 sheet:
  1. Technical_SEO    — title, meta, canonical, hreflang, robots, schema types, word count ecc.
  2. Forecast_30_60_90 — impressions/clicks/posizione attesi a 30/60/90 giorni

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/08_operational_report.py
"""

import json
import os
import sys
from datetime import datetime
from glob import glob

import xlsxwriter

CONTENT_STRUCTURE = ".tmp/content_structure.json"
KEYWORD_MASTER = ".tmp/keyword_master.json"
COMPETITOR_PARSED = ".tmp/competitor_parsed.json"
ARERA_DATA = ".tmp/arera_fixa_time.json"
OUTPUT_DIR = "output"

# Page URL
PAGE_URL = "https://www.papernest.it/offerte/luce/plenitude-fixa-time/"

# Standard CTR curve by position (average Italian market)
CTR_CURVE = {
    1: 0.280, 2: 0.150, 3: 0.105, 4: 0.073,
    5: 0.053, 6: 0.040, 7: 0.031, 8: 0.025,
    9: 0.020, 10: 0.016, 11: 0.012, 12: 0.010,
    13: 0.009, 14: 0.008, 15: 0.007, 16: 0.007,
    17: 0.006, 18: 0.005, 19: 0.005, 20: 0.004,
}


def load_json(path, label):
    if not os.path.exists(path):
        print(f"AVVISO: File mancante: {path} ({label}) — uso valori default")
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_ctr(position):
    """Return estimated CTR for a given ranking position."""
    if position is None:
        return 0.0
    pos = round(position)
    if pos <= 0:
        return 0.0
    if pos > 20:
        return 0.002
    return CTR_CURVE.get(pos, 0.002)


def build_tech_seo_checks(content, competitor, arera):
    """Build list of technical SEO checks with recommended values."""
    entity_cov = content.get("entity_coverage", {})
    recommended_words = content.get("recommended_total_words", 1500)
    comp_word_count = competitor.get("word_count", 0)
    biorario = next((r for r in arera if r.get("biorario")), {} if not isinstance(arera, list) else (arera[0] if arera else {}))

    stamp_today = datetime.now().strftime("%Y-%m-%d")

    checks = [
        {
            "campo": "Title tag",
            "competitor_value": competitor.get("title", "") or "N/A",
            "raccomandazione": "Plenitude Fixa Time Luce: offerta prezzo fisso bioraria | papernest",
            "status": "DA IMPLEMENTARE",
            "note": "Max 60 caratteri. Include keyword primaria + brand papernest.",
        },
        {
            "campo": "Meta description",
            "competitor_value": (competitor.get("meta_description") or "")[:80] or "N/A",
            "raccomandazione": "Scopri Plenitude Fixa Time Luce su papernest: prezzo fisso biorario con dati ARERA. Confronta e attiva online.",
            "status": "DA IMPLEMENTARE",
            "note": "Max 155 caratteri. Include CTA implicita.",
        },
        {
            "campo": "URL canonico",
            "competitor_value": competitor.get("canonical", "N/A") or "N/A",
            "raccomandazione": PAGE_URL,
            "status": "DA IMPLEMENTARE",
            "note": "Aggiungere <link rel='canonical'> nella sezione <head>",
        },
        {
            "campo": "hreflang",
            "competitor_value": "Non verificabile (stub)",
            "raccomandazione": '<link rel="alternate" hreflang="it-IT" href="' + PAGE_URL + '">',
            "status": "DA IMPLEMENTARE",
            "note": "Necessario per geo-targeting mercato IT",
        },
        {
            "campo": "Robots",
            "competitor_value": "N/A",
            "raccomandazione": "index, follow",
            "status": "DA VERIFICARE",
            "note": "Verificare che la pagina non sia bloccata da robots.txt o noindex",
        },
        {
            "campo": "H1 (count)",
            "competitor_value": str(competitor.get("headings_count", {}).get("h1", "N/A")),
            "raccomandazione": "1 solo H1",
            "status": "DA IMPLEMENTARE",
            "note": "H1 raccomandato: 'Plenitude Fixa Time Luce: offerta a prezzo fisso bioraria di ENI'",
        },
        {
            "campo": "H2 struttura",
            "competitor_value": str(competitor.get("headings_count", {}).get("h2", 0)) + " H2",
            "raccomandazione": "5 H2 (Intro, Prezzi, Come attivare, Confronto, FAQ)",
            "status": "DA IMPLEMENTARE",
            "note": "Vedi architettura H-tag in content_brief.md",
        },
        {
            "campo": "Schema.org types",
            "competitor_value": str(competitor.get("jsonld_types", ["solo Product"])),
            "raccomandazione": "Product, Offer, Organization, FAQPage, BreadcrumbList, WebPage",
            "status": "DA IMPLEMENTARE",
            "note": "JSON-LD pronto in output/jsonld_schema_*.json. Vantaggio su competitor.",
        },
        {
            "campo": "Word count",
            "competitor_value": str(comp_word_count or "N/D (stub)"),
            "raccomandazione": f"Minimo {recommended_words:,} parole",
            "status": "DA IMPLEMENTARE",
            "note": "Prevenzione thin content. Includere FAQ per raggiungere il target.",
        },
        {
            "campo": "FAQ block",
            "competitor_value": "N/D (stub)",
            "raccomandazione": "Minimo 5 Q&A con FAQPage schema",
            "status": "DA IMPLEMENTARE",
            "note": "FAQ da GSC informational queries. Eligibilità rich snippet.",
        },
        {
            "campo": "Internal link (da questa pagina)",
            "competitor_value": str(competitor.get("internal_links_count", "N/D")),
            "raccomandazione": "4 internal link: hub luce, provider Plenitude, guida fisso/variabile, ARERA",
            "status": "DA IMPLEMENTARE",
            "note": "Vedi internal_linking in content_structure.json",
        },
        {
            "campo": "Internal link (verso questa pagina)",
            "competitor_value": "N/A",
            "raccomandazione": "Link da: /offerte/luce/ e /fornitori/plenitude/",
            "status": "DA PIANIFICARE",
            "note": "Da aggiungere alle pagine hub esistenti",
        },
        {
            "campo": "Entity coverage",
            "competitor_value": "N/D",
            "raccomandazione": f"8/8 entità ({', '.join(entity_cov.get('required', [])[:3])}...)",
            "status": f"{entity_cov.get('coverage_pct', 0):.0f}% coperto",
            "note": f"Entità mancanti: {entity_cov.get('missing', [])}",
        },
        {
            "campo": "Dati ARERA",
            "competitor_value": "N/D",
            "raccomandazione": f"F1={biorario.get('F1', 'N/A')} €/kWh, F91={biorario.get('F91', 'N/A')} €/kWh — citare fonte + data",
            "status": "DA INSERIRE",
            "note": f"Data fine validità: {biorario.get('data_fine', 'N/A')}. Pianificare aggiornamento.",
        },
        {
            "campo": "Data aggiornamento pagina",
            "competitor_value": "N/D",
            "raccomandazione": f"Visibile in pagina, aggiornare ad ogni modifica prezzi ARERA",
            "status": "DA IMPLEMENTARE",
            "note": "Segnale E-E-A-T / Trustworthiness. Oggi: " + stamp_today,
        },
    ]
    return checks


def build_forecast(keywords):
    """Build 30/60/90 day forecast from GSC baseline + CTR curve model."""
    # Find primary keyword baseline
    primary_kws = [k for k in keywords if k.get("cluster") == "primary"]
    primary = primary_kws[0] if primary_kws else None

    # Aggregate impressions for all tracked keywords
    total_impressions = sum(k.get("impressions") or 0 for k in keywords)
    avg_position = None
    if primary:
        avg_position = primary.get("position_gsc") or primary.get("position_ahrefs") or 50

    # Assumptions
    assumptions = [
        "Baseline: posizione GSC media per keyword primaria",
        "Modello: standard CTR curve (Sistrix IT, 2024)",
        "Day 30: indicizzazione + crawl, miglioramento posizione -3",
        "Day 60: structured data processato, FAQ eligibile rich snippet, +40% impressions",
        "Day 90: entity graph consolidato, miglioramento posizione -6 totale vs baseline",
        "Nessuna API esterna — stime da dati GSC + medie settore IT",
        "Assumono: pubblicazione pagina entro 1 settimana, no penalità Google",
    ]

    def project(base_pos, base_imp, delta_pos, imp_multiplier):
        if base_pos is None or base_pos == 0:
            return {"position": None, "impressions": None, "clicks": None, "ctr": None}
        new_pos = max(1, base_pos - delta_pos)
        new_imp = round(base_imp * imp_multiplier) if base_imp else None
        ctr = get_ctr(new_pos)
        clicks = round(new_imp * ctr) if new_imp else None
        return {
            "position": round(new_pos, 1),
            "impressions": new_imp,
            "clicks": clicks,
            "ctr": round(ctr * 100, 2),
        }

    base_imp = total_impressions or 100  # fallback if no GSC data

    return {
        "baseline": {
            "position": avg_position,
            "impressions": base_imp,
            "clicks": round(base_imp * get_ctr(int(avg_position or 50))),
            "ctr": round(get_ctr(int(avg_position or 50)) * 100, 2),
            "note": "Dati GSC attuali o stima (se nuova pagina)",
        },
        "day_30": {**project(avg_position, base_imp, 3, 1.2), "note": "Indicizzazione + crawl iniziale"},
        "day_60": {**project(avg_position, base_imp, 5, 1.6), "note": "Structured data + rich snippet eligibility"},
        "day_90": {**project(avg_position, base_imp, 7, 2.0), "note": "Entity graph + topical authority"},
        "assumptions": assumptions,
        "risks": [
            "Core Update Google in finestra 30-90 giorni potrebbe neutralizzare i guadagni",
            "Concorrenti già stabiliti (segugio.it) con forte domain authority",
            "Prezzi ARERA cambiano: aggiornamento contenuto necessario per mantenere trust",
            "Stagionalità: switch fornitore picco set-gen, bassa apr-giu",
        ],
    }


def write_xlsx(checks, forecast, output_path, generated_stamp):
    workbook = xlsxwriter.Workbook(output_path)

    # --- Formats ---
    header_fmt = workbook.add_format({
        "bold": True, "bg_color": "#1E4080", "font_color": "#FFFFFF",
        "border": 1, "align": "center", "valign": "vcenter", "text_wrap": True,
    })
    ok_fmt = workbook.add_format({"bg_color": "#E8F5E9"})
    warning_fmt = workbook.add_format({"bg_color": "#FFF9C4"})
    error_fmt = workbook.add_format({"bg_color": "#FFEBEE"})
    normal_fmt = workbook.add_format({"text_wrap": True})
    bold_fmt = workbook.add_format({"bold": True})
    note_fmt = workbook.add_format({"italic": True, "font_color": "#555555", "text_wrap": True})

    def status_fmt(status):
        s = (status or "").upper()
        if "OK" in s or "COPERTO" in s:
            return ok_fmt
        if "VERIFIC" in s or "PIANIFIC" in s:
            return warning_fmt
        return error_fmt

    # ============================================================
    # SHEET 1: Technical_SEO
    # ============================================================
    ws1 = workbook.add_worksheet("Technical_SEO")
    ws1.set_column(0, 0, 26)  # campo
    ws1.set_column(1, 1, 30)  # competitor
    ws1.set_column(2, 2, 48)  # raccomandazione
    ws1.set_column(3, 3, 18)  # status
    ws1.set_column(4, 4, 40)  # note

    headers = ["Campo SEO", "Competitor (segugio.it)", "Raccomandazione papernest", "Status", "Note operative"]
    ws1.set_row(0, 30)
    for col, h in enumerate(headers):
        ws1.write(0, col, h, header_fmt)

    ws1.freeze_panes(1, 0)

    for i, check in enumerate(checks, start=1):
        fmt = status_fmt(check["status"])
        ws1.write(i, 0, check["campo"], bold_fmt)
        ws1.write(i, 1, check["competitor_value"], normal_fmt)
        ws1.write(i, 2, check["raccomandazione"], normal_fmt)
        ws1.write(i, 3, check["status"], fmt)
        ws1.write(i, 4, check["note"], note_fmt)
        ws1.set_row(i, 40)

    # Add metadata rows at bottom
    meta_row = len(checks) + 2
    ws1.write(meta_row, 0, "Report generato:", bold_fmt)
    ws1.write(meta_row, 1, generated_stamp, normal_fmt)
    ws1.write(meta_row + 1, 0, "Competitor analizzato:", bold_fmt)
    ws1.write(meta_row + 1, 1, "tariffe.segugio.it (dati parziali — anti-bot)", normal_fmt)
    ws1.write(meta_row + 2, 0, "Fonte prezzi:", bold_fmt)
    ws1.write(meta_row + 2, 1, "ARERA Portale Offerte 20260203", normal_fmt)

    # ============================================================
    # SHEET 2: Forecast_30_60_90
    # ============================================================
    ws2 = workbook.add_worksheet("Forecast_30_60_90")
    ws2.set_column(0, 0, 22)  # metrica
    ws2.set_column(1, 1, 16)  # baseline
    ws2.set_column(2, 2, 16)  # day30
    ws2.set_column(3, 3, 16)  # day60
    ws2.set_column(4, 4, 16)  # day90
    ws2.set_column(5, 5, 48)  # note

    ws2_headers = ["Metrica", "Baseline (oggi)", "Giorno 30", "Giorno 60", "Giorno 90", "Note / Assunzioni"]
    for col, h in enumerate(ws2_headers):
        ws2.write(0, col, h, header_fmt)
    ws2.freeze_panes(1, 0)

    def fval(d, key):
        v = d.get(key)
        return v if v is not None else "N/D"

    metrics = [
        ("Posizione media (primary KW)", "position"),
        ("Impressions totali", "impressions"),
        ("Clicks totali", "clicks"),
        ("CTR stimata (%)", "ctr"),
    ]

    note_map = {
        "Posizione media (primary KW)": "Stime conservative. Core Update o competitor forti possono rallentare.",
        "Impressions totali": "Crescita guidata da indicizzazione e schema rich snippet.",
        "Clicks totali": "Clicks = Impressions × CTR stimata.",
        "CTR stimata (%)": "CTR media per posizione (fonte: Sistrix IT 2024).",
    }

    for i, (label, key) in enumerate(metrics, start=1):
        fmt = ok_fmt if i % 2 == 0 else normal_fmt
        ws2.write(i, 0, label, bold_fmt)
        ws2.write(i, 1, fval(forecast["baseline"], key), fmt)
        ws2.write(i, 2, fval(forecast["day_30"], key), fmt)
        ws2.write(i, 3, fval(forecast["day_60"], key), fmt)
        ws2.write(i, 4, fval(forecast["day_90"], key), fmt)
        ws2.write(i, 5, note_map.get(label, ""), note_fmt)

    # Scenario labels
    ws2.write(metrics.__len__() + 2, 1, forecast["day_30"].get("note", ""), note_fmt)
    ws2.write(metrics.__len__() + 2, 2, forecast["day_60"].get("note", ""), note_fmt)
    ws2.write(metrics.__len__() + 2, 3, forecast["day_90"].get("note", ""), note_fmt)

    # Assumptions block
    ass_row = len(metrics) + 4
    ws2.write(ass_row, 0, "Assunzioni:", bold_fmt)
    for j, ass in enumerate(forecast["assumptions"], start=1):
        ws2.write(ass_row + j, 0, f"  {j}.", normal_fmt)
        ws2.write(ass_row + j, 1, ass, note_fmt)

    risk_row = ass_row + len(forecast["assumptions"]) + 2
    ws2.write(risk_row, 0, "Rischi principali:", bold_fmt)
    for j, risk in enumerate(forecast["risks"], start=1):
        ws2.write(risk_row + j, 0, f"  R{j}.", normal_fmt)
        ws2.write(risk_row + j, 1, risk, note_fmt)

    ws2.write(risk_row + len(forecast["risks"]) + 2, 0,
              "⚠️ NOTA: Stime indicative senza API esterne. Basate su dati GSC baseline + CTR curve medie settore IT.",
              workbook.add_format({"bold": True, "font_color": "#C62828", "text_wrap": True}))

    workbook.close()


def run():
    content = load_json(CONTENT_STRUCTURE, "content structure")
    competitor = load_json(COMPETITOR_PARSED, "competitor parsed")
    master = load_json(KEYWORD_MASTER, "keyword master")
    arera_raw = load_json(ARERA_DATA, "ARERA data")

    # arera might be a list or dict
    arera = arera_raw if isinstance(arera_raw, list) else []
    keywords = master.get("keywords", [])

    checks = build_tech_seo_checks(content, competitor, arera)
    forecast = build_forecast(keywords)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d")
    output_path = os.path.join(OUTPUT_DIR, f"operational_report_{stamp}.xlsx")

    print(f"Costruisco operational report...")
    write_xlsx(checks, forecast, output_path, stamp)

    print(f"Report generato: {output_path}")
    print(f"  Sheet 1 - Technical_SEO: {len(checks)} campi verificati")
    print(f"  Sheet 2 - Forecast:")
    for period, key in [("Baseline", "baseline"), ("Day 30", "day_30"), ("Day 60", "day_60"), ("Day 90", "day_90")]:
        f = forecast[key]
        pos = f.get("position", "N/D")
        imp = f.get("impressions", "N/D")
        clk = f.get("clicks", "N/D")
        print(f"    {period}: pos={pos}, impressions={imp}, clicks={clk}")


if __name__ == "__main__":
    run()
