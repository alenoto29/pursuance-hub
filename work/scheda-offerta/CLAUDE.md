# CLAUDE.md — scheda-offerta

End-to-end SEO pipeline for energy offer pages on papernest.it. Current case: Plenitude Fixa Time.

## 2-agent architecture

- **SEO Agent** (`skills/seo-scheda-offerta/SKILL.md`): produces 6 deliverables (keyword XLSX, content brief, JSON-LD, copy suggestions, operational report, handoff)
- **Frontend Agent** (`skills/frontend-scheda-offerta/SKILL.md`): consumes `FRONTEND_DESIGN_HANDOFF.md` → produces HTML5 landing page (Orbit Glass Brutal, CSS-only, no JS framework)

## Python pipeline (mandatory sequential execution)

```bash
# From work/scheda-offerta/ — do NOT skip steps
python3 tools/00b_prepare_inputs.py        # normalize raw CSV → input/
python3 tools/01_arera_extractor.py        # ARERA XML/CSV → .tmp/arera_fixa_time.json
python3 tools/02_competitor_scraper.py     # segugio.it → .tmp/ (403 fallback: manual HTML)
python3 tools/03_keyword_merger.py         # GSC+Ahrefs → .tmp/keyword_master.json
python3 tools/04_content_analyzer.py       # H-tag + entity → .tmp/content_structure.json
python3 tools/05_jsonld_generator.py       # 7 schema.org nodes → output/
python3 tools/06_xlsx_builder.py           # 4 keyword sheets → output/
python3 tools/07_content_brief_generator.py # 11-section brief + copy → output/
python3 tools/08_operational_report.py     # Technical SEO + Forecast → output/
python3 tools/09_reflection_gate.py        # final gate: score >= 90/100, exit 0=PASS
```

Required inputs in `input/`: `gsc_export.csv`, `ahrefs_keywords.csv`, `ahrefs_content_gap.csv`. Tool `00_demo_data_generator.py` generates demo data for testing.

## Non-negotiable rules

- **Zero invented prices** — only from ARERA XML/CSV or user files
- **Reflection Gate mandatory** — score < 90 = no delivery
- **JSON-LD verbatim** — Section 9 of the handoff must be copied exactly, no modifications
- **Frontend**: invoke skill `/frontend-design` BEFORE any HTML output

## Key files

| File | Role |
|---|---|
| `SPEC.md` | Master spec (7 phases, 9 tools, validation) |
| `FRONTEND_DESIGN_HANDOFF.md` | SEO→Frontend handoff (12 sections: brand, copy, prices, JSON-LD) |
| `output/AGENT_HANDOFF.md` | Handoff to next agent |
| `output/JSONLD_IMPLEMENTATION_GUIDE.md` | WP deploy guide (vanilla + Rank Math + Yoast) |
| `landing-page/plenitude-fixa-time_v1.html` | Current frontend output |

## Dependencies

- Python 3.14+: `xlsxwriter`, `lxml`, `httpx`, `bs4`, `requests`
- Design System CAT: `work/design-system/CLAUDE.md` (mandatory gate for HTML)
