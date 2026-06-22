# glm-5.2 eval run — 2026-06-22

All 11 cases in `cases/` run by **glm-5.2:cloud** via an agentic Claude Code session (no harness API call). Outputs saved here for judging by another model.

## Files

Per case:
- `2026-06-22_<case>_glm-5.2.output.md` (or `.output.html` for `comparison-tool-build`) — raw model answer.
- `2026-06-22_<case>_glm-5.2.json` — SCHEMA §2 raw metadata stub. Quality fields are `null` (judge fills).

`run_mode: auto`, `backend: claude-code-session`. Token/cost/latency `UNAVAILABLE` (not exposed to the session).

## Cases

| case | family | output |
|---|---|---|
| code-review-bughunt | code-review | .md |
| comparison-tool-build | full-build | .html |
| costanti-arera-extract | report-data | .md (CSV) |
| html-surgical-edit | html-edit | .md (raw HTML) |
| internal-linking-pick | skill-routing | .md |
| outreach-topic-plan | outreach | .md |
| report-analysis-guard | report-data | .md |
| scheda-offerta-copy | seo-content | .md |
| seo-page-audit | seo-audit | .md |
| skill-routing | skill-routing | .md |
| xy-comparison-copy | seo-content | .md |

## Judge next

Run `harness/judge.py` against these `.json` (point it at this dir, or copy into `results/raw/`) with a judge panel to fill `quality`, `quality_breakdown`, `critical_failures`, `judge_scores`. Then `build_dashboard_data.py` to fold into `index.json`.