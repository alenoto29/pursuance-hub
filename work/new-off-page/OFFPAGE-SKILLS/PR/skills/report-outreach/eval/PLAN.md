# report-outreach — optimized-discovery eval (PLAN, updated 2026-06-16)

> Aggiornato per `optimize-report-outreach-discovery`. Il vecchio benchmark a 4 scenari
> (A/B/C/D, fetch in-contesto) resta in `runs/A..D/` come riferimento storico + **golden**.

## Goal
Provare che la discovery ottimizzata (fetch fuori-contesto, 00c_harvest.py) tiene la
quality bar a costo modello ~0, e scegliere il **judge model** (Sonnet vs Haiku).
2 scenari × 6 report = **12 run**. Alessandro rate ogni output 1-10 a mano + critiche (D10).
Dashboard: per-run cost/stage + **overlap@25 vs golden A** + source mix → pick del judge.

## I 3 ruoli modello (il fetch in-contesto è SPARITO)
Il fetch+estrazione è uscito dal contesto del modello (00c_harvest.py, Python, $0). Restano:

| role | stage | job | cost |
|---|---|---|---|
| **first** | plan (FASE 1) | docx+topic+angle+report_type → plan.json | small |
| **discovery** | URLs-only | WebSearch (NO WebFetch, allowlist `[WebSearch,Write]`) → `.tmp/urls.json` | small |
| _(harvest)_ | 00c_harvest.py | crawl4ai: urls.json → raw_candidates.json, out-of-context | **$0 modello** |
| **complete** | judge | on_topic/headline/authority/dedup su JSON compatto → candidates.json | medium |

`first`+`discovery` fissi a **Sonnet** per isolare la variabile judge. Tool Python 01–06 invariati.

## Scenari (see run_spec.json)
| scenario | first | discovery | complete (JUDGE) |
|---|---|---|---|
| **S** | sonnet | sonnet | **sonnet** (floor sicuro, D7) |
| **H** | sonnet | sonnet | **haiku** (5× più economico) |

Run order: **S first (tutti i 6 report)**, poi H. Golden = scenario **A** esistente (`golden_scenario` in run_spec).

## Isolation rules
- **03 email + 04 DR** → `--mock` (deterministico, zero rete, no quota Hunter/Ahrefs). Email accuracy NON è nel rating.
- **00 dashboard-fetch** 1× per report (live DB) → fixture congelata riusata dai 2 scenari.
- **07/08 skipped** (no mutazione DB durante l'eval).
- Ogni run from scratch: `.tmp/` fresco. La cache crawl4ai (`.crawl_cache/`, disco, $0 modello) PUÒ persistere tra run — è puro locale, non tocca i token modello né la non-determinismo del WebSearch.
- Discovery = WebSearch live = **non-deterministico**; stesso scenario+report 2× ≠ identico. Accettato (la bar è overlap@0,8 + review umana, non byte-identical).

## Per-run pipeline (scenario S × report R → runs/<S>/<R>/)
1. `python3 eval/make_prompts.py --scenario S --slug R`        → .prompts/{plan,discovery,complete}.txt
2. `plan`     subagent (model=S.first)                          → PLAN/R_plan.json
3. copy frozen 00 fixture                                       → .tmp/dashboard_shortlist.json
4. `discovery` subagent **tools=[WebSearch, Write]** (no WebFetch) → .tmp/urls.json
5. `python3 tools/00c_harvest.py --run-dir runs/S/R`            → .tmp/raw_candidates.json  ($0)
6. `complete` subagent (model=S.complete)                       → .tmp/candidates.json
7. python 01 → 01b → 02 → 03 --mock → 04 --mock → 05 → 06       (no model, no cost)
8. `python3 eval/record_cost.py --run-dir runs/S/R --scenario S --plan-agent <id> --discovery-agent <id> --complete-agent <id>`
   → cost.json (Σ stage tokens × prices.json, overlap@25 vs golden A, cost_ceiling_ok ≤ $0,50)

## Cost capture
record_cost.py prende gli agent id dei 3 subagent (plan/discovery/complete) → cost_from_transcript.py
parsa la jsonl usage → cost via prices.json. harvest = $0 (Python). Validare sul primo run (S × finale-champions-league) prima del batch.

## Outputs
- `runs/<S>/<R>/OUTPUT/outreach_*.csv` + `run_log.json` + `plan.json` + `.tmp/candidates.json` + `cost.json`
- `eval/ratings.json` — Alessandro fills `"<S>/<R>": <1-10>`
- `eval/dashboard.html` — per-run table (judge model, per-stage+total cost, **overlap@25**, rows, source mix, QA, rating) + cost/quality scatter + avg overlap per scenario.

## Quality bar (gate pre-deploy, D8)
Per ogni report: QA `06` PASS + **overlap@25 ≥ 0,8** vs golden A + rating ≥ (rating A − 0,5) + costo ≤ $0,50/report.

## Validation gate
Dry-run **1 report (finale-champions-league) scenario S** end-to-end → prova guard discovery + harvester + mocks + cost capture + overlap@25, show Alessandro, poi i restanti 5 di S, poi tutto H.

## Files
```
eval/
  PLAN.md            this
  run_spec.json      6 reports + 2 scenari (S/H) + golden_scenario
  prices.json        $/Mtok per model
  make_prompts.py    rende .prompts/{plan,discovery,complete}.txt per un run
  prompts/           plan.md, discovery.md (URLs-only), complete.md (judge)
  fixtures/<R>/      frozen 00 dashboard_shortlist.json (opzionale)
  record_cost.py     scrive cost.json (stage cost + overlap@25 + ceiling)
  cost_from_transcript.py
  build_dashboard.py
  ratings.json
  dashboard.html
runs/<S>/<R>/        per-run artifacts (S/H nuovi; A..D = storico + golden)
```
