# report-outreach — model-routing benchmark (PLAN, locked 2026-06-15)

## Goal
Find the best **cost/quality** model combination to run the `report-outreach` skill.
4 scenarios x 6 reports = 24 runs. Alessandro rates each output 1-10 by hand.
HTML dashboard shows per-run cost + publishers + data → pick the winner.

## The 3 model roles (discovery split into fetch + complete)
The skill has 2 model-driven phases today (plan, discovery→candidates.json).
For this benchmark **discovery is split into two model calls** so there are 3 tunable roles:

| role | stage | job | cost |
|---|---|---|---|
| **first** | plan (FASE 1) | docx+topic+angle+report_type → plan.json (topic_core, hooks, expansion) | small |
| **fetch** | discovery-gather | WebSearch/WebFetch → raw journalist list + raw evidence. **Strict JSON schema, temp 0.** | large |
| **complete** | discovery-enrich | judge: on_topic flags, headline match, authority, email hints → final candidates.json | medium |

The split lives in the **orchestration prompts only**. Python tools 01–06 are untouched.

## Scenarios (see run_spec.json)
| scenario | first | fetch | complete |
|---|---|---|---|
| A | opus | haiku | sonnet |
| B | sonnet | haiku | sonnet |
| C | sonnet | haiku | haiku |
| D | sonnet | sonnet | sonnet |

Run order: **A first (all 6 reports)**, then B, C, D.

## Isolation rules (only the 3 model roles vary)
- **03 email + 04 DR are NOT model steps** → run in `--mock` mode (deterministic, zero network, no Hunter/Ahrefs quota). Email-tier accuracy is therefore NOT part of the quality rating.
  - `03 --mock`: synthetic pattern email per person (tier B, confirmed=false).
  - `04 --mock`: DR = deterministic f(domain), so the 01b gate still filters.
- **00 dashboard-fetch** runs **once per report** (live DB read) → frozen fixture reused by all 4 scenarios.
- **07/08 skipped** (no live DB mutation during the benchmark).
- Each run is from scratch: fresh `.tmp/`, no cache, no memory of prior runs.
- Discovery is live web = **non-deterministic**; same scenario+report twice ≠ identical. Accepted; 6 reports/scenario = the sample.

## Per-run pipeline (scenario S × report R → runs/<S>/<R>/)
1. `plan`     subagent (model=S.first)    → plan.json
2. copy frozen 00 fixture                 → .tmp/dashboard_shortlist.json
3. `fetch`    subagent (model=S.fetch)     → .tmp/raw_candidates.json  (strict schema, temp 0)
4. `complete` subagent (model=S.complete)  → .tmp/candidates.json
5. python 01 → 01b → 02 → 03 --mock → 04 --mock → 05 → 06   (no model, no cost)
6. write cost.json = Σ stage tokens × prices.json

## Cost capture
Orchestrator records each subagent id → parse its transcript jsonl usage (input/output/cache tokens)
→ cost via eval/prices.json ($/Mtok per model). Validated on the dry run before the full batch.

## Outputs
- `runs/<S>/<R>/OUTPUT/outreach_*.csv` + `run_log.json` + `plan.json` + `.tmp/candidates.json` + `cost.json`
- `eval/ratings.json` — Alessandro fills `"<S>/<R>": <1-10>`
- `eval/dashboard.html` — per-run table (scenario, models, per-stage+total cost, rows, source mix, journals, QA, rating) + aggregate cost/quality scatter per scenario.

## Validation gate
Dry-run **1 report (finale-champions-league) scenario A** end-to-end → prove split + mocks + cost capture, show Alessandro, then run remaining 5 of scenario A.

## Files
```
eval/
  PLAN.md            this
  run_spec.json      6 reports (docx/topic/angle/type) + 4 scenarios
  prices.json        $/Mtok per model
  prompts/           plan_prompt.md, fetch_prompt.md, complete_prompt.md
  fixtures/<R>/      frozen 00 dashboard_shortlist.json
  orchestrate.py     runs scenario×report
  cost_from_transcript.py
  build_dashboard.py
  ratings.json
  dashboard.html
runs/<S>/<R>/        per-run artifacts
```
