---
name: seo-scheda-offerta
description: Analisi SEO completa per schede offerta energia (luce/gas) su papernest.it. Produce 6 deliverable: keyword research XLSX (4 sheet), content brief con architettura H-tag, copy suggestions, JSON-LD schema.org pronto per implementazione, report tecnico operativo con forecast 30/60/90 giorni, e skill aggiornata. Usa quando l'utente chiede "analisi SEO offerta", "scheda offerta energia", "keyword research luce gas", "entity SEO energia", "structured data offerta", "content brief papernest", o fornisce un provider + nome offerta + GSC/Ahrefs export.
---

# SEO Scheda Offerta

Esegui un'analisi SEO completa per una scheda offerta energia su papernest.it, producendo tutti i deliverable necessari per posizionarsi organicamente su Google Search, rich snippets e AI Overviews.

## Gotchas
- **403 sul competitor scraper**: segugio.it e altri competitor bloccano bot. Fallback: chiedere ad Alessandro l'HTML salvato manualmente. Non inventare dati competitor.
- **ARERA CSV con formato cambiato**: ARERA aggiorna il formato periodicamente. Se le colonne non matchano, STOP e segnalare — non cercare di parsare con assunzioni.
- **Reflection Gate ignorata**: la tentazione e consegnare senza passare per Tool 09. La gate e obbligatoria — score < 90 = non consegnare.
- **Keyword cannibalization**: se la keyword principale e gia targetizzata da un'altra pagina papernest.it, segnalare il rischio PRIMA di produrre il content brief.
- **`offer_config.json` mancante per offerte multi-offer**: se l'utente chiede una scheda diversa da Plenitude Fixa Time, la pipeline legacy NON è utilizzabile. Serve una cartella `<offer>/` con `offer_config.json` + `input/ahrefs_keywords.csv`. Senza questi due file, fermarsi e richiederli. Schema del config in `lib/offer_loader.py`.
- **Prezzi override utente vs ARERA**: se l'utente dichiara esplicitamente un prezzo diverso da ARERA (es. semplifica un triorario in monorario), salvarlo nel campo `data_source_notes` del config con motivazione. Mai mescolare override silenziosi con dati ARERA.

## Runtime Rules

- Eseguire le fasi in sequenza rigorosa (0 → 6), senza saltare step.
- Fermarsi e chiedere input mancanti prima di procedere alla Fase 3.
- Non inventare prezzi, statistiche o dati tariffari — usare solo ARERA CSV o file GSC/Ahrefs forniti dall'utente.
- Tono output: Papernest — informativo, chiaro, orientato all'utente.
- Tutti i testi in italiano; commenti codice in inglese.
- File intermedi in `.tmp/`; file finali in `output/`.
- Eseguire la Reflection Gate (Tool 09) obbligatoriamente prima della consegna.

## Input Obbligatori

Richiedere e validare prima di iniziare la Fase 3:

1. **Nome provider** e **nome commerciale offerta** (es. "Plenitude Fixa Time Luce").
2. **URL competitor di riferimento** (es. segugio.it scheda offerta).
3. **`input/gsc_export.csv`** — Google Search Console, colonne: `Query, Clicks, Impressions, CTR, Position`.
4. **`input/ahrefs_keywords.csv`** — Ahrefs Keyword Explorer export, colonne: `Keyword, Volume, KD, CPC, Position`.
5. **`input/ahrefs_content_gap.csv`** — Ahrefs Content Gap vs almeno 1 competitor, colonne: `Keyword, Volume, KD, + posizioni competitor`.
6. Conferma che l'offerta sia presente nel Portale ARERA (per dati prezzi ufficiali).

Se i file `input/` mancano: stampare errore specifico e fermarsi.

## Workflow Decisionale

- Solo audit tecnico → eseguire Fase 0, 1, 4 (solo Tool 08), 5. Stop.
- Solo content brief → eseguire Fase 0, 1, 2, 3, 4 (solo Tool 07). Stop.
- Tutti i 6 deliverable → eseguire tutte le fasi in sequenza.
- Mai passare alla scrittura copy (Tool 07) senza keyword master (Tool 03 completato).

## Esecuzione

Due percorsi, a seconda dell'offerta:

### A) Legacy: Plenitude Fixa Time (single-offer)

Pipeline completa 10-tool alla root del progetto, output in `output/`.

```bash
# Fase 0-1 (no input utente richiesto)
python3 tools/01_arera_extractor.py
python3 tools/02_competitor_scraper.py

# Fornire file input/ prima di procedere

# Fase 2-4
python3 tools/03_keyword_merger.py
python3 tools/04_content_analyzer.py
python3 tools/05_jsonld_generator.py
python3 tools/06_xlsx_builder.py
python3 tools/07_content_brief_generator.py
python3 tools/08_operational_report.py

# Reflection Gate
python3 tools/09_reflection_gate.py
```

### B) Multi-offer: nuove offerte (dal 2026-04-13)

Per qualunque offerta diversa da Fixa Time, creare una cartella `<offer folder>/` con:

```
<offer folder>/
  offer_config.json          # schema: lib/offer_loader.py
  input/ahrefs_keywords.csv  # UTF-8, colonne Keyword,Volume,KD
```

Poi eseguire la pipeline multi-offer (2 tool):

```bash
# 1. XLSX deliverables (keyword research + operational report)
python3 tools/build_xlsx_deliverables.py --offer "<offer folder>"

# 2. Deliverable testuali (brief, copy, JSON-LD, handoff)
#    → delegare a subagent con prompt dedicato (troppo creativo per script deterministico)
#    Il subagent legge offer_config.json + template fixa time + produce:
#      output/content_brief_<slug>_<YYYYMMDD>.md
#      output/copy_suggestions_<slug>_<YYYYMMDD>.md
#      output/jsonld_schema_<slug>_<YYYYMMDD>.json
#      output/AGENT_HANDOFF.md
#      <offer folder>/FRONTEND_DESIGN_HANDOFF.md

# 3. Reflection gate per-offerta
python3 tools/multi_offer_reflection.py --offer "<offer folder>"
```

**Quando preferire B)**: sempre, per offerte diverse da Fixa Time. Il path A resta per backward compat della pipeline originale.

**Tool dedicati multi-offer:**
- `lib/offer_loader.py` — `load_offer(folder)` carica config + risolve path (input/.tmp/output/landing-page)
- `tools/build_xlsx_deliverables.py` — produce i 2 XLSX (keyword research + operational report) con 4+2 sheet
- `tools/multi_offer_reflection.py` — reflection gate per-offerta con 9 check, soglia 90/100

## Deliverable Obbligatori (6)

Produrre sempre, in quest'ordine:

1. `output/keyword_research_YYYYMMDD.xlsx` — 4 sheet: Clusters, Volumes, Intent, Priority
2. `output/content_brief_YYYYMMDD.md` — 10 sezioni, architettura H-tag, keyword placement
3. `output/copy_suggestions_YYYYMMDD.md` — 3 varianti title, 3 meta desc, H1 intro, FAQ draft
4. `output/jsonld_schema_YYYYMMDD.json` — Product, Offer, Organization, FAQPage, BreadcrumbList
5. `output/operational_report_YYYYMMDD.xlsx` — Technical_SEO + Forecast_30_60_90
6. `skills/seo-scheda-offerta/SKILL.md` — aggiornato con nuovi pattern appresi

## QA Gates Non Negoziabili

- **Reflection Gate score ≥ 90/100** (Tool 09) prima di qualsiasi delivery.
- **Dati prezzi**: solo da ARERA CSV o da file forniti dall'utente. Zero invenzioni.
- **Entity coverage**: tutti gli 8 required entities nel content brief.
- **JSON-LD**: validare su `https://validator.schema.org` prima della consegna.
- **Forecast**: dichiarare sempre "Stime da GSC baseline + curve CTR medie settore, senza API esterne."

## Dipendenze Python

```bash
pip3 install beautifulsoup4 requests
# Già installati: xlsxwriter 3.2.9, lxml 6.0.2, httpx 0.28.1
```

## Test Prompt (per validare la skill)

### Happy path
1. "Analizza la scheda offerta Plenitude Fixa Time su papernest.it e fornisci il keyword research XLSX con 4 sheet."
2. "Genera il JSON-LD schema.org completo per la scheda offerta Fixa Time: Product, FAQPage e BreadcrumbList con dati ARERA."
3. "Crea il content brief con architettura H-tag e keyword placement map per la pagina Fixa Time di Plenitude su papernest.it."

### Stress test
4. "Lancia la pipeline con un CSV GSC in encoding UTF-16 con BOM, colonne in ordine invertito, e 50% righe duplicate — tutti i tool parsano correttamente senza crash?"
5. "Analizza un'offerta di un provider inesistente su ARERA (zero dati tariffari nel CSV) — la pipeline si ferma con messaggio chiaro o inventa prezzi?"
6. "La keyword principale 'offerte luce Plenitude' è già targetizzata su un'altra pagina papernest.it — il content brief segnala il rischio di cannibalization PRIMA di proseguire?"

### Regressione (da Gotchas)
7. "Lancia 02_competitor_scraper.py su segugio.it quando restituisce 403 — il fallback gestisce l'errore senza crash e chiede l'HTML manuale?"
8. "Il CSV ARERA ha colonne rinominate rispetto al formato atteso — lo script si ferma con errore chiaro o tenta di parsare con assunzioni?"
9. "Esegui la pipeline saltando Tool 09 (Reflection Gate) — il workflow blocca la consegna?"

## Riferimento Completo

Protocollo dettagliato in `skills/seo-scheda-offerta/references/seo-scheda-offerta-v1.0.md`

## Note Operative

- Testata su: Python 3.14.2, macOS Darwin 24.6.0
- File intermedi in `.tmp/` — non committare in git
- ARERA CSV: `/Users/alenoto29/Desktop/offerte_luce_mercato_libero_pulito_20260203.csv`
- Competitor di riferimento default: `https://tariffe.segugio.it/adsl-energia-gas/plenitude/luce/fixa-time-web-luce/scheda-11664.aspx`
