#!/usr/bin/env python3
"""
Tool 06: XLSX Keyword Research Builder
Costruisce il file XLSX principale con 4 sheet:
  1. Clusters     — keyword raggruppate per cluster
  2. Volumes      — keyword ordinate per impressions/volume desc
  3. Intent       — keyword raggruppate per search intent
  4. Priority     — ranking 1..N con colonna 'action'

Pattern: segue write_excel() da offerte_pipeline.py (xlsxwriter v3.2.9)

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/06_xlsx_builder.py
"""

import json
import os
import sys
from datetime import datetime

import xlsxwriter

KEYWORD_MASTER = ".tmp/keyword_master.json"
OUTPUT_DIR = "output"


def load_json(path, label):
    if not os.path.exists(path):
        print(f"ERRORE: File mancante: {path} ({label})")
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_action(row):
    """Determine recommended action based on priority score and intent."""
    score = row.get("priority_score", 0)
    intent = row.get("intent", "")
    is_gap = row.get("content_gap", False)
    cluster = row.get("cluster", "")

    if score >= 70 and intent == "transactional":
        return "H1/H2 primary — ottimizza subito"
    elif score >= 60 and is_gap:
        return "H2/H3 gap — aggiungi nuova sezione"
    elif score >= 50 and cluster in ("primary", "tariff_type"):
        return "H2/H3 — keyword secondaria importante"
    elif score >= 40:
        return "H3/body copy — keyword di supporto"
    elif intent == "informational":
        return "FAQ / long-tail — considera blocco FAQ"
    else:
        return "Long-tail — monitorare"


def fmt_val(val):
    """Format value for Excel — None becomes empty string."""
    if val is None:
        return ""
    if isinstance(val, float):
        return round(val, 4)
    return val


def write_xlsx(keywords, output_path):
    workbook = xlsxwriter.Workbook(output_path)

    # --- Formats ---
    header_fmt = workbook.add_format({
        "bold": True,
        "bg_color": "#1E4080",
        "font_color": "#FFFFFF",
        "border": 1,
        "align": "center",
        "valign": "vcenter",
    })
    subheader_fmt = workbook.add_format({
        "bold": True,
        "bg_color": "#2E5FA3",
        "font_color": "#FFFFFF",
        "border": 1,
    })
    high_priority_fmt = workbook.add_format({"bg_color": "#E8F5E9"})   # green >= 70
    med_priority_fmt = workbook.add_format({"bg_color": "#FFF9C4"})    # yellow 40-69
    low_priority_fmt = workbook.add_format({"bg_color": "#FFEBEE"})    # light red < 40
    gap_fmt = workbook.add_format({"bg_color": "#E3F2FD", "italic": True})  # blue = content gap
    normal_fmt = workbook.add_format({})
    num_fmt = workbook.add_format({"num_format": "#,##0"})
    float_fmt = workbook.add_format({"num_format": "0.00"})
    pct_fmt = workbook.add_format({"num_format": "0.0%"})

    def row_fmt(row):
        score = row.get("priority_score", 0)
        if row.get("content_gap"):
            return gap_fmt
        if score >= 70:
            return high_priority_fmt
        if score >= 40:
            return med_priority_fmt
        return low_priority_fmt

    def write_header(ws, headers, row=0):
        for col, h in enumerate(headers):
            ws.write(row, col, h, header_fmt)

    # ============================================================
    # SHEET 1: Clusters
    # ============================================================
    ws1 = workbook.add_worksheet("Clusters")
    ws1.set_column(0, 0, 40)  # keyword
    ws1.set_column(1, 1, 18)  # cluster
    ws1.set_column(2, 2, 14)  # intent
    ws1.set_column(3, 3, 10)  # volume
    ws1.set_column(4, 4, 8)   # kd
    ws1.set_column(5, 5, 8)   # cpc
    ws1.set_column(6, 6, 10)  # priority
    ws1.set_column(7, 7, 12)  # sources

    headers1 = ["Keyword", "Cluster", "Intent", "Volume", "KD", "CPC (€)", "Priority Score", "Fonti"]
    write_header(ws1, headers1)

    # Group by cluster
    from collections import defaultdict
    by_cluster = defaultdict(list)
    for kw in keywords:
        by_cluster[kw.get("cluster", "long_tail")].append(kw)

    cluster_order = ["primary", "tariff_type", "comparison", "brand", "enti_regolatori", "cost_calculation", "long_tail"]
    row_idx = 1
    for cluster in cluster_order:
        if cluster not in by_cluster:
            continue
        cluster_kws = sorted(by_cluster[cluster], key=lambda k: k.get("priority_score", 0), reverse=True)
        # Cluster label row
        ws1.write(row_idx, 0, f"▸ {cluster.upper().replace('_', ' ')}", subheader_fmt)
        for col in range(1, 8):
            ws1.write(row_idx, col, "", subheader_fmt)
        row_idx += 1
        for kw in cluster_kws:
            fmt = row_fmt(kw)
            ws1.write(row_idx, 0, kw["keyword"], fmt)
            ws1.write(row_idx, 1, kw.get("cluster", ""), fmt)
            ws1.write(row_idx, 2, kw.get("intent", ""), fmt)
            ws1.write(row_idx, 3, fmt_val(kw.get("volume") or kw.get("impressions")), fmt)
            ws1.write(row_idx, 4, fmt_val(kw.get("kd")), fmt)
            ws1.write(row_idx, 5, fmt_val(kw.get("cpc")), fmt)
            ws1.write(row_idx, 6, fmt_val(kw.get("priority_score")), fmt)
            ws1.write(row_idx, 7, ", ".join(kw.get("sources", [])), fmt)
            row_idx += 1

    # ============================================================
    # SHEET 2: Volumes
    # ============================================================
    ws2 = workbook.add_worksheet("Volumes")
    ws2.set_column(0, 0, 40)
    ws2.set_column(1, 1, 10)
    ws2.set_column(2, 2, 14)
    ws2.set_column(3, 3, 10)
    ws2.set_column(4, 4, 10)
    ws2.set_column(5, 5, 10)

    headers2 = ["Keyword", "Volume", "Impressions GSC", "Clicks GSC", "Posizione GSC", "CTR GSC"]
    write_header(ws2, headers2)

    sorted_vol = sorted(keywords, key=lambda k: (k.get("volume") or k.get("impressions") or 0), reverse=True)
    for i, kw in enumerate(sorted_vol, start=1):
        fmt = row_fmt(kw)
        ws2.write(i, 0, kw["keyword"], fmt)
        ws2.write(i, 1, fmt_val(kw.get("volume")), fmt)
        ws2.write(i, 2, fmt_val(kw.get("impressions")), fmt)
        ws2.write(i, 3, fmt_val(kw.get("clicks")), fmt)
        pos = kw.get("position_gsc")
        ws2.write(i, 4, fmt_val(pos), fmt)
        ws2.write(i, 5, fmt_val(kw.get("ctr")), fmt)

    # ============================================================
    # SHEET 3: Intent
    # ============================================================
    ws3 = workbook.add_worksheet("Intent")
    ws3.set_column(0, 0, 40)
    ws3.set_column(1, 1, 16)
    ws3.set_column(2, 2, 18)
    ws3.set_column(3, 3, 12)
    ws3.set_column(4, 4, 14)
    ws3.set_column(5, 5, 38)

    headers3 = ["Keyword", "Intent", "Cluster", "Priority Score", "Content Gap?", "Azione Consigliata"]
    write_header(ws3, headers3)

    intent_order = ["transactional", "navigational", "informational"]
    by_intent = defaultdict(list)
    for kw in keywords:
        by_intent[kw.get("intent", "informational")].append(kw)

    row_idx = 1
    for intent in intent_order:
        if intent not in by_intent:
            continue
        intent_kws = sorted(by_intent[intent], key=lambda k: k.get("priority_score", 0), reverse=True)
        ws3.write(row_idx, 0, f"▸ {intent.upper()}", subheader_fmt)
        for col in range(1, 6):
            ws3.write(row_idx, col, "", subheader_fmt)
        row_idx += 1
        for kw in intent_kws:
            fmt = row_fmt(kw)
            ws3.write(row_idx, 0, kw["keyword"], fmt)
            ws3.write(row_idx, 1, kw.get("intent", ""), fmt)
            ws3.write(row_idx, 2, kw.get("cluster", ""), fmt)
            ws3.write(row_idx, 3, fmt_val(kw.get("priority_score")), fmt)
            ws3.write(row_idx, 4, "SI" if kw.get("content_gap") else "NO", fmt)
            ws3.write(row_idx, 5, get_action(kw), fmt)
            row_idx += 1

    # ============================================================
    # SHEET 4: Priority
    # ============================================================
    ws4 = workbook.add_worksheet("Priority")
    ws4.set_column(0, 0, 6)   # rank
    ws4.set_column(1, 1, 40)  # keyword
    ws4.set_column(2, 2, 12)  # score
    ws4.set_column(3, 3, 10)  # volume
    ws4.set_column(4, 4, 8)   # kd
    ws4.set_column(5, 5, 10)  # cpc
    ws4.set_column(6, 6, 16)  # intent
    ws4.set_column(7, 7, 18)  # cluster
    ws4.set_column(8, 8, 10)  # gap
    ws4.set_column(9, 9, 38)  # action

    headers4 = ["Rank", "Keyword", "Priority Score", "Volume", "KD", "CPC (€)", "Intent", "Cluster", "Gap?", "Azione"]
    write_header(ws4, headers4)

    sorted_priority = sorted(keywords, key=lambda k: k.get("priority_score", 0), reverse=True)
    for rank, kw in enumerate(sorted_priority, start=1):
        fmt = row_fmt(kw)
        ws4.write(rank, 0, rank, fmt)
        ws4.write(rank, 1, kw["keyword"], fmt)
        ws4.write(rank, 2, fmt_val(kw.get("priority_score")), fmt)
        ws4.write(rank, 3, fmt_val(kw.get("volume") or kw.get("impressions")), fmt)
        ws4.write(rank, 4, fmt_val(kw.get("kd")), fmt)
        ws4.write(rank, 5, fmt_val(kw.get("cpc")), fmt)
        ws4.write(rank, 6, kw.get("intent", ""), fmt)
        ws4.write(rank, 7, kw.get("cluster", ""), fmt)
        ws4.write(rank, 8, "SI" if kw.get("content_gap") else "NO", fmt)
        ws4.write(rank, 9, get_action(kw), fmt)

    # Freeze header rows on all sheets
    for ws in [ws1, ws2, ws3, ws4]:
        ws.freeze_panes(1, 0)

    workbook.close()


def run():
    master = load_json(KEYWORD_MASTER, "keyword master")
    keywords = master.get("keywords", [])

    if not keywords:
        print("ERRORE: keyword_master.json vuoto. Esegui prima Tool 03.")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d")
    output_path = os.path.join(OUTPUT_DIR, f"keyword_research_{stamp}.xlsx")

    print(f"Costruisco XLSX con {len(keywords)} keyword...")
    write_xlsx(keywords, output_path)

    print(f"XLSX generato: {output_path}")
    print(f"  Sheet 1: Clusters ({len(set(k.get('cluster') for k in keywords))} cluster)")
    print(f"  Sheet 2: Volumes (ordinato per impressions/volume desc)")
    print(f"  Sheet 3: Intent (transactional / navigational / informational)")
    print(f"  Sheet 4: Priority (rank 1..{len(keywords)} con azione consigliata)")
    print(f"\nFormattazione:")
    print(f"  Verde: priority >= 70 | Giallo: 40-69 | Rosso chiaro: < 40 | Azzurro: content gap")


if __name__ == "__main__":
    run()
