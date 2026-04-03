# CLAUDE.md — seo-audit

Orchestrator skill + 4 sub-skills for complete SEO audits of landing pages. Fan-out pattern with merge.

## Entry point

`skills/seo-audit/SKILL.md` — orchestrator. Classifies input (Query/URL/CSV/Combo) and coordinates sub-skills.

## Data flow

```
Input (query/URL/CSV)
  ├─→ serp-analyzer    → .tmp/serp_profile.md
  ├─→ page-analyzer    → .tmp/page_profile_{label}.md  (called N times: own + competitor)
  ├─→ data-analyzer    → .tmp/data_report.md
  └─→ [validation gate: all .tmp/ exist and are non-empty]
       └─→ gap-finder  → output/audit_YYYYMMDD_{slug}.md
```

## Sub-skills

| Skill | Input | Output | What it does |
|---|---|---|---|
| `serp-analyzer` | Query | `.tmp/serp_profile.md` | Top 10 SERP, intent, SERP features, entity patterns |
| `page-analyzer` | URL | `.tmp/page_profile_{label}.md` | H-tag tree, word count, schema, CWV, meta tags |
| `data-analyzer` | CSV (GSC+Ahrefs) | `.tmp/data_report.md` | Quick wins, CTR anomalies, cannibalization, content gap |
| `gap-finder` | All .tmp/ | `output/audit_YYYYMMDD_{slug}.md` | Cross-reference → gaps, winning patterns, P0/P1/P2 actions |

## Workflow (7 steps)

1. Classify input → 2. Show plan to user (human gate) → 3. Execute sub-skills in parallel where possible → 4. Validation gate (.tmp/ non-empty) → 5. gap-finder → 6. Reflection gate → 7. Deliver

## Critical gotchas

- **Firecrawl lazy-loading**: may return partial HTML → verify word count
- **CWV API**: no results for new pages → flag, don't block
- **Localized SERP**: always declare country/language
- **Cannibalization**: many false positives → require canonical URL confirmation before flagging
- **Sub-skill silent failure**: ALWAYS validate that .tmp/ is non-empty before proceeding

## Support files

- `data/competitors.md` — default competitor URLs
- `data/output-schemas.md` — expected format for each .tmp/ file
