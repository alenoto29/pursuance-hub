---
name: seo-scheda-offerta
description: Complete SEO analysis for energy offer pages (electricity/gas) on papernest.it. Produces 6 deliverables: keyword research XLSX (4 sheets), content brief with H-tag architecture, copy suggestions, schema.org JSON-LD ready for implementation, operational technical report with 30/60/90-day forecast, and updated skill. Use when the user asks "SEO offer analysis", "energy offer page", "electricity gas keyword research", "energy entity SEO", "structured data offer", "papernest content brief", or provides a provider + offer name + GSC/Ahrefs export.
---

# SEO Scheda Offerta

Execute a complete SEO analysis for an energy offer page on papernest.it, producing all deliverables needed to rank organically on Google Search, rich snippets, and AI Overviews.

## Gotchas
- **403 on competitor scraper**: segugio.it and other competitors block bots. Fallback: ask Alessandro for manually saved HTML. Don't invent competitor data.
- **ARERA CSV format changed**: ARERA periodically updates the format. If columns don't match, STOP and flag — don't try to parse with assumptions.
- **Reflection Gate ignored**: the temptation is to deliver without running Tool 09. The gate is mandatory — score < 90 = don't deliver.
- **Keyword cannibalization**: if the main keyword is already targeted by another papernest.it page, flag the risk BEFORE producing the content brief.

## Runtime Rules

- Execute phases in strict sequence (0 → 6), skipping no steps.
- Stop and ask for missing inputs before proceeding to Phase 3.
- Don't invent prices, statistics, or tariff data — use only ARERA CSV or GSC/Ahrefs files provided by the user.
- Output tone: Papernest — informative, clear, user-oriented.
- All text in Italian; code comments in English.
- Intermediate files in `.tmp/`; final files in `output/`.
- Execute the Reflection Gate (Tool 09) mandatorily before delivery.

## Required Input

Request and validate before starting Phase 3:

1. **Provider name** and **commercial offer name** (e.g., "Plenitude Fixa Time Luce").
2. **Reference competitor URL** (e.g., segugio.it offer page).
3. **`input/gsc_export.csv`** — Google Search Console, columns: `Query, Clicks, Impressions, CTR, Position`.
4. **`input/ahrefs_keywords.csv`** — Ahrefs Keyword Explorer export, columns: `Keyword, Volume, KD, CPC, Position`.
5. **`input/ahrefs_content_gap.csv`** — Ahrefs Content Gap vs at least 1 competitor, columns: `Keyword, Volume, KD, + competitor positions`.
6. Confirmation that the offer is listed on the ARERA Portal (for official pricing data).

If `input/` files are missing: print specific error and stop.

## Decision Workflow

- Technical audit only → execute Phase 0, 1, 4 (Tool 08 only), 5. Stop.
- Content brief only → execute Phase 0, 1, 2, 3, 4 (Tool 07 only). Stop.
- All 6 deliverables → execute all phases in sequence.
- Never proceed to copy writing (Tool 07) without keyword master (Tool 03 completed).

## Execution

Follow the complete workflow in `workflows/seo-scheda-offerta.md`.
Tool scripts in `tools/`. Final output in `output/`.

```bash
# Phase 0-1 (no user input required)
python3 tools/01_arera_extractor.py
python3 tools/02_competitor_scraper.py

# Provide input/ files before proceeding

# Phase 2-4
python3 tools/03_keyword_merger.py
python3 tools/04_content_analyzer.py
python3 tools/05_jsonld_generator.py
python3 tools/06_xlsx_builder.py
python3 tools/07_content_brief_generator.py
python3 tools/08_operational_report.py

# Reflection Gate
python3 tools/09_reflection_gate.py
```

## Mandatory Deliverables (6)

Always produce, in this order:

1. `output/keyword_research_YYYYMMDD.xlsx` — 4 sheets: Clusters, Volumes, Intent, Priority
2. `output/content_brief_YYYYMMDD.md` — 10 sections, H-tag architecture, keyword placement
3. `output/copy_suggestions_YYYYMMDD.md` — 3 title variants, 3 meta descriptions, H1 intro, FAQ draft
4. `output/jsonld_schema_YYYYMMDD.json` — Product, Offer, Organization, FAQPage, BreadcrumbList
5. `output/operational_report_YYYYMMDD.xlsx` — Technical_SEO + Forecast_30_60_90
6. `skills/seo-scheda-offerta/SKILL.md` — updated with newly learned patterns

## Non-Negotiable QA Gates

- **Reflection Gate score ≥ 90/100** (Tool 09) before any delivery.
- **Pricing data**: only from ARERA CSV or user-provided files. Zero inventions.
- **Entity coverage**: all 8 required entities in the content brief.
- **JSON-LD**: validate on `https://validator.schema.org` before delivery.
- **Forecast**: always state "Estimates from GSC baseline + average sector CTR curves, no external APIs."

## Python Dependencies

```bash
pip3 install beautifulsoup4 requests
# Already installed: xlsxwriter 3.2.9, lxml 6.0.2, httpx 0.28.1
```

## 3 Test Prompts (to validate the skill)

1. "Analyze the Plenitude Fixa Time offer page on papernest.it and provide the keyword research XLSX with 4 sheets."
2. "Generate the complete schema.org JSON-LD for the Fixa Time offer page: Product, FAQPage and BreadcrumbList with ARERA data."
3. "Create the content brief with H-tag architecture and keyword placement map for the Plenitude Fixa Time page on papernest.it."

## Full Reference

Detailed protocol in `skills/seo-scheda-offerta/references/seo-scheda-offerta-v1.0.md`

## Operational Notes

- Tested on: Python 3.14.2, macOS Darwin 24.6.0
- Intermediate files in `.tmp/` — don't commit to git
- ARERA CSV: `/Users/alenoto29/Desktop/offerte_luce_mercato_libero_pulito_20260203.csv`
- Default reference competitor: `https://tariffe.segugio.it/adsl-energia-gas/plenitude/luce/fixa-time-web-luce/scheda-11664.aspx`
