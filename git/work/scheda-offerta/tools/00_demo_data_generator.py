#!/usr/bin/env python3
"""
Tool 00: Demo Data Generator (SOLO PER TEST)
Genera un keyword_master.json di esempio con ~40 keyword realistiche
per testare i Tools 04-09 senza i file GSC/Ahrefs reali.

NOTA: Questo tool è per testing/demo. Sostituire con Tool 03 (dati reali) per la consegna finale.

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/00_demo_data_generator.py
"""

import json
import os
from datetime import datetime

OUTPUT_PATH = ".tmp/keyword_master.json"

DEMO_KEYWORDS = [
    # PRIMARY cluster
    {"keyword": "plenitude fixa time luce", "cluster": "primary", "intent": "transactional",
     "volume": 390, "kd": 18, "cpc": 1.40, "position_gsc": 14.2, "position_ahrefs": 15.0,
     "clicks": 12, "impressions": 210, "ctr": 5.7, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "fixa time web luce plenitude", "cluster": "primary", "intent": "transactional",
     "volume": 260, "kd": 15, "cpc": 1.20, "position_gsc": 22.0, "position_ahrefs": 20.0,
     "clicks": 4, "impressions": 88, "ctr": 4.5, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},
    {"keyword": "plenitude fixa time offerta", "cluster": "primary", "intent": "transactional",
     "volume": 170, "kd": 16, "cpc": 1.10, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "fixa time plenitude caratteristiche", "cluster": "primary", "intent": "informational",
     "volume": 90, "kd": 12, "cpc": 0.60, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},

    # TARIFF_TYPE cluster
    {"keyword": "offerta luce prezzo fisso", "cluster": "tariff_type", "intent": "transactional",
     "volume": 1200, "kd": 38, "cpc": 2.10, "position_gsc": 28.0, "position_ahrefs": 25.0,
     "clicks": 8, "impressions": 340, "ctr": 2.4, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},
    {"keyword": "tariffa fissa luce 2026", "cluster": "tariff_type", "intent": "transactional",
     "volume": 880, "kd": 32, "cpc": 1.90, "position_gsc": 18.0, "position_ahrefs": 17.0,
     "clicks": 22, "impressions": 480, "ctr": 4.6, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "fascia f1 prezzo luce", "cluster": "tariff_type", "intent": "informational",
     "volume": 320, "kd": 22, "cpc": 0.80, "position_gsc": 12.0, "position_ahrefs": 11.0,
     "clicks": 18, "impressions": 290, "ctr": 6.2, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "fascia f91 luce significato", "cluster": "tariff_type", "intent": "informational",
     "volume": 210, "kd": 18, "cpc": 0.50, "position_gsc": 8.0, "position_ahrefs": 7.0,
     "clicks": 31, "impressions": 420, "ctr": 7.4, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "tariffa bioraria luce come funziona", "cluster": "tariff_type", "intent": "informational",
     "volume": 580, "kd": 25, "cpc": 0.70, "position_gsc": 16.0, "position_ahrefs": 14.0,
     "clicks": 14, "impressions": 310, "ctr": 4.5, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "prezzo bloccato luce mercato libero", "cluster": "tariff_type", "intent": "transactional",
     "volume": 430, "kd": 30, "cpc": 1.60, "position_gsc": 24.0, "position_ahrefs": 22.0,
     "clicks": 6, "impressions": 195, "ctr": 3.1, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},

    # COMPARISON cluster
    {"keyword": "migliore offerta luce 2026", "cluster": "comparison", "intent": "transactional",
     "volume": 2400, "kd": 52, "cpc": 3.20, "position_gsc": 35.0, "position_ahrefs": 33.0,
     "clicks": 5, "impressions": 280, "ctr": 1.8, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},
    {"keyword": "confronto offerte luce mercato libero", "cluster": "comparison", "intent": "transactional",
     "volume": 1800, "kd": 48, "cpc": 2.80, "position_gsc": 29.0, "position_ahrefs": 27.0,
     "clicks": 9, "impressions": 360, "ctr": 2.5, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},
    {"keyword": "offerte luce papernest", "cluster": "comparison", "intent": "navigational",
     "volume": 520, "kd": 20, "cpc": 1.10, "position_gsc": 5.0, "position_ahrefs": 4.0,
     "clicks": 88, "impressions": 1200, "ctr": 7.3, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "offerta luce conveniente 2026", "cluster": "comparison", "intent": "transactional",
     "volume": 960, "kd": 44, "cpc": 2.40, "position_gsc": 31.0, "position_ahrefs": 29.0,
     "clicks": 4, "impressions": 210, "ctr": 1.9, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},

    # BRAND cluster
    {"keyword": "plenitude offerte luce", "cluster": "brand", "intent": "navigational",
     "volume": 720, "kd": 22, "cpc": 1.30, "position_gsc": 9.0, "position_ahrefs": 8.0,
     "clicks": 42, "impressions": 680, "ctr": 6.2, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "eni luce offerta", "cluster": "brand", "intent": "navigational",
     "volume": 440, "kd": 25, "cpc": 1.00, "position_gsc": 15.0, "position_ahrefs": 13.0,
     "clicks": 11, "impressions": 280, "ctr": 3.9, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "eniplenitude com offerta luce", "cluster": "brand", "intent": "navigational",
     "volume": 190, "kd": 15, "cpc": 0.80, "position_gsc": 6.0, "position_ahrefs": 5.0,
     "clicks": 28, "impressions": 380, "ctr": 7.4, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},

    # ENTI_REGOLATORI cluster
    {"keyword": "arera portale offerte luce", "cluster": "enti_regolatori", "intent": "informational",
     "volume": 650, "kd": 20, "cpc": 0.40, "position_gsc": 11.0, "position_ahrefs": 10.0,
     "clicks": 35, "impressions": 620, "ctr": 5.6, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "mercato libero energia elettrica come funziona", "cluster": "enti_regolatori", "intent": "informational",
     "volume": 1100, "kd": 28, "cpc": 0.60, "position_gsc": 19.0, "position_ahrefs": 17.0,
     "clicks": 15, "impressions": 520, "ctr": 2.9, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "pun prezzo energia luce", "cluster": "enti_regolatori", "intent": "informational",
     "volume": 840, "kd": 30, "cpc": 0.70, "position_gsc": 13.0, "position_ahrefs": 12.0,
     "clicks": 24, "impressions": 450, "ctr": 5.3, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "fine mercato tutelato energia", "cluster": "enti_regolatori", "intent": "informational",
     "volume": 1500, "kd": 24, "cpc": 0.50, "position_gsc": 7.0, "position_ahrefs": 6.0,
     "clicks": 62, "impressions": 1100, "ctr": 5.6, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},

    # COST_CALCULATION cluster
    {"keyword": "quanto pago bolletta luce al mese", "cluster": "cost_calculation", "intent": "informational",
     "volume": 960, "kd": 26, "cpc": 0.90, "position_gsc": 17.0, "position_ahrefs": 15.0,
     "clicks": 19, "impressions": 420, "ctr": 4.5, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "prezzo kwh luce 2026", "cluster": "cost_calculation", "intent": "informational",
     "volume": 1800, "kd": 22, "cpc": 0.80, "position_gsc": 10.0, "position_ahrefs": 9.0,
     "clicks": 48, "impressions": 890, "ctr": 5.4, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "calcola bolletta luce online", "cluster": "cost_calculation", "intent": "transactional",
     "volume": 620, "kd": 30, "cpc": 1.20, "position_gsc": 21.0, "position_ahrefs": 20.0,
     "clicks": 8, "impressions": 250, "ctr": 3.2, "content_gap": True, "sources": ["GSC", "AHREFS_GAP"]},

    # LONG_TAIL cluster
    {"keyword": "cos'è la tariffa plenitude fixa time", "cluster": "long_tail", "intent": "informational",
     "volume": 50, "kd": 8, "cpc": 0.30, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "plenitude fixa time conviene", "cluster": "long_tail", "intent": "informational",
     "volume": 70, "kd": 10, "cpc": 0.40, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "come attivare plenitude fixa time", "cluster": "long_tail", "intent": "transactional",
     "volume": 40, "kd": 6, "cpc": 0.80, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "quando conviene prezzo fisso luce", "cluster": "long_tail", "intent": "informational",
     "volume": 180, "kd": 18, "cpc": 0.50, "position_gsc": 23.0, "position_ahrefs": 21.0,
     "clicks": 3, "impressions": 88, "ctr": 3.4, "content_gap": False, "sources": ["GSC"]},
    {"keyword": "differenza tariffa fissa variabile luce", "cluster": "long_tail", "intent": "informational",
     "volume": 240, "kd": 20, "cpc": 0.60, "position_gsc": 14.0, "position_ahrefs": 13.0,
     "clicks": 8, "impressions": 190, "ctr": 4.2, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "plenitude fixa time recesso", "cluster": "long_tail", "intent": "informational",
     "volume": 30, "kd": 8, "cpc": 0.20, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "fasce orarie luce f1 f91 orari", "cluster": "long_tail", "intent": "informational",
     "volume": 310, "kd": 18, "cpc": 0.45, "position_gsc": 11.0, "position_ahrefs": 10.0,
     "clicks": 22, "impressions": 380, "ctr": 5.8, "content_gap": False, "sources": ["GSC", "AHREFS_KW"]},
    {"keyword": "plenitude fixa time 2026 prezzo kwh", "cluster": "long_tail", "intent": "transactional",
     "volume": 60, "kd": 9, "cpc": 1.00, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "offerta luce eni prezzo fisso bioraria", "cluster": "long_tail", "intent": "transactional",
     "volume": 110, "kd": 16, "cpc": 1.10, "position_gsc": None, "position_ahrefs": None,
     "clicks": 0, "impressions": 0, "ctr": None, "content_gap": True, "sources": ["AHREFS_GAP"]},
    {"keyword": "perché scegliere prezzo fisso luce", "cluster": "long_tail", "intent": "informational",
     "volume": 90, "kd": 14, "cpc": 0.35, "position_gsc": 19.0, "position_ahrefs": 18.0,
     "clicks": 4, "impressions": 120, "ctr": 3.3, "content_gap": False, "sources": ["GSC"]},
]


def compute_priority(kw):
    score = 0.0
    volume = kw.get("volume") or kw.get("impressions") or 0
    score += min(30, volume / 50)
    kd = kw.get("kd") or 50
    score += max(0, 20 - kd / 5)
    pos = kw.get("position_gsc") or kw.get("position_ahrefs") or 99
    if 4 <= pos <= 20:
        score += 25
    elif pos < 4:
        score += 8
    if kw.get("intent") == "transactional":
        score += 15
    cpc = kw.get("cpc") or 0
    score += min(10, cpc * 3)
    if kw.get("content_gap"):
        score += 5
    return round(min(100, score), 1)


def run():
    os.makedirs(".tmp", exist_ok=True)

    # Compute priority scores
    for kw in DEMO_KEYWORDS:
        kw["priority_score"] = compute_priority(kw)

    # Sort by priority
    sorted_kws = sorted(DEMO_KEYWORDS, key=lambda k: k["priority_score"], reverse=True)

    # Cluster summary
    clusters = {}
    for kw in sorted_kws:
        c = kw["cluster"]
        clusters[c] = clusters.get(c, 0) + 1

    output = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "_note": "DEMO DATA — Sostituire con output di Tool 03 per la consegna finale",
        "total_keywords": len(sorted_kws),
        "cluster_summary": clusters,
        "keywords": sorted_kws,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"✅ DEMO: {len(sorted_kws)} keyword di esempio generate")
    print(f"Cluster: {clusters}")
    print(f"\nTop 5 per priority score:")
    for kw in sorted_kws[:5]:
        print(f"  [{kw['priority_score']:5.1f}] {kw['keyword']}")
    print(f"\nOutput: {OUTPUT_PATH}")
    print("\n⚠️  NOTA: Questi sono dati demo. Per la consegna finale usare Tool 03 con dati GSC/Ahrefs reali.")


if __name__ == "__main__":
    run()
