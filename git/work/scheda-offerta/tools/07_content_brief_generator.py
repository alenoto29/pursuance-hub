#!/usr/bin/env python3
"""
Tool 07: Content Brief Generator
Genera due file Markdown:
  1. output/content_brief_YYYYMMDD.md   — brief completo con 11 sezioni (incl. gas + variant selector)
  2. output/copy_suggestions_YYYYMMDD.md — copy drafts (title×3, meta×3, H1 intro, H2 draft, FAQ block)

v1.1 — Aggiunta sezione gas (Fixa Time Gas 0,54 €/Smc) e documentazione variant selector UI.

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/07_content_brief_generator.py
"""

import json
import os
import sys
from datetime import datetime

CONTENT_STRUCTURE = ".tmp/content_structure.json"
KEYWORD_MASTER = ".tmp/keyword_master.json"
ARERA_DATA = ".tmp/arera_fixa_time.json"
COMPETITOR_PARSED = ".tmp/competitor_parsed.json"
OUTPUT_DIR = "output"

# Gas prices (non ancora in ARERA XML — forniti da papernest)
GAS_PRICE_SMC = 0.54    # €/Smc
GAS_FIXED_COST = 144.0  # €/anno (stesso CVV della luce)


def load_json(path, label):
    if not os.path.exists(path):
        print(f"ERRORE: File mancante: {path} ({label})")
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_primary_kw(keywords):
    primary_kws = [k for k in keywords if k.get("cluster") == "primary"]
    return primary_kws[0] if primary_kws else {
        "keyword": "plenitude fixa time luce",
        "volume": 0, "kd": 0, "intent": "transactional",
    }


def get_top_secondary(keywords, n=5):
    secondary = [k for k in keywords if k.get("cluster") in ("tariff_type", "comparison", "brand")]
    return secondary[:n]


def fmt_kw_table_row(kw):
    vol = kw.get("volume") or kw.get("impressions") or 0
    kd = kw.get("kd") or "N/D"
    intent = kw.get("intent", "")
    section = {
        "primary": "H1 / Intro",
        "tariff_type": "H2 Prezzi",
        "comparison": "H2 Confronto",
        "brand": "H2/H3",
        "enti_regolatori": "Body/FAQ",
        "long_tail": "FAQ",
    }.get(kw.get("cluster", ""), "Body")
    return f"| `{kw['keyword']}` | {vol:,} | {kd} | {intent} | {section} |"


def build_content_brief(content, keywords, arera, competitor):
    primary_kw = get_primary_kw(keywords)
    secondary_kws = get_top_secondary(keywords, 5)
    biorario = next((r for r in arera if r.get("biorario")), arera[0] if arera else {})
    monorario = next((r for r in arera if not r.get("biorario") and r.get("variante") == "base"), None)
    entity_coverage = content.get("entity_coverage", {})
    sections = content.get("sections", [])
    faq_block = content.get("faq_block", [])
    stamp = datetime.now().strftime("%Y-%m-%d")

    f1_bio = biorario.get("F1")
    f91_bio = biorario.get("F91")
    f1_mono = monorario.get("F1") if monorario else None
    pf = biorario.get("prezzo_fisso_annuo")
    data_in = biorario.get("data_inizio", "2026")
    data_fine = biorario.get("data_fine", "")

    lines = []
    lines.append("# Content Brief: Scheda Offerta Plenitude Fixa Time Luce + Gas")
    lines.append(f"**Generato:** {stamp} | **Target delivery:** martedì mattina")
    lines.append(f"**Destinatario:** CMO Papernest | **Versione:** 1.1")
    lines.append("")

    # ---- Section 1: Page Goal ----
    lines.append("---")
    lines.append("## 1. Page Goal & Target Audience")
    lines.append("")
    lines.append("**Obiettivo pagina:** Posizionarsi organicamente per le query relative a Plenitude Fixa Time")
    lines.append("(luce e gas) e convertire gli utenti in attivazioni di offerta via papernest.")
    lines.append("")
    lines.append("**Copertura:** Luce (variante bioraria e monoraria) + Gas (prezzo unico fisso)")
    lines.append("")
    lines.append("**Target:** Consumatori domestici italiani (18-65) che stanno valutando un cambio fornitore")
    lines.append("luce e/o gas nel mercato libero, con intent transazionale o comparativo.")
    lines.append("")
    lines.append("**Obiettivo SEO primario:** Crescita impressions + clicks in ~60 giorni.")
    lines.append("**Template:** Questa pagina è il pilota — se performa, si scala su tutte le schede offerta.")
    lines.append("")

    # ---- Section 2: Primary KW ----
    lines.append("---")
    lines.append("## 2. Primary Keyword")
    lines.append("")
    lines.append("| Campo | Valore |")
    lines.append("|-------|--------|")
    lines.append(f"| Keyword | `{primary_kw['keyword']}` |")
    lines.append(f"| Volume mensile | {primary_kw.get('volume') or primary_kw.get('impressions') or 'N/D'} |")
    lines.append(f"| Keyword Difficulty | {primary_kw.get('kd') or 'N/D'} |")
    lines.append(f"| Intent | {primary_kw.get('intent', 'transactional')} |")
    lines.append(f"| Posizione attuale (GSC) | {primary_kw.get('position_gsc') or 'non in top 100'} |")
    lines.append(f"| Priority Score | {primary_kw.get('priority_score', 0)} / 100 |")
    lines.append("")

    # ---- Section 3: Secondary KWs ----
    lines.append("---")
    lines.append("## 3. Keyword Secondarie (Top 5)")
    lines.append("")
    lines.append("| Keyword | Volume | KD | Intent | Placement |")
    lines.append("|---------|--------|-----|--------|-----------|")
    for kw in secondary_kws:
        lines.append(fmt_kw_table_row(kw))
    lines.append("")
    lines.append("> Vedi `output/keyword_research_YYYYMMDD.xlsx` per la lista completa con clustering e priority score.")
    lines.append("")

    # ---- Section 4: H-Tag Architecture ----
    lines.append("---")
    lines.append("## 4. Architettura H-Tag Consigliata")
    lines.append("")
    lines.append("```")
    lines.append(f"H1: {content.get('h1', 'Plenitude Fixa Time: offerta luce e gas a prezzo fisso di ENI')}")
    for s in sections:
        h2 = s.get("h2", "")
        lines.append(f"  H2: {h2}")
        for h3 in s.get("h3_suggestions", []):
            lines.append(f"    H3: {h3}")
    # Gas section
    lines.append("  H2: Fixa Time Gas: prezzo fisso per il gas naturale")
    lines.append("    H3: Quanto costa il gas con Plenitude Fixa Time?")
    lines.append("    H3: Caratteristiche dell'offerta gas")
    lines.append("    H3: Come attivare il gas con papernest")
    if faq_block:
        lines.append("  H2: Domande frequenti su Plenitude Fixa Time")
        for faq in faq_block[:4]:
            lines.append(f"    H3: {faq.get('question', '')}")
    lines.append("```")
    lines.append("")
    lines.append(f"**Nota H1:** {content.get('h1_note', 'Massimo 1 H1 per pagina.')}")
    lines.append("")

    # ---- Section 4b: Variant Selector UI ----
    lines.append("---")
    lines.append("## 4b. Variant Selector UI — Luce (Bioraria / Monoraria)")
    lines.append("")
    lines.append("La pagina DEVE offrire un selettore visivo per le due varianti luce. Posizionare **above fold**,")
    lines.append("immediatamente dopo l'intro H1 e prima della tabella prezzi.")
    lines.append("")
    lines.append("**Comportamento atteso:**")
    lines.append("- Default: variante **Bioraria** selezionata (conveniente per consumi notturni/weekend)")
    lines.append("- Cambio selezione: aggiorna i prezzi nella tabella sottostante senza reload pagina")
    lines.append("- Le due varianti mostrano prezzi distinti (vedi sezione 6 ARERA)")
    lines.append("")
    lines.append("**Implementazione consigliata:**")
    lines.append("```html")
    lines.append('<div class="tariffa-selector" role="radiogroup" aria-label="Scegli la struttura tariffaria">')
    lines.append('  <label class="selector-option selected">')
    lines.append('    <input type="radio" name="variante" value="bioraria" checked>')
    lines.append('    <span class="option-label">⚡ Bioraria (F1/F91)</span>')
    if f1_bio and f91_bio:
        lines.append(f'    <span class="option-price">F1 {f1_bio:.4f} €/kWh · F91 {f91_bio:.4f} €/kWh</span>')
    lines.append('    <span class="option-note">Ideale se consumi di notte o nel weekend</span>')
    lines.append('  </label>')
    lines.append('  <label class="selector-option">')
    lines.append('    <input type="radio" name="variante" value="monoraria">')
    lines.append('    <span class="option-label">⚡ Monoraria</span>')
    if f1_mono:
        lines.append(f'    <span class="option-price">F1 unico {f1_mono:.4f} €/kWh</span>')
    lines.append('    <span class="option-note">Unico prezzo tutto il giorno, più semplice</span>')
    lines.append('  </label>')
    lines.append('</div>')
    lines.append("```")
    lines.append("")
    lines.append("**Nota CMS:** Se il CMS non supporta JS interattivo, implementare come due tab statiche")
    lines.append("con due tabelle prezzi separate, ognuna visibile al clic sul tab corrispondente.")
    lines.append("")

    # ---- Section 5: Section-by-Section Brief ----
    lines.append("---")
    lines.append("## 5. Brief Sezione per Sezione")
    lines.append("")
    for i, s in enumerate(sections, 1):
        lines.append(f"### 5.{i} {s.get('h2', '')}")
        lines.append("")
        lines.append(f"**Word count target:** {s.get('word_count_target', 150)} parole")
        if s.get("keywords_to_place"):
            lines.append(f"**Keyword da includere:** {', '.join(f'`{k}`' for k in s['keywords_to_place'])}")
        if s.get("entities"):
            lines.append(f"**Entità da menzionare:** {', '.join(s['entities'])}")
        if s.get("eeat_signals"):
            lines.append("**Segnali E-E-A-T:**")
            for signal in s["eeat_signals"]:
                lines.append(f"  - {signal}")
        lines.append(f"**Angolo editoriale unico:** {s.get('unique_content_angle', '')}")
        if s.get("arera_data_to_include"):
            d = s["arera_data_to_include"]
            lines.append("**Dati ARERA da includere:**")
            if d.get("F1"):
                lines.append(f"  - F1 (fascia picco): `{d['F1']:.4f} €/kWh`")
            if d.get("F91"):
                lines.append(f"  - F91 (fuori picco): `{d['F91']:.4f} €/kWh`")
            if d.get("prezzo_fisso_annuo"):
                lines.append(f"  - Quota fissa: `{d['prezzo_fisso_annuo']:.0f} €/anno`")
            if d.get("data_validita"):
                lines.append(f"  - Validità: `{d['data_validita']}`")
            lines.append(f"  - Fonte: `{d.get('fonte', 'ARERA Portale Offerte')}`")
        lines.append("")

    # ---- Section 5.N+1: Gas section brief ----
    n_sections = len(sections) + 1
    lines.append(f"### 5.{n_sections} Fixa Time Gas: prezzo fisso per il gas naturale (NUOVA SEZIONE)")
    lines.append("")
    lines.append("**Word count target:** 200 parole")
    lines.append("**Keyword da includere:** `plenitude fixa time gas`, `offerta gas prezzo fisso`, `gas mercato libero`")
    lines.append("**Entità da menzionare:** Plenitude, ENI, ARERA, mercato libero, Smc")
    lines.append("**Segnali E-E-A-T:**")
    lines.append("  - Prezzo ufficiale con fonte (da verificare su ARERA portale offerte gas)")
    lines.append("  - Spiegazione della struttura monoraria (prezzo unico, nessuna distinzione di fascia)")
    lines.append("  - Confronto veloce con il PUN gas (MGP-GAS) per contestualizzare")
    lines.append("**Angolo editoriale unico:** Convenienza della tariffa fissa gas vs variabile in un mercato volatile")
    lines.append("")
    lines.append("**Dati da includere:**")
    lines.append(f"  - Prezzo energia gas: `{GAS_PRICE_SMC:.2f} €/Smc` (prezzo fisso unico, monorario)")
    lines.append(f"  - Quota fissa annua: `{GAS_FIXED_COST:.0f} €/anno` (stesso CVV della luce)")
    lines.append("  - Struttura: nessuna distinzione di fascia oraria")
    lines.append("  - ⚠️ Verificare prezzo su portale ARERA gas prima del deploy")
    lines.append("")

    # ---- Section 6: ARERA Luce Data Points ----
    lines.append("---")
    lines.append("## 6. Dati ARERA Luce da Includere")
    lines.append("")
    lines.append("Dati estratti dal Portale Offerte ARERA (XML marzo 2026). Citare con fonte e data.")
    lines.append("")
    lines.append("### 6a. Variante Bioraria (default)")
    lines.append("")
    lines.append("| Campo | Valore | Note |")
    lines.append("|-------|--------|------|")
    if f1_bio is not None:
        lines.append(f"| Prezzo F1 (fascia picco) | `{f1_bio:.4f} €/kWh` | Lun-Ven 8:00-19:00 |")
    if f91_bio is not None:
        lines.append(f"| Prezzo F91 (fuori picco) | `{f91_bio:.4f} €/kWh` | Notte, weekend, festivi |")
    if pf is not None:
        lines.append(f"| Quota fissa annua | `{pf:.0f} €/anno` | Costi fissi indipendenti da consumi |")
    lines.append(f"| Struttura | `bioraria (F1/F91)` | |")
    lines.append(f"| Data inizio validità | `{data_in}` | |")
    if data_fine:
        lines.append(f"| Data fine validità | `{data_fine}` | ⚠️ Verificare aggiornamento |")
    lines.append(f"| ID offerta ARERA | `{biorario.get('id_offerta', '')}` | |")
    lines.append(f"| Fonte | ARERA Portale Offerte | Aggiornamento: {data_in} |")
    lines.append("")

    lines.append("### 6b. Variante Monoraria")
    lines.append("")
    lines.append("| Campo | Valore | Note |")
    lines.append("|-------|--------|------|")
    if f1_mono is not None:
        lines.append(f"| Prezzo F1 (unico) | `{f1_mono:.4f} €/kWh` | Unico prezzo tutto il giorno |")
    if pf is not None:
        lines.append(f"| Quota fissa annua | `{pf:.0f} €/anno` | Stessa della bioraria |")
    lines.append(f"| Struttura | `monoraria` | Nessuna distinzione di fascia |")
    lines.append(f"| ID offerta ARERA | `{monorario.get('id_offerta', '') if monorario else ''}` | |")
    lines.append(f"| Fonte | ARERA Portale Offerte | Aggiornamento: {data_in} |")
    lines.append("")

    lines.append("### 6c. Gas Fixa Time")
    lines.append("")
    lines.append("| Campo | Valore | Note |")
    lines.append("|-------|--------|------|")
    lines.append(f"| Prezzo gas (unico) | `{GAS_PRICE_SMC:.2f} €/Smc` | Prezzo fisso monorario |")
    lines.append(f"| Quota fissa annua | `{GAS_FIXED_COST:.0f} €/anno` | Stesso CVV della luce |")
    lines.append("| Struttura | `monoraria` | Nessuna distinzione di fascia |")
    lines.append("| Fonte | Fornito da papernest | ⚠️ Non ancora su ARERA XML — da verificare |")
    lines.append("")
    lines.append("> ⚠️ **Nota prezzi:** I prezzi ARERA cambiano periodicamente. Verificare la data di aggiornamento")
    lines.append("> prima di ogni deploy. Per il gas: verificare su [Portale Offerte ARERA](https://www.ilportaleofferte.it/).")
    lines.append("")

    # ---- Section 7: E-E-A-T ----
    lines.append("---")
    lines.append("## 7. Checklist E-E-A-T")
    lines.append("")
    lines.append("Segnali di Experience, Expertise, Authoritativeness, Trustworthiness:")
    lines.append("")
    lines.append("- [ ] **Experience:** Spiegare il processo di attivazione offerta da esperienza diretta papernest")
    lines.append("- [ ] **Expertise:** Citare dati ARERA con numero portale e data aggiornamento")
    lines.append("- [ ] **Expertise:** Spiegare le fasce orarie (F1, F91) in modo tecnico ma accessibile")
    lines.append("- [ ] **Expertise:** Spiegare la differenza pratica bioraria vs monoraria con esempio consumi")
    lines.append("- [ ] **Authoritativeness:** Menzionare ENI come parent company di Plenitude")
    lines.append("- [ ] **Authoritativeness:** Link esterno a portale ARERA ufficiale (ilportaleofferte.it)")
    lines.append("- [ ] **Trustworthiness:** Data di ultimo aggiornamento visibile in pagina")
    lines.append("- [ ] **Trustworthiness:** Disclaimer su variabilità prezzi e offerta soggetta a condizioni")
    lines.append("- [ ] **Trustworthiness:** CTA chiara con link diretto all'offerta ufficiale Plenitude")
    lines.append("- [ ] **Unique data:** Calcolo stima bolletta mensile esempio (luce: ~250 kWh/mese, gas: ~150 Smc/anno)")
    lines.append("- [ ] **Unique data:** Confronto strutturato prezzo fisso vs variabile con dati PUN storici")
    lines.append("")

    # ---- Section 8: CTA Placement ----
    lines.append("---")
    lines.append("## 8. Posizionamento CTA")
    lines.append("")
    lines.append("| Posizione | CTA | Note |")
    lines.append("|-----------|-----|------|")
    lines.append("| Above fold (dopo intro H1 + selector variante) | `Confronta le offerte Plenitude →` | CTA primaria |")
    lines.append("| Dopo tabella prezzi luce | `Calcola il tuo risparmio →` | CTA intermedia luce |")
    lines.append("| Dopo sezione gas | `Attiva anche il gas →` | CTA gas |")
    lines.append("| Fine pagina (prima FAQ) | `Attiva Fixa Time su papernest →` | CTA finale |")
    lines.append("")
    lines.append("**Copy CTA:** Evitare CTA generiche ('Clicca qui'). Usare copy orientato al beneficio.")
    lines.append("**Nota:** Se l'utente ha già selezionato una variante nel selector, la CTA should pre-selezionare")
    lines.append("quella stessa variante nel funnel di attivazione.")
    lines.append("")

    # ---- Section 9: AI Visibility / SGE ----
    lines.append("---")
    lines.append("## 9. AI Visibility / SGE Optimization")
    lines.append("")
    lines.append("Per massimizzare la probabilità di comparire nelle AI Overviews di Google:")
    lines.append("")
    lines.append("**Struttura content:**")
    lines.append("- [ ] Il primo paragrafo risponde direttamente a *\"Cos'è la tariffa Plenitude Fixa Time?\"* in max 2 frasi")
    lines.append("- [ ] Almeno 2 sezioni H2 in formato question-answer (domanda nel heading, risposta immediata)")
    lines.append("- [ ] Includere dati numerici fattuali verificabili (prezzi ARERA, date, codici)")
    lines.append("- [ ] Citare fonti autorevoli esplicitamente: ARERA, GSE, ENI Group")
    lines.append("")
    lines.append("**Query che attivano AI Overviews nel settore energia (da monitorare):**")
    lines.append("- *\"cos'è il mercato libero energia\"*")
    lines.append("- *\"differenza prezzo fisso variabile luce\"*")
    lines.append("- *\"come funzionano le fasce orarie luce\"*")
    lines.append("- *\"differenza bioraria monoraria luce\"*")
    lines.append("")
    lines.append("**Formato ottimale per citazione in LLM:**")
    lines.append("```")
    lines.append("La tariffa Plenitude Fixa Time è un'offerta a prezzo fisso di Plenitude S.p.A.")
    lines.append("(gruppo ENI) per il mercato libero italiano.")
    lines.append("Disponibile per luce e gas.")
    # Dynamic prices
    if f1_bio and f91_bio and pf:
        lines.append(f"Luce bioraria — Portale Offerte ARERA ({data_in}):")
        lines.append(f"F1 = {f1_bio:.4f} €/kWh | F91 = {f91_bio:.4f} €/kWh | costi fissi = {pf:.0f} €/anno.")
    if f1_mono:
        lines.append(f"Luce monoraria: F1 = {f1_mono:.4f} €/kWh | costi fissi = {pf:.0f} €/anno.")
    lines.append(f"Gas: {GAS_PRICE_SMC:.2f} €/Smc (prezzo unico) | costi fissi = {GAS_FIXED_COST:.0f} €/anno.")
    lines.append("```")
    lines.append("")

    # ---- Section 10: Google Update Alignment ----
    lines.append("---")
    lines.append("## 10. Allineamento Google Updates")
    lines.append("")
    lines.append("**Helpful Content Update:**")
    lines.append("- [ ] Ogni sezione risponde a una domanda specifica dell'utente (non contenuto generico)")
    lines.append("- [ ] Nessun contenuto thin (< 100 parole per sezione)")
    lines.append("- [ ] Dati ARERA aggiornati — NON prezzi inventati o di fonti non verificate")
    lines.append("")
    lines.append("**Thin Content / Duplicate Content Risk:**")
    lines.append(f"- Word count minimo raccomandato: {content.get('recommended_total_words', 1500):,} parole")
    lines.append("- [ ] Contenuto substantivo differenziato da altre schede offerta del sito")
    lines.append("- [ ] Canonical tag `https://www.papernest.it/offerte/luce/plenitude-fixa-time/`")
    lines.append("- [ ] hreflang `it-IT` per mercato italiano")
    lines.append("")
    lines.append("**Site Reputation Abuse:** Verificare che la pagina non sia classificabile come 'parasite SEO'.")
    lines.append("La pagina deve avere valore informativo autonomo e non essere solo un redirect a Plenitude.")
    lines.append("")
    lines.append("**Entity Clarity (per Knowledge Graph):**")
    lines.append(f"- Entity coverage: {entity_coverage.get('coverage_pct', 0)}%")
    lines.append(f"- Entità coperte: {', '.join(entity_coverage.get('covered', []))}")
    if entity_coverage.get("missing"):
        lines.append(f"- ⚠️ Entità mancanti: {', '.join(entity_coverage['missing'])}")
    lines.append("")

    # ---- Section 11: JSON-LD Status ----
    lines.append("---")
    lines.append("## 11. JSON-LD Schema.org (Implementazione)")
    lines.append("")
    lines.append("Il file `output/jsonld_schema_YYYYMMDD.json` contiene il markup completo.")
    lines.append("Vedere `output/JSONLD_IMPLEMENTATION_GUIDE.md` per le istruzioni di deploy.")
    lines.append("")
    lines.append("**@graph nodes generati:**")
    lines.append("| @type | Contenuto |")
    lines.append("|-------|-----------|")
    lines.append("| `WebPage` | Pagina combinata luce + gas |")
    lines.append("| `Product` (Luce) | 2 Offer: bioraria + monoraria |")
    lines.append("| `Product` (Gas) | 1 Offer: prezzo unico 0,54 €/Smc |")
    lines.append("| `FAQPage` | 6 Q&A (incl. FAQ gas e FAQ bioraria vs monoraria) |")
    lines.append("| `BreadcrumbList` | Home > Offerte Luce > Plenitude > Fixa Time |")
    lines.append("| `Organization` (Plenitude) | Con parentOrganization ENI |")
    lines.append("| `Organization` (papernest) | Publisher della pagina |")
    lines.append("")
    lines.append("> ⚠️ **Pre-deploy:** Validare su https://validator.schema.org prima di pubblicare.")
    lines.append("> ⚠️ **Gas:** Prezzo 0,54 €/Smc non ancora su ARERA XML. Verificare su portale ARERA.")
    lines.append("")

    return "\n".join(lines)


def build_copy_suggestions(content, keywords, arera, competitor):
    primary_kw = get_primary_kw(keywords)
    biorario = next((r for r in arera if r.get("biorario")), arera[0] if arera else {})
    monorario = next((r for r in arera if not r.get("biorario") and r.get("variante") == "base"), None)
    faq_block = content.get("faq_block", [])
    stamp = datetime.now().strftime("%Y-%m-%d")

    f1 = biorario.get("F1")
    f91 = biorario.get("F91")
    pf = biorario.get("prezzo_fisso_annuo")
    f1_mono = monorario.get("F1") if monorario else None
    data_in = biorario.get("data_inizio", "2026")

    lines = []
    lines.append("# Copy Suggestions: Plenitude Fixa Time Luce + Gas")
    lines.append(f"**Generato:** {stamp} | Tono: informativo, chiaro, orientato all'utente (Papernest style)")
    lines.append("")

    # --- Title Tags ---
    lines.append("---")
    lines.append("## 1. Varianti Title Tag (max 60 caratteri)")
    lines.append("")
    lines.append("```")
    lines.append("Variante A (keyword-first, raccomandato):")
    lines.append("Plenitude Fixa Time: offerta luce e gas prezzo fisso | papernest")
    lines.append("")
    lines.append("Variante B (beneficio-first, luce focused):")
    lines.append("Fixa Time Plenitude: prezzo fisso bioraria o monoraria | papernest")
    lines.append("")
    lines.append("Variante C (dati ARERA, informazionale):")
    lines.append("Plenitude Fixa Time 2026: prezzi luce e gas, caratteristiche e confronto")
    lines.append("```")
    lines.append("")
    lines.append("> ⚠️ Verificare il conteggio caratteri prima del deploy. Google tronca dopo ~60 caratteri.")
    lines.append("")

    # --- Meta Descriptions ---
    lines.append("---")
    lines.append("## 2. Varianti Meta Description (max 155 caratteri)")
    lines.append("")
    lines.append("```")
    lines.append("Variante A (transazionale, raccomandato):")
    lines.append("Scopri Plenitude Fixa Time su papernest: prezzo fisso per luce (bioraria o monoraria)")
    lines.append("e gas. Dati ARERA aggiornati. Attivazione online in pochi minuti.")
    lines.append("")
    lines.append("Variante B (informazionale con dati — usa prezzi reali ARERA):")
    if f1 and f91 and pf:
        lines.append(f"Plenitude Fixa Time Luce — bioraria: F1={f1:.4f} €/kWh, F91={f91:.4f} €/kWh,")
        lines.append(f"costi fissi {pf:.0f} €/anno. Gas: {GAS_PRICE_SMC:.2f} €/Smc. Fonte ARERA. Attiva su papernest.")
    else:
        lines.append("Plenitude Fixa Time: tariffa a prezzo fisso per luce e gas nel mercato libero.")
        lines.append(f"Gas a {GAS_PRICE_SMC:.2f} €/Smc. Fonte ARERA. Attiva su papernest senza costi aggiuntivi.")
    lines.append("")
    lines.append("Variante C (confronto):")
    lines.append("Valuti Plenitude Fixa Time? Prezzi ARERA, confronto bioraria vs monoraria,")
    lines.append("offerta gas e guida all'attivazione. Tutto su papernest.it.")
    lines.append("```")
    lines.append("")

    # --- H1 Intro ---
    lines.append("---")
    lines.append("## 3. H1 + Paragrafo Introduttivo (draft)")
    lines.append("")
    lines.append("```html")
    lines.append('<h1>Plenitude Fixa Time: offerta luce e gas a prezzo fisso di ENI</h1>')
    lines.append("")
    lines.append("<p>")
    lines.append("La tariffa <strong>Plenitude Fixa Time</strong> è un'offerta a prezzo fisso")
    lines.append("per il mercato libero dell'energia, offerta da Plenitude S.p.A. (gruppo ENI).")
    lines.append("Copre sia la <strong>luce</strong> — nelle varianti bioraria (F1/F91) e monoraria —")
    lines.append("sia il <strong>gas naturale</strong> a prezzo unico.")
    lines.append("Il prezzo è bloccato per tutta la durata contrattuale, proteggendo dai picchi di mercato.")
    lines.append("</p>")
    lines.append("")
    if f1 and f91 and pf:
        lines.append("<p>")
        lines.append(f"Secondo il <strong>Portale Offerte ARERA</strong> (aggiornamento {data_in}),")
        lines.append(f"la luce bioraria prevede: F1 <strong>{f1:.4f} €/kWh</strong>,")
        lines.append(f"F91 <strong>{f91:.4f} €/kWh</strong>,")
        lines.append(f"quota fissa <strong>{pf:.0f} €/anno</strong>.")
    if f1_mono:
        lines.append(f"La variante monoraria ha un unico prezzo di <strong>{f1_mono:.4f} €/kWh</strong>.")
    lines.append(f"Il gas è disponibile a <strong>{GAS_PRICE_SMC:.2f} €/Smc</strong> (prezzo fisso unico).")
    lines.append("</p>")
    lines.append("```")
    lines.append("")

    # --- First H2 section (prices with variant selector context) ---
    lines.append("---")
    lines.append("## 4. Draft Primo H2 (Prezzi Luce — con Selector)")
    lines.append("")
    lines.append("```html")
    lines.append('<h2>Prezzi Fixa Time: scegli tra bioraria e monoraria</h2>')
    lines.append("")
    lines.append("<p>")
    lines.append("La struttura <strong>bioraria</strong> prevede due prezzi energia a seconda della fascia oraria.")
    lines.append("La struttura <strong>monoraria</strong> ha un unico prezzo tutto il giorno: più semplice,")
    lines.append("ma meno conveniente per chi consuma la sera o nel weekend.")
    lines.append("</p>")
    lines.append("")
    lines.append("<!-- VARIANT SELECTOR COMPONENT qui -->")
    lines.append("")
    lines.append("<!-- Tabella bioraria (mostrata di default) -->")
    lines.append('<table class="prezzi-bioraria">')
    lines.append('  <thead><tr><th>Fascia</th><th>Orario</th><th>Prezzo (€/kWh)</th></tr></thead>')
    lines.append('  <tbody>')
    if f1:
        lines.append(f'    <tr><td>F1 (picco)</td><td>Lun–Ven, 8:00–19:00</td><td><strong>{f1:.4f}</strong></td></tr>')
    if f91:
        lines.append(f'    <tr><td>F91 (fuori picco)</td><td>Notte, weekend, festivi</td><td><strong>{f91:.4f}</strong></td></tr>')
    lines.append('  </tbody>')
    lines.append('</table>')
    lines.append("")
    lines.append("<!-- Tabella monoraria (nascosta di default, mostrata se selector = monoraria) -->")
    lines.append('<table class="prezzi-monoraria" hidden>')
    lines.append('  <thead><tr><th>Fascia</th><th>Orario</th><th>Prezzo (€/kWh)</th></tr></thead>')
    lines.append('  <tbody>')
    if f1_mono:
        lines.append(f'    <tr><td>F1 (unico)</td><td>Tutto il giorno</td><td><strong>{f1_mono:.4f}</strong></td></tr>')
    lines.append('  </tbody>')
    lines.append('</table>')
    lines.append("")
    if pf:
        lines.append(f'<p>A entrambe le varianti si aggiunge una <strong>quota fissa annua di {pf:.0f} €</strong>,')
        lines.append('indipendente dai consumi effettivi.</p>')
    lines.append("")
    lines.append('<p><small>Fonte: ARERA Portale Offerte — aggiornamento ')
    lines.append(f'{data_in}. I prezzi sono soggetti a variazione. Verificare sempre le condizioni aggiornate.</small></p>')
    lines.append("```")
    lines.append("")

    # --- Gas section H2 ---
    lines.append("---")
    lines.append("## 5. Draft H2 Sezione Gas")
    lines.append("")
    lines.append("```html")
    lines.append('<h2>Fixa Time Gas: prezzo fisso per il gas naturale</h2>')
    lines.append("")
    lines.append("<p>")
    lines.append("Oltre alla luce, <strong>Plenitude Fixa Time</strong> è disponibile anche per il")
    lines.append("<strong>gas naturale</strong>. La tariffa gas ha una struttura <strong>monoraria</strong>")
    lines.append("(unico prezzo tutto l'anno, senza distinzioni di fascia oraria),")
    lines.append("il che la rende semplice e prevedibile.")
    lines.append("</p>")
    lines.append("")
    lines.append('<table class="prezzi-gas">')
    lines.append('  <thead><tr><th>Voce</th><th>Valore</th><th>Note</th></tr></thead>')
    lines.append('  <tbody>')
    lines.append(f'    <tr><td>Prezzo gas (fisso)</td><td><strong>{GAS_PRICE_SMC:.2f} €/Smc</strong></td><td>Prezzo unico monorario</td></tr>')
    lines.append(f'    <tr><td>Quota fissa annua</td><td><strong>{GAS_FIXED_COST:.0f} €/anno</strong></td><td>Stesso CVV dell\'offerta luce</td></tr>')
    lines.append('  </tbody>')
    lines.append('</table>')
    lines.append("")
    lines.append('<p><small>⚠️ Verificare il prezzo gas su ARERA Portale Offerte prima del deploy.</small></p>')
    lines.append("```")
    lines.append("")

    # --- FAQ Block ---
    lines.append("---")
    lines.append("## 6. FAQ Block (draft Q&A)")
    lines.append("")
    if faq_block:
        for faq in faq_block[:6]:
            q = faq.get("question", "")
            a = faq.get("answer_hint", "")
            lines.append(f"**Q: {q}**")
            lines.append(f"A: {a}")
            lines.append("")
    else:
        lines.append("**Q: Cos'è la tariffa Plenitude Fixa Time?**")
        lines.append("A: È un'offerta a prezzo fisso di Plenitude (ENI) per luce e gas nel mercato libero. Prezzo bloccato per tutta la durata contrattuale.")
        lines.append("")
        if f1 and f91:
            lines.append("**Q: Quanto costa la luce con Plenitude Fixa Time Bioraria?**")
            lines.append(f"A: Secondo ARERA ({data_in}): F1={f1:.4f} €/kWh (picco), F91={f91:.4f} €/kWh (fuori picco), quota fissa={pf:.0f} €/anno.")
            lines.append("")
        if f1_mono:
            lines.append("**Q: Qual è il prezzo della variante monoraria?**")
            lines.append(f"A: La variante monoraria ha un unico prezzo di {f1_mono:.4f} €/kWh, più semplice ma senza sconti nelle ore fuori picco.")
            lines.append("")
        lines.append("**Q: Qual è la differenza tra bioraria e monoraria?**")
        lines.append("A: La bioraria ha due prezzi (F1 più caro, F91 più economico) e conviene se si consuma la sera e nel weekend. La monoraria ha un prezzo unico, più semplice da gestire.")
        lines.append("")
        lines.append("**Q: Plenitude Fixa Time è disponibile anche per il gas?**")
        lines.append(f"A: Sì. Il gas Fixa Time ha un prezzo fisso unico di {GAS_PRICE_SMC:.2f} €/Smc con quota fissa di {GAS_FIXED_COST:.0f} €/anno.")
        lines.append("")
        lines.append("**Q: Come si attiva la tariffa su papernest?**")
        lines.append("A: Confronta le offerte su papernest.it, seleziona Fixa Time (luce o gas), scegli la variante e completa la richiesta online in pochi minuti.")
        lines.append("")

    lines.append("---")
    lines.append("## 7. Note al Copywriter")
    lines.append("")
    lines.append("- Tono Papernest: informativo, chiaro, mai promozionale aggressivo")
    lines.append("- Non confrontare prezzi specifici di altri fornitori (rischio dati non aggiornati)")
    lines.append("- Citare sempre ARERA come fonte per i prezzi con data di riferimento")
    lines.append("- Includere disclaimer di aggiornamento prezzi in fondo alla sezione tariffe")
    lines.append("- Lunghezza totale pagina: min 1.500 parole (incl. FAQ)")
    lines.append("- Non usare 'il migliore' senza dati comparativi verificabili")
    lines.append("- Per il gas: indicare chiaramente che è un'offerta separata ma dello stesso operatore")
    lines.append("- Per la bioraria: includere sempre un esempio pratico (es: bolletta media IT)")
    lines.append("")

    return "\n".join(lines)


def run():
    content = load_json(CONTENT_STRUCTURE, "content structure")
    master = load_json(KEYWORD_MASTER, "keyword master")
    arera = load_json(ARERA_DATA, "ARERA data")
    competitor = load_json(COMPETITOR_PARSED, "competitor parsed")

    keywords = master.get("keywords", [])
    if not keywords:
        print("ERRORE: keyword_master.json vuoto. Esegui prima Tool 03.")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d")

    brief_path = os.path.join(OUTPUT_DIR, f"content_brief_{stamp}.md")
    copy_path = os.path.join(OUTPUT_DIR, f"copy_suggestions_{stamp}.md")

    print("Generazione content brief (v1.1 con gas + variant selector)...")
    brief = build_content_brief(content, keywords, arera, competitor)
    with open(brief_path, "w", encoding="utf-8") as f:
        f.write(brief)
    print(f"  Output: {brief_path}")

    print("Generazione copy suggestions...")
    copy = build_copy_suggestions(content, keywords, arera, competitor)
    with open(copy_path, "w", encoding="utf-8") as f:
        f.write(copy)
    print(f"  Output: {copy_path}")

    print(f"\nContent brief: 11 sezioni (incl. gas sezione 5.{len(content.get('sections', [])) + 1} e variant selector 4b)")
    print(f"Copy suggestions: 7 sezioni (incl. H2 gas e FAQ bio/mono)")


if __name__ == "__main__":
    run()
