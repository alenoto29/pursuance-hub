# CLAUDE.md — scheda-offerta

Pipeline SEO end-to-end per pagine offerta energia su papernest.it. Case attuale: Plenitude Fixa Time.

## Architettura a 2 agenti

- **SEO Agent** (`skills/seo-scheda-offerta/SKILL.md`): produce 6 deliverable (keyword XLSX, content brief, JSON-LD, copy suggestions, operational report, handoff)
- **Frontend Agent** (`skills/frontend-scheda-offerta/SKILL.md`): consuma `FRONTEND_DESIGN_HANDOFF.md` → produce HTML5 landing page (Orbit Glass Brutal, CSS-only, no JS framework)

## Pipeline Python (esecuzione sequenziale obbligatoria)

```bash
# Da work/seo/scheda-offerta/ — NON saltare step
python3 tools/00b_prepare_inputs.py        # normalizza CSV raw → input/
python3 tools/01_arera_extractor.py        # ARERA XML/CSV → .tmp/arera_fixa_time.json
python3 tools/02_competitor_scraper.py     # segugio.it → .tmp/ (403 fallback: HTML manuale)
python3 tools/03_keyword_merger.py         # GSC+Ahrefs → .tmp/keyword_master.json
python3 tools/04_content_analyzer.py       # H-tag + entity → .tmp/content_structure.json
python3 tools/05_jsonld_generator.py       # 7 nodi schema.org → output/
python3 tools/06_xlsx_builder.py           # 4 sheet keyword → output/
python3 tools/07_content_brief_generator.py # brief 11 sezioni + copy → output/
python3 tools/08_operational_report.py     # Technical SEO + Forecast → output/
python3 tools/09_reflection_gate.py        # gate finale: score >= 90/100, exit 0=PASS
```

Input richiesti in `input/`: `gsc_export.csv`, `ahrefs_keywords.csv`, `ahrefs_content_gap.csv`. Tool `00_demo_data_generator.py` genera dati demo per test.

## Regole non negoziabili

- **Zero prezzi inventati** — solo da ARERA XML/CSV o file utente
- **Reflection Gate obbligatorio** — score < 90 = nessuna consegna
- **JSON-LD verbatim** — Section 9 del handoff va copiata esattamente, nessuna modifica
- **Frontend**: invocare skill `/frontend-design` PRIMA di qualsiasi output HTML

## File chiave

| File | Ruolo |
|---|---|
| `SPEC.md` | Specifica master (7 fasi, 9 tool, validation) |
| `FRONTEND_DESIGN_HANDOFF.md` | Handoff SEO→Frontend (12 sezioni: brand, copy, prezzi, JSON-LD) |
| `output/AGENT_HANDOFF.md` | Handoff a agente successivo |
| `output/JSONLD_IMPLEMENTATION_GUIDE.md` | Guida deploy WP (vanilla + Rank Math + Yoast) |
| `landing-page/plenitude-fixa-time_v1.html` | Output frontend corrente |

## Multi-offer workflow (dal 2026-04-13)

Dal 2026-04-13 la pipeline supporta schede offerta multiple oltre a Fixa Time. Ogni nuova offerta vive nella sua cartella sibling con input/output/.tmp/landing-page isolati.

### Struttura per-offerta

```
scheda-offerta/
├── <offer folder>/                     # es. "acea fix", "octopus 12 m"
│   ├── offer_config.json               # SOURCE OF TRUTH per prezzi, brand, SEO, entity coverage
│   ├── input/ahrefs_keywords.csv       # UTF-8, colonne Keyword,Volume,KD
│   ├── .tmp/                           # scratch, non committato
│   ├── output/                         # 6 deliverable per-offerta
│   │   ├── keyword_research_<slug>_<date>.xlsx
│   │   ├── operational_report_<slug>_<date>.xlsx
│   │   ├── content_brief_<slug>_<date>.md
│   │   ├── copy_suggestions_<slug>_<date>.md
│   │   ├── jsonld_schema_<slug>_<date>.json
│   │   └── AGENT_HANDOFF.md
│   ├── landing-page/<slug>_v1.html     # HTML Orbit Glass Brutal
│   └── FRONTEND_DESIGN_HANDOFF.md      # handoff SEO→Frontend
```

### Tool multi-offer

- **`lib/offer_loader.py`** — `load_offer(folder)` legge `offer_config.json`, valida schema minimo, ritorna `(config_dict, OfferPaths)` con path risolti. Default `None` = fixa time legacy (backward compat).
- **`tools/build_xlsx_deliverables.py --offer "<folder>"`** — costruisce i 2 XLSX (keyword research 4-sheet + operational report 2-sheet). Classifica le keyword per cluster/intent/priority usando `cluster_seeds` del config.
- **`tools/multi_offer_reflection.py --offer "<folder>"`** — reflection gate per-offerta (9 check ponderati, soglia 90/100).
- **Deliverable testuali** (brief, copy, JSON-LD, handoff): delegati a subagent con prompt dedicato — troppo creativi per script deterministico. Il subagent legge `offer_config.json` + i reference fixa time in `output/*_20260312.*` come template strutturale.

### Quando usare questa modalità

- Sempre per offerte diverse da Plenitude Fixa Time.
- Tool `01_arera_extractor.py` e `02_competitor_scraper.py` sono **bypassati** in multi-offer: i dati ARERA vengono pre-estratti manualmente dai file `work/seo/arera/<data>/*.xml` e incorporati in `offer_config.json`. I competitor scrape sono disabilitati (no comparazione in pagina di default).
- Override utente sui prezzi (es. semplificazione di un triorario in monorario) devono essere registrati nel campo `data_source_notes` del config con motivazione.

### Esempio rapido

```bash
# 1. Creare la cartella con offer_config.json + input/ahrefs_keywords.csv
# 2. XLSX
python3 tools/build_xlsx_deliverables.py --offer "acea fix"
# 3. Deliverable testuali via subagent (brief, copy, jsonld, handoff)
# 4. Reflection gate
python3 tools/multi_offer_reflection.py --offer "acea fix"
```

## Dipendenze

- Python 3.14+: `xlsxwriter`, `lxml`, `httpx`, `bs4`, `requests`
- Design System CAT: `work/seo/design-system/CLAUDE.md` (gate obbligatorio per HTML)
