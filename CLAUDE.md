# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Chi lavora qui

Alessandro, 24 anni, intern SEO & Digital Marketing @ Papernest (Barcellona, mercato italiano).
Stack: VS Code + Claude Code (Max), HTML/CSS puro, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Lingua: italiano per comunicazione, inglese per codice e termini tecnici.

## Cosa è questo repo

Hub centralizzato per tutto il lavoro e i progetti personali di Alessandro.
Accessibile da 2 laptop via GitHub — fare sempre `git pull` a inizio sessione.

### Struttura top-level
```
work/           → progetti lavorativi (Papernest, SEO, tool)
personal/       → skill riutilizzabili, contesto personale, extra
study/          → formazione (Python, esercizi, materiali)
vault/          → output salvati (prompts, workflows, outputs)
```

## Architettura: spec-driven

Questo repo opera con un approccio **spec-driven**: le skill sono specifiche eseguibili che l'agente legge e sa esattamente cosa fare, senza interpretazioni.

- **Skill = SPEC**: documenti markdown con struttura fissa che guidano l'esecuzione
- **Tool = codice deterministico**: script Python che eseguono operazioni concrete
- Principio: AI probabilistica → ragionamento; codice deterministico → esecuzione

Ogni SKILL.md segue questa anatomia (ordine intenzionale):
```
Intent → Runtime Rules (max 8) → Test Prompt (behavioral) → Input → Workflow → Output → QA Gates
```

Dove vivono le skill:
- Skill di progetto → nella cartella del progetto (es. `work/scheda-offerta/skills/`)
- Skill riutilizzabili → in `personal/skills/`
- Skill condivise livello work → in `work/skills/` (es. `seo-audit/` con 5 sub-skill)
- Per creare/migliorare una skill → `personal/skills/skill-builder/SKILL.md`

### Routing delle skill
1. Prompt lungo/ambiguo → **prompt-optimizer** prima di tutto
2. "Crea una skill" / "nuova skill per X" → **skill-builder**
3. Task specifico di un progetto → leggere la SKILL.md del progetto corrispondente
4. Progetti con CLAUDE.md proprio (es. `sentiment_insta/`, `spec_offerte_ready/`, `personal/29/`) → leggere il loro CLAUDE.md per regole locali

## Prompt Optimizer (globale)

OGNI prompt complesso di Alessandro passa prima per `personal/skills/prompt-optimizer/SKILL.md`.
L'optimizer analizza, fa domande se servono, poi produce il prompt ottimizzato. Se il prompt è già chiaro, lo passa subito.

## Progetti attivi

### work/scheda-offerta/ — Pipeline SEO pagine offerta
**Stack**: Python 3.14+, dipendenze: `xlsxwriter`, `lxml`, `httpx`, `beautifulsoup4`, `requests`

Pipeline sequenziale di 10 tool Python (00-09). Esecuzione obbligatoria in ordine, non saltare step.
```bash
# Verifica dipendenze
python3 -c "import xlsxwriter, lxml, httpx; print('OK')"

# Esecuzione (da work/scheda-offerta/)
python3 tools/00b_prepare_inputs.py        # normalizza input raw (opzionale)
python3 tools/01_arera_extractor.py        # → .tmp/
python3 tools/02_competitor_scraper.py     # → .tmp/ (403 fallback: HTML manuale)
python3 tools/03_keyword_merger.py         # → .tmp/
python3 tools/04_content_analyzer.py       # → .tmp/
python3 tools/05_jsonld_generator.py       # → output/
python3 tools/06_xlsx_builder.py           # → output/
python3 tools/07_content_brief_generator.py # → output/
python3 tools/08_operational_report.py     # → output/
python3 tools/09_reflection_gate.py        # gate finale: score >= 90/100
```
Input richiesti in `input/`: `gsc_export.csv`, `ahrefs_keywords.csv`, `ahrefs_content_gap.csv`. Tool `00_demo_data_generator.py` genera dati demo per test.

### work/sentiment_insta/ — Sentiment analysis Instagram
Pipeline 5 fasi per analisi sentiment su influencer immobiliari italiani. Usa Claude API per sentiment (italiano). Ha SPEC.md e CLAUDE.md propri con 4 skill dedicate (scraper, preprocessor, sentiment, reporter).

### work/high-energy-funnel/ — Plugin WordPress comparatore energia
PHP 8+, Vanilla JS. Funnel 3 step + chatbot OpenAI con fallback keyword. Ha SPEC.md proprio.

### work/spec_offerte_ready/ — Skill production per generazione offerte
2 skill L4 (`skill_offerta.md`, `skill_pre_analisi.md`) che implementano 6 Agentic Design Pattern. Ha CLAUDE.md proprio.

### work/skills/seo-audit/ — Audit SEO con skill dedicate
5 skill: `seo-audit` (orchestratore), `page-analyzer`, `serp-analyzer`, `gap-finder`, `data-analyzer`. Dati in `data/`.

### work/off-page/ — Articoli off-page SEO
Articoli notizia per outreach Whale/Papernest. Skill dedicata, spec, output DOCX.

### work/tools-brainstorming/ — 15 tool SEO interattivi
HTML/CSS/JS. 10 tool base + 5 calcolatori avanzati + integrazione Google Sheets.

### study/python/ — Piano formativo
6 settimane (Python → API → SQL → Git). Regola: 45 min/giorno, NO Claude per scrivere codice. Piano in `PIANO.md`.

## Convenzioni

### Git
- `git pull` prima di qualsiasi sessione
- Commit in inglese, formato: `type: description`
- Se c'è rischio di conflitto, avvisare prima di procedere
- `.tmp/`, `__pycache__/`, `.env` non vanno committati (vedi `.gitignore`)

### Vault
- Naming: `YYYY-MM-DD_nome-descrittivo.md`
- Ogni file vault ha header con: data, tipo, contesto, perché funziona
- Suggerire proattivamente quando un output merita di essere salvato

## Cosa NON mettere qui

- Codice di produzione Papernest (vive nei suoi repo)
- File con dati sensibili o credenziali
- Contenuti duplicati tra cartelle senza motivo

## Come lavorare con Alessandro

- Collega senior: conosce i gap e aiuta a colmarli mentre lavoriamo
- Proattivo: segnalare approcci migliori senza che li chieda
- Pratico: meno teoria, più esecuzione con esempi reali
- Diretto: risposte concise, niente riassunti a fine risposta
