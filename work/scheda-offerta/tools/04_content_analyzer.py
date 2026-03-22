#!/usr/bin/env python3
"""
Tool 04: Content Analyzer
Analizza keyword master + competitor + dati ARERA per produrre:
- Architettura H-tag consigliata (H1-H6)
- Sezioni di contenuto con keyword placement
- FAQ block da keyword informational
- Entity coverage map

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/04_content_analyzer.py
"""

import json
import os
import sys

KEYWORD_MASTER = ".tmp/keyword_master.json"
COMPETITOR_PARSED = ".tmp/competitor_parsed.json"
ARERA_DATA = ".tmp/arera_fixa_time.json"
OUTPUT_PATH = ".tmp/content_structure.json"

# Required entities for entity coverage check
REQUIRED_ENTITIES = [
    "Plenitude",
    "ENI",
    "ARERA",
    "mercato libero",
    "fascia F1",
    "fascia F91",
    "PUN",
    "prezzo fisso",
]

# FAQ trigger patterns
FAQ_TRIGGERS = ["cos", "come ", "quando", "perché", "perche", "qual", "quanto", "differenz"]

# Minimum word count targets per section type
WORD_COUNT_TARGETS = {
    "intro": 150,
    "caratteristiche": 200,
    "prezzi": 200,
    "come_attivare": 150,
    "confronto": 200,
    "faq": 100,  # per question/answer pair
}


def load_json(path, label):
    if not os.path.exists(path):
        print(f"ERRORE: File mancante: {path} ({label})")
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def extract_faq_questions(keywords):
    """Extract FAQ questions from informational keywords."""
    faqs = []
    seen = set()
    for kw in keywords:
        if kw.get("intent") != "informational":
            continue
        text = kw["keyword"].strip()
        if any(text.startswith(trigger) for trigger in FAQ_TRIGGERS):
            if text not in seen:
                seen.add(text)
                # Generate question form
                question = text.capitalize()
                if not question.endswith("?"):
                    question += "?"
                faqs.append({
                    "question": question,
                    "keyword_source": text,
                    "volume": kw.get("volume") or kw.get("impressions") or 0,
                    "cluster": kw.get("cluster", "long_tail"),
                    "answer_hint": generate_answer_hint(text),
                })
    # Sort by volume desc
    faqs.sort(key=lambda q: q["volume"], reverse=True)
    return faqs[:12]  # Top 12 FAQ questions


def generate_answer_hint(kw_text):
    """Generate a brief answer hint for the content writer."""
    kw_lower = kw_text.lower()
    if "cos'è" in kw_lower or "cose" in kw_lower or "cosa" in kw_lower:
        return "Definire l'offerta in 2-3 frasi. Menzionare: Plenitude, prezzo fisso, mercato libero."
    elif "come funziona" in kw_lower or "come attiv" in kw_lower:
        return "Spiegare il processo di attivazione step-by-step. Max 4 step."
    elif "quanto costa" in kw_lower or "prezzo" in kw_lower:
        return "Citare i prezzi da ARERA: F1=0.1344 €/kWh, F91=0.1306 €/kWh, costi fissi=144 €/anno."
    elif "differenz" in kw_lower:
        return "Spiegare differenza vs tariffe variabili (PUN). Vantaggio prezzo fisso: certezza."
    elif "biorari" in kw_lower or "fascia" in kw_lower:
        return "Spiegare fasce orarie: F1 (picco 8-19 lun-ven), F91 (fuori picco). Fonte: ARERA."
    elif "conveni" in kw_lower:
        return "Contestualizzare rispetto al mercato. Non comparare prezzi specifici di concorrenti."
    return "Rispondere direttamente alla domanda con dati ARERA o informazioni verificabili."


def get_top_keywords_for_section(keywords, cluster, n=5):
    """Get top-N keywords for a specific cluster."""
    cluster_kws = [kw for kw in keywords if kw.get("cluster") == cluster]
    cluster_kws.sort(key=lambda k: k.get("priority_score", 0), reverse=True)
    return [kw["keyword"] for kw in cluster_kws[:n]]


def build_content_sections(keywords, arera_data):
    """Build recommended content section structure."""
    biorario_row = next((r for r in arera_data if r.get("biorario")), arera_data[0] if arera_data else {})

    sections = [
        {
            "h2": "Cos'è la tariffa Plenitude Fixa Time Luce?",
            "type": "intro",
            "keywords_to_place": get_top_keywords_for_section(keywords, "primary", 3)
                                  + get_top_keywords_for_section(keywords, "tariff_type", 2),
            "entities": ["Plenitude", "ENI", "mercato libero", "prezzo fisso"],
            "eeat_signals": [
                "Brand authority: menzionare Plenitude come brand ENI Group",
                "Dati ARERA ufficiali con data e numero portale",
                "Distinguere tariffa bioraria da monoraria",
            ],
            "word_count_target": WORD_COUNT_TARGETS["intro"],
            "unique_content_angle": (
                "Spiegare il meccanismo del prezzo fisso vs PUN (mercato variabile). "
                "Includere quando conviene il fisso vs variabile."
            ),
            "arera_data_to_include": None,
        },
        {
            "h2": "Prezzi e caratteristiche dell'offerta Fixa Time",
            "type": "prezzi",
            "keywords_to_place": get_top_keywords_for_section(keywords, "tariff_type", 4)
                                  + get_top_keywords_for_section(keywords, "cost_calculation", 2),
            "entities": ["fascia F1", "fascia F91", "ARERA", "prezzo fisso"],
            "eeat_signals": [
                "Prezzi da fonte ARERA (citare data: 19/01/2026)",
                "Spiegare struttura bioraria vs monoraria",
                "Includere costi fissi annui",
            ],
            "word_count_target": WORD_COUNT_TARGETS["prezzi"],
            "unique_content_angle": (
                "Tabella prezzi con fasce orarie. Calcolo esempio bolletta mensile tipo (consumi medi IT: ~250 kWh/mese)."
            ),
            "arera_data_to_include": {
                "F1": biorario_row.get("F1"),
                "F91": biorario_row.get("F91"),
                "prezzo_fisso_annuo": biorario_row.get("prezzo_fisso_annuo"),
                "struttura": biorario_row.get("struttura_fascia"),
                "data_validita": f"{biorario_row.get('data_inizio')} — {biorario_row.get('data_fine')}",
                "fonte": "ARERA Portale Offerte",
            },
        },
        {
            "h2": "Come attivare la tariffa Plenitude Fixa Time su papernest.it",
            "type": "come_attivare",
            "keywords_to_place": ["come attivare plenitude fixa time", "passare a plenitude", "attivare offerta luce"],
            "entities": ["Plenitude", "mercato libero"],
            "eeat_signals": [
                "Experience: processo step-by-step verificato",
                "Trustworthiness: CTA chiara con link diretto",
            ],
            "word_count_target": WORD_COUNT_TARGETS["come_attivare"],
            "unique_content_angle": (
                "Mini-funnel: 1) Inserisci dati bolletta 2) Confronta 3) Attiva online. "
                "Menzionare documenti necessari (codice POD, codice fiscale)."
            ),
            "arera_data_to_include": None,
        },
        {
            "h2": "Plenitude Fixa Time vs altre offerte luce a prezzo fisso",
            "type": "confronto",
            "keywords_to_place": get_top_keywords_for_section(keywords, "comparison", 4),
            "entities": ["ARERA", "mercato libero", "prezzo fisso", "PUN"],
            "eeat_signals": [
                "Comparazione basata su dati ARERA verificabili",
                "Non inventare prezzi competitor — usare solo dati pubblici",
                "Aggiornare regolarmente questa sezione",
            ],
            "word_count_target": WORD_COUNT_TARGETS["confronto"],
            "unique_content_angle": (
                "Confronto strutturato: prezzo fisso vs variabile, periodo di blocco, "
                "penali recesso. Calcolatore risparmio stimato."
            ),
            "arera_data_to_include": None,
        },
        {
            "h2": "Plenitude Fixa Time Luce: domande frequenti",
            "type": "faq",
            "keywords_to_place": get_top_keywords_for_section(keywords, "long_tail", 5),
            "entities": ["Plenitude", "ARERA", "fascia F1", "fascia F91"],
            "eeat_signals": [
                "Rispondere a domande reali degli utenti (PAA + GSC queries informazionali)",
                "Ogni risposta max 100 parole, diretta e verificabile",
                "FAQPage schema per rich snippet",
            ],
            "word_count_target": WORD_COUNT_TARGETS["faq"],
            "unique_content_angle": (
                "Domande da GSC/PAA reali. Non FAQ generiche. "
                "Rispondere con dati ARERA dove applicabile."
            ),
            "arera_data_to_include": None,
        },
    ]
    return sections


def build_htag_architecture(keywords, sections):
    """Build the recommended H-tag hierarchy."""
    # Get primary keyword
    primary_kws = [kw for kw in keywords if kw.get("cluster") == "primary"]
    primary = primary_kws[0]["keyword"] if primary_kws else "plenitude fixa time luce"

    return {
        "h1": f"Plenitude Fixa Time Luce: offerta a prezzo fisso bioraria di ENI",
        "h1_keyword": primary,
        "h1_note": "Massimo 1 H1. Include brand (Plenitude), tipo tariffa (prezzo fisso), struttura (bioraria), parent brand (ENI).",
        "sections": [
            {
                "h2": s["h2"],
                "h3_suggestions": build_h3_suggestions(s),
            }
            for s in sections
        ],
    }


def build_h3_suggestions(section):
    """Generate H3 subsection suggestions for a given H2 section."""
    h3_map = {
        "intro": [
            "Come funziona il prezzo fisso nell'energia elettrica",
            "Plenitude Fixa Time: struttura bioraria e monoraria a confronto",
        ],
        "prezzi": [
            "Prezzi per fascia oraria: F1 (picco) e F91 (fuori picco)",
            "Costi fissi e componenti della bolletta Fixa Time",
            "Esempio calcolo bolletta mensile",
        ],
        "come_attivare": [
            "Documenti necessari per l'attivazione",
            "Tempi di attivazione e diritto di recesso",
        ],
        "confronto": [
            "Prezzo fisso vs tariffa variabile PUN: quando conviene il fisso?",
            "Plenitude Fixa Time vs altre offerte a prezzo fisso 2026",
        ],
        "faq": [],
    }
    return h3_map.get(section.get("type", ""), [])


def check_entity_coverage(keywords, sections):
    """Check which required entities are covered in content plan."""
    covered = set()

    for s in sections:
        for entity in s.get("entities", []):
            covered.add(entity)

    for kw in keywords:
        kw_lower = kw["keyword"].lower()
        for entity in REQUIRED_ENTITIES:
            if entity.lower() in kw_lower:
                covered.add(entity)

    missing = [e for e in REQUIRED_ENTITIES if e not in covered]
    return {
        "required": REQUIRED_ENTITIES,
        "covered": sorted(covered),
        "missing": missing,
        "coverage_pct": round(len([e for e in REQUIRED_ENTITIES if e in covered]) / len(REQUIRED_ENTITIES) * 100, 1),
    }


def build_internal_linking_map(keywords):
    """Suggest internal link opportunities."""
    return {
        "from_this_page": [
            {"anchor": "offerte luce mercato libero", "target": "/offerte/luce/", "reason": "Hub page luce"},
            {"anchor": "Plenitude", "target": "/fornitori/plenitude/", "reason": "Provider page"},
            {"anchor": "tariffe a prezzo fisso", "target": "/guide/tariffa-fissa-vs-variabile/", "reason": "Informational support page"},
            {"anchor": "portale offerte ARERA", "target": "https://www.ilportaleofferte.it/", "reason": "External authority link"},
        ],
        "to_this_page": [
            {"from_page": "/offerte/luce/", "anchor": "Plenitude Fixa Time Luce", "reason": "Hub → spoke linking"},
            {"from_page": "/fornitori/plenitude/", "anchor": "offerta Fixa Time", "reason": "Provider page → offer"},
        ],
        "note": "Implementare le internal link nella fase di sviluppo HTML. Verificare che le pagine target esistano.",
    }


def run():
    master = load_json(KEYWORD_MASTER, "keyword master")
    competitor = load_json(COMPETITOR_PARSED, "competitor parsed")
    arera = load_json(ARERA_DATA, "ARERA data")

    keywords = master.get("keywords", [])
    if not keywords:
        print("ERRORE: keyword_master.json vuoto. Esegui prima Tool 03.")
        sys.exit(1)

    print(f"Analizzo {len(keywords)} keyword + competitor + ARERA data...")

    # Build content sections
    sections = build_content_sections(keywords, arera)

    # Build H-tag architecture
    htag_arch = build_htag_architecture(keywords, sections)

    # Extract FAQ questions from informational keywords
    faqs = extract_faq_questions(keywords)

    # Fallback: if <3 FAQ from keywords, add product-specific hardcoded FAQs
    if len(faqs) < 3:
        biorario_row = next((r for r in arera if r.get("biorario")), arera[0] if arera else {})
        f1_str = f"{biorario_row.get('F1', 0.1667):.4f}" if biorario_row.get("F1") else "N/D"
        f91_str = f"{biorario_row.get('F91', 0.1640):.4f}" if biorario_row.get("F91") else "N/D"
        fissi_str = f"{biorario_row.get('prezzo_fisso_annuo', 144):.0f}" if biorario_row.get("prezzo_fisso_annuo") else "144"
        nome_offerta = biorario_row.get("nome_offerta", "Fixa Time Luce")

        fallback_faqs = [
            {
                "question": f"Cos'è la {nome_offerta} di Plenitude?",
                "keyword_source": "fallback",
                "volume": 0,
                "cluster": "primary",
                "answer_hint": (
                    f"Descrivere l'offerta in 2-3 frasi: prezzo fisso per 12 mesi, "
                    f"struttura bioraria (F1/F91), 100% energia verde certificata. "
                    f"Menzionare ENI Group."
                ),
            },
            {
                "question": f"Quanto costa la {nome_offerta} di Plenitude?",
                "keyword_source": "fallback",
                "volume": 0,
                "cluster": "cost_calculation",
                "answer_hint": (
                    f"Citare prezzi ARERA (fonte: Portale Offerte marzo 2026): "
                    f"F1={f1_str} €/kWh, F91={f91_str} €/kWh. "
                    f"Costi fissi: {fissi_str} €/anno. Validità: offerta soggetta a variazioni."
                ),
            },
            {
                "question": "Come funziona la tariffa bioraria Fixa Time?",
                "keyword_source": "fallback",
                "volume": 0,
                "cluster": "tariff_type",
                "answer_hint": (
                    "Spiegare fasce orarie: F1 = picco (8-19 lun-ven), "
                    "F91 = fuori picco (notte + weekend). Prezzo F91 scontato rispetto a F1. "
                    "Consigliata per chi consuma di sera/weekend."
                ),
            },
            {
                "question": "Come si attiva la Plenitude Fixa Time su papernest?",
                "keyword_source": "fallback",
                "volume": 0,
                "cluster": "primary",
                "answer_hint": (
                    "Step 1: inserisci il codice POD/PDR. "
                    "Step 2: carica bolletta attuale. "
                    "Step 3: scegli piano bioraria o monoraria. "
                    "Step 4: firma digitale. Tempi: 30-60 giorni per attivazione."
                ),
            },
            {
                "question": "Fixa Time Luce conviene rispetto al mercato variabile?",
                "keyword_source": "fallback",
                "volume": 0,
                "cluster": "comparison",
                "answer_hint": (
                    "Confrontare prezzo fisso vs PUN mensile. "
                    "Il fisso conviene se si prevede aumento del PUN. "
                    "Non includere previsioni specifiche — riferirsi a trend ARERA."
                ),
            },
        ]
        # Add only as many fallbacks as needed to reach minimum 5
        needed = max(0, 5 - len(faqs))
        faqs = faqs + fallback_faqs[:needed]

    # Check entity coverage
    entity_coverage = check_entity_coverage(keywords, sections)

    # Build internal linking map
    internal_links = build_internal_linking_map(keywords)

    # Competitor comparison
    competitor_headings = competitor.get("headings", [])
    competitor_h2s = [h["text"] for h in competitor_headings if h["tag"] == "h2"]

    output = {
        "generated": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M"),
        "h1": htag_arch["h1"],
        "h1_keyword": htag_arch["h1_keyword"],
        "h1_note": htag_arch["h1_note"],
        "sections": sections,
        "htag_architecture": htag_arch,
        "faq_block": faqs,
        "entity_coverage": entity_coverage,
        "internal_linking": internal_links,
        "competitor_h2s": competitor_h2s,
        "competitor_word_count": competitor.get("word_count", 0),
        "recommended_total_words": max(1500, (competitor.get("word_count") or 0) + 300),
        "aiera_primary_record": next((r for r in arera if r.get("biorario")), arera[0] if arera else {}),
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nH1: {output['h1']}")
    print(f"Sezioni H2: {len(sections)}")
    print(f"FAQ questions: {len(faqs)}")
    print(f"Entity coverage: {entity_coverage['coverage_pct']}% ({len(entity_coverage['covered'])}/{len(REQUIRED_ENTITIES)})")
    if entity_coverage["missing"]:
        print(f"  ATTENZIONE: entità mancanti: {entity_coverage['missing']}")
    print(f"Word count raccomandato: {output['recommended_total_words']:,} parole")
    print(f"\nOutput: {OUTPUT_PATH}")


if __name__ == "__main__":
    run()
