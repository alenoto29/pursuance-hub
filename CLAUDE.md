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
personal/       → skill riutilizzabili (skills/), contesto, risorse (extra/)
study/          → formazione (Python, esercizi, materiali)
vault/          → output salvati (prompts/, workflows/, outputs/) — scaffolded, popolato on-demand
```

## Architettura: spec-driven

Questo repo opera con un approccio **spec-driven**: le skill sono specifiche eseguibili che l'agente legge e sa esattamente cosa fare, senza interpretazioni.

- **Skill = SPEC**: documenti markdown con struttura fissa che guidano l'esecuzione
- **Tool = codice deterministico**: script Python che eseguono operazioni concrete
- Principio: AI probabilistica → ragionamento; codice deterministico → esecuzione

Ogni SKILL.md segue questa anatomia (ordine intenzionale):
```
Intent → Gotchas → Runtime Rules (max 8) → Test Prompt (behavioral) → Input → Workflow → Output → QA Gates
```

### Skill = cartella, non solo file

Una skill è una **cartella** che può contenere script, asset, dati, riferimenti — non solo un SKILL.md. Usare il file system come progressive disclosure: dire a Claude quali file ci sono nella skill, e li leggerà quando servono.

Pattern consigliati per sotto-file:
- `references/` — doc API, snippet di codice, specifiche tecniche
- `examples/` — output di esempio, template
- `assets/` — file template (DOCX, HTML), immagini
- `data/` — config, log, dati persistenti tra esecuzioni
- `scripts/` — helper Python/Bash riusabili dalla skill

### Sezione Gotchas (obbligatoria)

Ogni skill DEVE avere una sezione `## Gotchas` tra Intent e Runtime Rules. Contiene i fallimenti ricorrenti e i comportamenti inattesi che l'agente deve evitare. Questa è la sezione a più alto segnale di tutta la skill — va costruita e aggiornata con evidenze da usi reali.

### Tassonomia skill

Le skill del repo rientrano in queste categorie:
- **Code Scaffolding**: `skill-builder`, `frontend-scheda-offerta`
- **Data Fetching & Analysis**: `seo-audit` (orchestratore), `data-analyzer`, `scraper`
- **Business Process**: `off-page-skill`, `prompt-optimizer`, `orchestrator`, `input-composer`, `company-sourcer`, `lead-extractor` (lead-gen), `wp-page-builder`, `italian-proofreader` (landing-risparmio)
- **Code Quality & Review**: `seo-scheda-offerta` (con Reflection Gate), `ppn-fe-validator`, `ppn-ux-reviewer`, `wp-page-modifier` (audit)
- **Runbook**: `problem-solver`

Categorie ancora da coprire:
- **Product Verification**: skill che verifica output HTML (validità, componenti WP, SEO on-page)
- **Library & API Reference**: skill per Ahrefs API, GSC API, Apify patterns

Dove vivono le skill:
- Skill di progetto → nella cartella del progetto (es. `work/scheda-offerta/skills/`)
- Skill riutilizzabili → in `personal/skills/`
- Skill condivise livello work → in `work/skills/` (es. `seo-audit/` con 5 sub-skill)
- Per creare/migliorare una skill → `personal/skills/skill-builder/SKILL.md`

### Skill riutilizzabili (`personal/skills/`)
- `prompt-optimizer/` — preprocessa prompt ambigui prima di qualsiasi altra skill
- `skill-builder/` — crea o migliora skill seguendo l'anatomia standard
- `problem-solver/` — runbook per debug e problem solving strutturato

### Routing delle skill
1. Prompt lungo/ambiguo → **prompt-optimizer** prima di tutto
2. "Crea una skill" / "nuova skill per X" → **skill-builder**
3. Task specifico di un progetto → leggere la SKILL.md del progetto corrispondente
4. Progetti con CLAUDE.md proprio → **leggere SEMPRE il loro CLAUDE.md prima di operare**. Le regole locali sovrascrivono questo file root.
   - `work/sentiment_insta/CLAUDE.md`
   - `work/spec_offerte_ready/CLAUDE.md`
   - `work/off-page/CLAUDE.md`
   - `personal/29/CLAUDE.md`
   - `work/lead-gen/CLAUDE.md`
   - `work/landing-risparmio/CLAUDE.md`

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

### work/lead-gen/ — B2B Lead Generation Engine
Sistema automatizzato di lead generation B2B per Papernest. 3 orchestrazioni sequenziali: Input Composer → Company Sourcer → Lead Extractor. 4 skill (orchestrator, input-composer, company-sourcer, lead-extractor) + Apify/Firecrawl MCP. Output Excel CRM-ready per sales team. BANT scoring deterministico (rule-based JSON). GDPR basis documentata. Ha CLAUDE.md, SPEC.md, e `references/gdpr_basis.md` propri. **Dashboard**: `dashboard/` contiene preview HTML (stile Papernest, 3 pagine: welcome + lead attivi + storico) e report architetturale. Stack dashboard: Google Sheets + Apps Script Web App. Stato: pipeline in setup, dashboard in design.

### work/audit/ — Audit SEO pagine Papernest
2 sotto-progetti: `audit podi` e `migliori gas`. Il progetto `migliori gas` ha 3 skill dedicate in `work/audit/migliori gas/skills/` (`wp-page-modifier`, `ppn-ux-reviewer`, `ppn-fe-validator`) e genera output con istruzioni manuali per WP. Contiene anche `offerte-gas-revamp.md` come spec aggiuntiva.

### work/landing-risparmio/ — Landing page verticale ad alta conversione
Landing page che combina 4 tool interattivi (profilo energetico, composizione bolletta, calcolatore risparmio, confronto fornitori) con sezioni editoriali. Obiettivo: portare l'utente da "sto pagando troppo?" a chiamata con team sales. Ha SPEC.md, file HTML (`codice_intro.html`, `codice_testo.html`), e 2 skill dedicate (`wp-page-builder`, `italian-proofreader`). Stato: in sviluppo.

### work/tools-brainstorming/ — 15 tool SEO interattivi
HTML/CSS/JS puro, zero dipendenze esterne. 10 tool CSS-only (`html-css/`) + 5 calcolatori JS (`javascript/`). Integrazione Google Sheets via `google-sheets-setup/` (Apps Script + sheet-loader.js + sistema costanti `$ita_nrj_*$`). Palette condivisa: navy #1f2340, purple #5a51ff, lime #d9f247, teal #00c5af. Ogni tool e un file HTML standalone con meta SEO + JSON-LD.

### personal/29/ — Workspace contenuti SEO papernest.it
HTML/CSS puro per WordPress. Brand colors: Purple `#5A51FF`/`#6C75F4`, Green `#49C5AE`. Ha CLAUDE.md proprio con convenzioni WP specifiche (inline flexbox > grid, output separato intro/testo).

### study/python/ — Piano formativo
6 settimane (Python → API → SQL → Git). Regola: 45 min/giorno, NO Claude per scrivere codice. Piano in `PIANO.md`.

## Comandi rapidi per progetto

### scheda-offerta (da `work/scheda-offerta/`)
```bash
python3 -c "import xlsxwriter, lxml, httpx; print('OK')"   # verifica dipendenze
python3 tools/00_demo_data_generator.py                     # genera dati demo per test
python3 tools/00b_prepare_inputs.py                         # poi 01→09 in ordine
python3 tools/09_reflection_gate.py                         # gate finale: score >= 90
```

### sentiment_insta (da `work/sentiment_insta/`)
```bash
pip install -r requirements.txt                             # apify-client, dotenv, langdetect, pandas
python3 agents/scraper_agent.py                             # scraping commenti Instagram
python3 agents/analyzer_agent.py                            # analisi sentiment
```
Richiede `.env` con `APIFY_TOKEN`.

### tools-brainstorming
Nessun build — ogni tool è un file HTML standalone. Aprire direttamente nel browser.

## Convenzioni

### Git
- `git pull` prima di qualsiasi sessione
- Commit in inglese, formato: `type: description`
- Se c'è rischio di conflitto, avvisare prima di procedere
- `.tmp/`, `__pycache__/`, `.env` non vanno committati (vedi `.gitignore`)

### Vault
- Naming: `YYYY-MM-DD_nome-descrittivo.md`
- Ogni file vault ha header con: data, tipo, contesto, perche funziona
- Suggerire proattivamente quando un output merita di essere salvato
- Attualmente scaffolded (sottocartelle con `.gitkeep`), si popola on-demand

## Dipendenze cross-progetto

- `work/off-page/` usa `work/spec_offerte_ready/references/link_pool.md` per i link interni degli articoli
- `work/spec_offerte_ready/` produce il Differentiation Report che alimenta la generazione HTML delle schede offerta
- `work/landing-risparmio/` riusa tool da `work/tools-brainstorming/` (06, 12, 14, 02) adattati e compattati
- `personal/skills/prompt-optimizer/` va attivato prima di qualsiasi altra skill quando il prompt è ambiguo

## Cosa NON mettere qui

- Codice di produzione Papernest (vive nei suoi repo)
- File con dati sensibili o credenziali
- Contenuti duplicati tra cartelle senza motivo

## Come lavorare con Alessandro

- Collega senior: conosce i gap e aiuta a colmarli mentre lavoriamo
- Proattivo: segnalare approcci migliori senza che li chieda
- Pratico: meno teoria, più esecuzione con esempi reali
- Diretto: risposte concise, niente riassunti a fine risposta
