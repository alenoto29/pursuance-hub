---
name: seo-scheda-offerta
version: 1.0
description: Workflow SEO analysis completo per schede offerta energia su papernest.it.
---

# Workflow: SEO Scheda Offerta Energia

## Runtime Rules

- Eseguire le fasi in ordine rigoroso (0 → 6). Non saltare step.
- Fermarsi alla Fase 2 se i file `input/` sono assenti.
- Non inventare prezzi, keyword o entità. Usare solo dati ARERA, GSC e Ahrefs.
- Tutti i `.tmp/` files sono rigenerabili. I file `output/` sono i deliverable finali.
- Eseguire sempre Tool 09 (Reflection Gate) prima della consegna.
- Tono output: italiano, Papernest style (informativo, chiaro, orientato all'utente).

---

## Fase 0: Setup & Verifica Ambiente

```bash
cd "/Users/alenoto29/Desktop/scheda offerta"

# Verifica dipendenze Python
python3 -c "import xlsxwriter, lxml, httpx; print('OK')"

# Crea directory se mancanti
mkdir -p tools workflows skills/seo-scheda-offerta/references input .tmp output
```

---

## Fase 1: Data Collection (no input utente richiesto)

### Step 1.1 — ARERA Extractor
```bash
python3 tools/01_arera_extractor.py
```
**Verifica:** `.tmp/arera_fixa_time.json` ha 2 record (monorario + biorario)
```bash
python3 -c "import json; d=json.load(open('.tmp/arera_fixa_time.json')); print(len(d), 'record')"
```

### Step 1.2 — Competitor Scraper
```bash
python3 tools/02_competitor_scraper.py
```
**Verifica:** `.tmp/competitor_parsed.json` esiste e ha title non vuoto
```bash
python3 -c "import json; d=json.load(open('.tmp/competitor_parsed.json')); print('title:', d.get('title','(vuoto)')[:60])"
```

> **NOTA:** Se il competitor restituisce 403 (anti-bot), il tool scrive un STUB in `.tmp/competitor_parsed.json`
> e stampa le istruzioni per il fallback manuale (salva HTML da browser → `.tmp/competitor_raw.html` → riesegui).

---

## ⏸ Fase 2: USER ACTION REQUIRED

Inserire nella directory `input/`:

| File | Sorgente | Colonne richieste |
|------|----------|-------------------|
| `input/gsc_export.csv` | Google Search Console > Performance > pagina target > Export CSV | Query, Clicks, Impressions, CTR, Position |
| `input/ahrefs_keywords.csv` | Ahrefs Keyword Explorer > export | Keyword, Volume, KD, CPC, Current position |
| `input/ahrefs_content_gap.csv` | Ahrefs > Site Explorer > papernest.it > Content Gap > vs segugio.it > export | Keyword, Volume, KD |

**Se la pagina non esiste ancora in GSC:** esportare i dati del hub page (`/offerte/luce/`) come proxy baseline.

---

## Fase 3: Keyword Analysis

### Step 3.1 — Keyword Merger
```bash
python3 tools/03_keyword_merger.py
```
**Verifica:** `.tmp/keyword_master.json` ha `total_keywords > 20`
```bash
python3 -c "import json; d=json.load(open('.tmp/keyword_master.json')); print(d['total_keywords'], 'keyword')"
```

### Step 3.2 — Content Analyzer
```bash
python3 tools/04_content_analyzer.py
```
**Verifica:** `.tmp/content_structure.json` ha almeno 4 sezioni e 3 FAQ
```bash
python3 -c "import json; d=json.load(open('.tmp/content_structure.json')); print(len(d['sections']), 'sezioni,', len(d['faq_block']), 'FAQ')"
```

---

## Fase 4: Output Generation

Eseguire in sequenza:

### Step 4.1 — JSON-LD
```bash
python3 tools/05_jsonld_generator.py
```
**Verifica:** `output/jsonld_schema_*.json` esiste con 6 nodi nel @graph

### Step 4.2 — Keyword XLSX
```bash
python3 tools/06_xlsx_builder.py
```
**Verifica:** `output/keyword_research_*.xlsx` esiste, aprire e verificare 4 sheet

### Step 4.3 — Content Brief + Copy
```bash
python3 tools/07_content_brief_generator.py
```
**Verifica:** `output/content_brief_*.md` ha 10 sezioni `## 1.` → `## 10.`

### Step 4.4 — Operational Report
```bash
python3 tools/08_operational_report.py
```
**Verifica:** `output/operational_report_*.xlsx` ha sheet `Technical_SEO` e `Forecast_30_60_90`

---

## Fase 5: Reflection Gate ← OBBLIGATORIA PRIMA DELLA CONSEGNA

```bash
python3 tools/09_reflection_gate.py
```

- **Exit code 0 + "GATE PASSED":** procedi con consegna
- **Exit code 1 + "GATE FAILED":** leggi i check falliti, correggi il tool specifico, riesegui

**Soglia:** score medio ponderato ≥ 90/100

---

## Fase 6: Consegna

### Deliverable checklist (6 file in `output/`)

- [ ] `keyword_research_YYYYMMDD.xlsx` — 4 sheet: Clusters, Volumes, Intent, Priority
- [ ] `content_brief_YYYYMMDD.md` — 10 sezioni, architettura H-tag, keyword placement
- [ ] `copy_suggestions_YYYYMMDD.md` — 3 varianti title, 3 meta desc, H1 intro, FAQ draft
- [ ] `jsonld_schema_YYYYMMDD.json` — Product, Offer, Org, FAQPage, BreadcrumbList
- [ ] `operational_report_YYYYMMDD.xlsx` — Technical_SEO + Forecast_30_60_90
- [ ] `skills/seo-scheda-offerta/SKILL.md` — skill riutilizzabile

### Step di validazione manuale (obbligatori)

1. **Valida JSON-LD:** vai su https://validator.schema.org, incolla il contenuto di `output/jsonld_schema_*.json`
2. **Spot-check XLSX prezzi:** verifica F1=0.1344, F91=0.1306 nel keyword research
3. **Word count check:** content brief target ≥ 1.500 parole
4. **CTR estimate check:** Forecast Day 90 deve mostrare clicks > 0

---

## Errori Noti e Workaround

| Errore | Causa | Fix |
|--------|-------|-----|
| Tool 02: 403 Forbidden | segugio.it CDN anti-bot | Salva HTML manualmente da browser in `.tmp/competitor_raw.html`, riesegui Tool 02 |
| Tool 02: SSL certificate failed | macOS Python 3 senza certifi | Usa `httpx` (già installato) — fix già implementato |
| Tool 03: MISSING input files | File CSV non in `input/` | Fornire GSC + Ahrefs exports come da Fase 2 |
| Tool 06: xlsxwriter not found | Dipendenza mancante | `pip3 install xlsxwriter` |

---

## Quick Start (fresh run)

```bash
cd "/Users/alenoto29/Desktop/scheda offerta"

# Fase 1 (no input richiesto)
python3 tools/01_arera_extractor.py
python3 tools/02_competitor_scraper.py

# --- FORNIRE FILE input/ ---

# Fase 3
python3 tools/03_keyword_merger.py
python3 tools/04_content_analyzer.py

# Fase 4
python3 tools/05_jsonld_generator.py
python3 tools/06_xlsx_builder.py
python3 tools/07_content_brief_generator.py
python3 tools/08_operational_report.py

# Fase 5 — Gate
python3 tools/09_reflection_gate.py
```

---

## Self-Improvement Log

| Data | Issue | Fix | Tool aggiornato |
|------|-------|-----|-----------------|
| 2026-03-12 | urllib SSL error su macOS | Migrato a httpx | 02_competitor_scraper.py |
| 2026-03-12 | segugio.it 403 anti-bot | Fallback manuale + stub data | 02_competitor_scraper.py |
