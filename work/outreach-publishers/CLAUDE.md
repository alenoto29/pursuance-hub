# CLAUDE.md — outreach-publishers

Outreach pipeline for energy journalists: entity DB (838 journalists, 328 publishers, 3 markets) → ranking → personalized emails.

## Structure

```
input/          → 3 source CSVs (IT/ES/FR journalist database)
entities/       → JSON per publisher (IT: 94, ES: 150, FR: 83)
tools/          → normalize_csv.py, scrape_entities.py
dashboard/      → index.html + data.js + planner_results.js + outreach_history.js
references/     → Brief.xlsx, workflow_library.xlsx
skills/         → outreach-planner (populated), 5 scaffolded
```

## Active skill: outreach-planner

`skills/outreach-planner/SKILL.md` — only operational skill. Takes report description → produces:
1. Ranked journalist list (30-100 score, 3 tiers: high/medium/low)
2. Personalized email for each (max 150 words, market language)

**Input**: `dashboard/data.json` (normalized database)
**Output**: `dashboard/planner_results.js` (overwrites) + append to `outreach_history.js` (persistent)

## Python tools

```bash
python3 tools/normalize_csv.py          # 3 CSVs → data.js + data.json
python3 tools/scrape_entities.py        # entity enrichment from author pages
python3 tools/scrape_entities.py --market IT  # single market
python3 tools/scrape_entities.py --dry-run    # preview
```

## Key rules

- **EDITORIAL DESK != journalist**: generic emails → formal tone, no personal references
- **DR=0 != low DR**: missing data, do not automatically exclude
- **Email language**: IT→italiano, ES→español, FR→français (always match market)
- **Already sent reports**: if journalist already received a report on the same topic → reference it in the email
- **Precision > recall**: 20 good contacts > 100 mediocre ones

## Dashboard

`dashboard/index.html` — single-page app vanilla JS, no backend. Loads 3 JS files (data, planner_results, history). Open directly in browser.

## Scaffolded skills (not yet implemented)

orchestrator, scenario-router, lead-finder, lead-qualifier, dashboard-pusher
