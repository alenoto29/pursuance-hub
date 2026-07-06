# SPEC — SEO Scheda Offerta Energia

## Obiettivo
Pipeline di analisi SEO completa per le "schede offerta energia" (luce e gas) su papernest.it. Il progetto automatizza l'intero flusso: dalla raccolta dati ARERA e competitor, passando per keyword research e content analysis, fino alla generazione di deliverable pronti per il deploy (XLSX, JSON-LD, content brief, copy suggestions, report operativo). Il caso d'uso attuale e' la scheda "Plenitude Fixa Time" (luce bioraria/monoraria + gas).

## Status
🟢 — ultimo update: 2026-03-22

## Stack
- **Linguaggio:** Python 3.14.2
- **OS:** macOS Darwin 24.6.0
- **Dipendenze Python:** `xlsxwriter 3.2.9`, `lxml 6.0.2`, `httpx 0.28.1`, `beautifulsoup4`, `requests`
- **Stdlib:** `csv`, `json`, `xml.etree.ElementTree`, `glob`, `os`, `sys`, `datetime`
- **Sorgenti dati:** ARERA Portale Offerte (CSV + XML), Google Search Console, Ahrefs (Keyword Explorer + Content Gap), segugio.it (competitor scraping)
- **Output format:** XLSX (xlsxwriter), JSON (schema.org JSON-LD), Markdown
- **Skills esterne:** `ui-ux-pro-max` (nextlevelbuilder/ui-ux-pro-max-skill via GitHub)
- **Deploy target:** WordPress papernest.it (testo in un blocco, CSS/JS intro in un altro)

## Struttura
```
scheda-offerta/
├── tools/                        # Pipeline scripts (esecuzione sequenziale 00 → 09)
│   ├── 00_demo_data_generator.py   # Genera keyword_master.json demo (~40 kw) per test senza dati reali
│   ├── 00b_prepare_inputs.py       # Normalizza file raw da Downloads/ in input/ (UTF-16→UTF-8, merge, dedup)
│   ├── 01_arera_extractor.py       # Estrae offerte Plenitude Fixa Time da CSV/XML ARERA → .tmp/arera_fixa_time.json
│   ├── 02_competitor_scraper.py    # Scrape segugio.it: title, H-tag, JSON-LD, word count, link → .tmp/competitor_*.json
│   ├── 03_keyword_merger.py        # Unifica GSC + Ahrefs KW + Content Gap + Organic → .tmp/keyword_master.json
│   ├── 04_content_analyzer.py      # Genera architettura H-tag, sezioni, FAQ, entity coverage → .tmp/content_structure.json
│   ├── 05_jsonld_generator.py      # Genera JSON-LD @graph: WebPage, Product×2, FAQPage, BreadcrumbList, Organization×2
│   ├── 06_xlsx_builder.py          # Costruisce XLSX keyword research con 4 sheet (Clusters, Volumes, Intent, Priority)
│   ├── 07_content_brief_generator.py # Genera content brief (10 sezioni) + copy suggestions (title×3, meta×3, FAQ)
│   ├── 08_operational_report.py    # Genera report tecnico XLSX: Technical_SEO + Forecast_30_60_90
│   └── 09_reflection_gate.py       # Self-audit obbligatorio su tutti i deliverable. Soglia: score >= 90/100
│
├── workflows/
│   └── seo-scheda-offerta.md       # Workflow master: fasi 0→6 con comandi, verifiche e checklist consegna
│
├── skills/
│   ├── seo-scheda-offerta/
│   │   └── SKILL.md                # Skill SEO: trigger phrases, runtime rules, input obbligatori, QA gates
│   └── frontend-scheda-offerta/
│       └── SKILL.md                # Skill frontend: genera landing page HTML5 da FRONTEND_DESIGN_HANDOFF.md
│
├── input/                          # CSV normalizzati (generati da Tool 00b o forniti manualmente)
│   ├── gsc_export.csv              # Google Search Console: Query, Clicks, Impressions, CTR, Position
│   ├── ahrefs_keywords.csv         # Ahrefs Keyword Explorer: Keyword, Volume, KD, CPC
│   ├── ahrefs_content_gap.csv      # Ahrefs Content Gap vs competitor: Keyword, Volume, KD, posizioni competitor
│   └── papernest_organic.csv       # Keyword organiche papernest.it filtrate per Fixa Time (opzionale)
│
├── .tmp/                           # File intermedi rigenerabili (non committare in git)
│   ├── arera_fixa_time.json        # Dati prezzi ARERA estratti (F1, F91, costi fissi, validita)
│   ├── competitor_parsed.json      # Analisi on-page competitor (title, meta, headings, word count)
│   ├── competitor_jsonld.json      # JSON-LD estratti dal competitor
│   ├── keyword_master.json         # Keyword unificate con cluster, intent, priority score
│   ├── content_structure.json      # Architettura contenuto: sezioni, H-tag, FAQ, entity coverage
│   └── reflection_scores.json      # Risultati self-audit con score per sezione
│
├── output/                         # Deliverable finali (6 file)
│   ├── keyword_research_YYYYMMDD.xlsx      # 4 sheet: Clusters, Volumes, Intent, Priority
│   ├── content_brief_YYYYMMDD.md           # 10 sezioni con architettura H-tag e keyword placement
│   ├── copy_suggestions_YYYYMMDD.md        # 3 varianti title, 3 meta desc, H1 intro, FAQ draft
│   ├── jsonld_schema_YYYYMMDD.json         # Schema.org @graph completo (7 nodi)
│   ├── operational_report_YYYYMMDD.xlsx    # Technical_SEO + Forecast_30_60_90
│   ├── JSONLD_IMPLEMENTATION_GUIDE.md      # Guida deploy JSON-LD
│   └── AGENT_HANDOFF.md                    # Handoff per agente successivo
│
├── landing page/                   # Output frontend (landing page HTML5)
│   └── plenitude-fixa-time_v1.html # Landing page Orbit Glass Brutal design (CSS-only, no JS framework)
│
├── FRONTEND_DESIGN_HANDOFF.md      # Handoff SEO → Frontend: dati, copy, brand, struttura, JSON-LD
├── skills-lock.json                # Lock file per skill esterna ui-ux-pro-max
│
├── .claude/
│   └── settings.local.json         # Permessi tool pre-approvati per Claude Code
│
└── .agents/skills/                 # Skill installate (ui-ux-pro-max per design system)
```

## Workflow (WAT)
Il workflow segue 7 fasi ordinate. Non saltare step.

| Fase | Nome | Tool | Descrizione |
|------|------|------|-------------|
| 0 | Setup & Verifica | — | Verifica dipendenze Python, crea directory mancanti |
| 1 | Data Collection | `01`, `02` | Estrazione dati ARERA (CSV+XML) + scraping competitor segugio.it. Nessun input utente richiesto |
| 2 | **USER ACTION** | `00b` | L'utente fornisce file CSV in `input/` (GSC, Ahrefs KW, Content Gap). Tool 00b normalizza da Downloads/ |
| 3 | Keyword Analysis | `03`, `04` | Merge keyword da 4 sorgenti → keyword master con cluster/intent/priority. Analisi contenuto con H-tag, FAQ, entity coverage |
| 4 | Output Generation | `05`, `06`, `07`, `08` | Generazione dei 5 deliverable: JSON-LD, XLSX keyword, content brief + copy, operational report |
| 5 | Reflection Gate | `09` | Self-audit obbligatorio. Score ponderato >= 90/100 per passare. Exit code 0 = PASSED, 1 = FAILED |
| 6 | Consegna | — | Validazione manuale: schema.org validator, spot-check prezzi XLSX, word count brief, CTR forecast |

**Scorciatoie:**
- Solo audit tecnico → Fase 0, 1, 4 (solo Tool 08), 5
- Solo content brief → Fase 0, 1, 2, 3, 4 (solo Tool 07)

## Input attesi

### Automatici (Fase 1 — nessun intervento utente)
- **ARERA CSV:** `/Users/alenoto29/Desktop/offerte_luce_mercato_libero_pulito_20260203.csv`
- **ARERA XML:** `/Users/alenoto29/Downloads/PO_Offerte_E_MLIBERO_20260303.xml` (sorgente primaria, piu' recente)
- **Competitor URL:** `https://tariffe.segugio.it/adsl-energia-gas/plenitude/luce/fixa-time-web-luce/scheda-11664.aspx`

### Manuali (Fase 2 — forniti dall'utente)
| File | Sorgente | Colonne richieste |
|------|----------|-------------------|
| `input/gsc_export.csv` | Google Search Console > Performance > pagina target | Query, Clicks, Impressions, CTR, Position |
| `input/ahrefs_keywords.csv` | Ahrefs Keyword Explorer > export | Keyword, Volume, KD, CPC |
| `input/ahrefs_content_gap.csv` | Ahrefs > Content Gap > vs segugio.it | Keyword, Volume, KD |
| `input/papernest_organic.csv` | Ahrefs > Organic Keywords (filtro Fixa Time) | Keyword, Volume, KD, CPC, Current position *(opzionale)* |

### Tool 00b (normalizzatore)
Legge file raw UTF-16 (tab-separated) da `~/Downloads/` e li converte in CSV UTF-8 normalizzati in `input/`. Gestisce:
- Merge di 3 file Ahrefs matching-terms con deduplicazione (max Volume)
- Encoding UTF-16 LE → UTF-8
- Estrazione colonne competitor dal Content Gap

## Output

### Deliverable finali (6 file in `output/`)
- [ ] `keyword_research_YYYYMMDD.xlsx` — 4 sheet: Clusters, Volumes, Intent, Priority con color coding (verde >= 70, giallo 40-69, rosso < 40, azzurro = content gap)
- [ ] `content_brief_YYYYMMDD.md` — 10 sezioni, architettura H-tag (H1→H3), keyword placement map, entity coverage, internal linking
- [ ] `copy_suggestions_YYYYMMDD.md` — 3 varianti title (max 60 char), 3 meta description (max 155 char), H1 intro, FAQ draft
- [ ] `jsonld_schema_YYYYMMDD.json` — @graph con 7 nodi: WebPage, Product Luce (2 Offer: bioraria + monoraria), Product Gas, FAQPage, BreadcrumbList, Organization Plenitude, Organization papernest
- [ ] `operational_report_YYYYMMDD.xlsx` — Sheet 1: Technical_SEO (14 campi vs competitor) + Sheet 2: Forecast_30_60_90 (posizione, impressions, clicks, CTR)
- [ ] `skills/seo-scheda-offerta/SKILL.md` — Skill riutilizzabile aggiornata

### Output frontend (separato)
- [ ] `landing page/plenitude-fixa-time_v1.html` — Landing page HTML5 autonoma, design Orbit Glass Brutal, CSS-only (no JS framework), responsive

## Validazione

### Automatica (Tool 09 — Reflection Gate)
Score ponderato >= 90/100 su 8 check:
| Check | Peso | Criterio |
|-------|------|----------|
| XLSX keyword esiste | 10 | File presente in output/ |
| Cluster obbligatori (primary, tariff_type, comparison) | 15 | Tutti presenti nel keyword master |
| Content brief 10 sezioni | 15 | Sezioni `## 1.` a `## 10.` presenti |
| Copy suggestions 3+ varianti | 10 | Almeno 3 "Variante" nel testo |
| JSON-LD types completi | 15 | Product, FAQPage, BreadcrumbList, Organization |
| JSON-LD Luce+Gas multi-offer | 5 | 2 Product con Luce che ha 2 Offer |
| Entity coverage >= 80% | 15 | 8 entita' richieste: Plenitude, ENI, ARERA, mercato libero, fascia F1, fascia F91, PUN, prezzo fisso |
| Prezzo ARERA referenziato | 10 | F1 trovato in brief/jsonld/copy |
| Operational report esiste | 5 | File presente in output/ |

### Manuale (post-gate, obbligatoria)
1. Validare JSON-LD su https://validator.schema.org
2. Spot-check XLSX prezzi: F1 e F91 coerenti con ARERA
3. Word count brief >= 1.500 parole
4. Forecast Day 90: clicks > 0

## Log

| Data | Evento | Tool/File |
|------|--------|-----------|
| 2026-03-12 | Creazione pipeline iniziale con 10 tool (00-09) | Tutti |
| 2026-03-12 | Fix SSL error macOS: migrato da urllib a httpx | `02_competitor_scraper.py` |
| 2026-03-12 | Aggiunto fallback manuale + stub data per segugio.it 403 | `02_competitor_scraper.py` |
| 2026-03-12 | Prima esecuzione completa: Reflection Gate PASSED | `09_reflection_gate.py` |
| 2026-03-12 | Aggiunto supporto XML ARERA (marzo 2026) come sorgente primaria | `01_arera_extractor.py` |
| 2026-03-12 | Aggiunto Product Gas + multi-Offer Luce nel JSON-LD | `05_jsonld_generator.py` |
| 2026-03-12 | Aggiunta sezione gas e variant selector UI nel content brief | `07_content_brief_generator.py` |
| 2026-03-12 | Creato Tool 00b per normalizzazione input da Downloads | `00b_prepare_inputs.py` |
| 2026-03-22 | Migrazione progetto in `/Desktop/git/work/seo/scheda-offerta/` | Tutti |
| 2026-03-22 | Creazione SPEC.md | `SPEC.md` |
| 2026-04-13 | Supporto multi-offerta: nuove `lib/offer_loader.py`, `tools/build_xlsx_deliverables.py`, `tools/multi_offer_reflection.py`. Aggiunte cartelle `acea fix/` e `octopus 12 m/` con `offer_config.json` + pipeline dedicata. Tool 01/02 bypassati per offerte multi-offer (dati ARERA pre-estratti in config, no competitor scrape). Fixa Time legacy invariato. | `lib/`, `tools/build_xlsx_deliverables.py`, `tools/multi_offer_reflection.py`, `acea fix/`, `octopus 12 m/` |
