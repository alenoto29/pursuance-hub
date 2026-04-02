# CLAUDE.md — scheda-offerta

Pipeline SEO end-to-end per pagine offerta energia su papernest.it. Case attuale: Plenitude Fixa Time.

## Architettura a 2 agenti

- **SEO Agent** (`skills/seo-scheda-offerta/SKILL.md`): produce 6 deliverable (keyword XLSX, content brief, JSON-LD, copy suggestions, operational report, handoff)
- **Frontend Agent** (`skills/frontend-scheda-offerta/SKILL.md`): consuma `FRONTEND_DESIGN_HANDOFF.md` → produce HTML5 landing page (Orbit Glass Brutal, CSS-only, no JS framework)

## Pipeline Python (esecuzione sequenziale obbligatoria)

```bash
# Da work/scheda-offerta/ — NON saltare step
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

## Dipendenze

- Python 3.14+: `xlsxwriter`, `lxml`, `httpx`, `bs4`, `requests`
- Design System CAT: `work/design-system/CLAUDE.md` (gate obbligatorio per HTML)
