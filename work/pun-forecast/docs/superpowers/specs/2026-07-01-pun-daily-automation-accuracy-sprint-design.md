# PUN forecast — daily automation + accuracy sprint 2 (design)

**Date:** 2026-07-01
**Status:** approved by Alessandro (brainstorming session)
**Goal:** (1) forecast refreshes itself every day without manual /pun-update; (2) lower
per-horizon MAE via three new walk-forward experiments, adopting only what passes the gate.

## Context

Pipeline v2 is mature: LightGBM quantile pooled (horizon as feature) + per-horizon CQR,
walk-forward 52 origins `rolling_3y`, gate vs seasonal-naive. Five experiments already
adopted (ENTSO-E load, ENTSO-E RES, recency hl=365, holiday ext, naive blend D+3/D+7).
Current backtest MAE (origin 2026-06-26): D+1 5.88, D+2 8.53, D+3 9.85 (worst),
D+4 8.78, D+5 9.76, D+6 9.37, D+7 8.74 €/MWh.
Refresh is manual (/pun-update) and was 5 days stale at design time — automation is the
cheapest reliability win. Gas forward D+5-7 already ruled NO-GO (no honest source,
`scratch/spike_gas_forward_NOTES.md`).

## Part 1 — Daily automation (launchd, this laptop only)

### Components

**`scripts/daily_update.sh`** (committed) — deterministic shell replica of the
/pun-update runtime rules:

1. `cd` to repo via path resolved from `BASH_SOURCE` (CWD-independent, jarvis pattern).
2. `git pull --rebase origin main` first (multi-PC sync; abort run on conflict, notify).
3. Run `.venv/bin/python run_all.py`, tee output to log.
4. Parse the final export line
   `OK: dashboard.json — weekly origin <YYYY-MM-DD>, ..., gate PASS|FAIL -> ...`
   → capture `origin` and `verdict`. Missing line = pipeline failure → notify, exit 1.
5. **Gate FAIL** → NO commit/push. Leave working tree dirty (evidence for manual
   inspection), macOS notification via `osascript`, log verdict. Exit 0 (job healthy,
   forecast rejected).
6. **Immutability guard**: `git status --porcelain data/forecasts/` — if an
   already-tracked `*.json` shows as modified, `git restore` it, skip commit, notify.
   Only a brand-new untracked snapshot (or uncommitted same-day re-run) may be committed.
7. **PASS + safe snapshot** → stage only `data/forecasts/` + `dashboard.json`, commit
   `add: pun-forecast <origin> snapshot`, `git pull --rebase origin main`,
   `git push origin main`. Never `--force`.
8. All output appended to `.tmp/daily_update.log` (gitignored, rotate: truncate >1 MB).

**`scripts/install-launchd.sh`** (committed, jarvis install pattern) — generates
`~/Library/LaunchAgents/com.pun-update.plist` with `StartCalendarInterval` 13:30 daily
(GME publishes MGP results ~12:42 CET — running after gives the freshest possible
origin; a morning run would produce yesterday's origin) pointing at `daily_update.sh`,
then `launchctl bootstrap`. Plist itself NOT committed
(machine-specific). Missed run while asleep → launchd fires at next wake; laptop
powered off → skipped (accepted).

### Constraints

- **One machine only** (this laptop). Never install on both laptops: two pushes for the
  same origin with different bytes would violate snapshot immutability.
- Manual `/pun-update` stays valid (idempotent same-day re-run before commit is safe);
  SKILL.md gains a gotcha noting the automation exists.
- No LLM in the loop: happy path is fully deterministic; FAIL paths notify and stop.

### Testing

- Unit: parse function extracted so it can be tested with fixture output lines
  (PASS, FAIL, missing line) — pure bash function tested via a tiny test script, or
  parse in a 10-line Python helper if bash testing gets awkward.
- Integration/verification: run `daily_update.sh` manually once — it must produce and
  push the new origin snapshot (also fixes the current 5-day staleness).

## Part 2 — Accuracy sprint (3 sequential experiments)

Protocol per experiment (repo convention, same as the 5 archived changes): one OpenSpec
change each (`propose → apply → archive`), walk-forward comparison at 52 origins via a
`scratch/compare_*.py` script, adopt only if mean MAE improves AND gate PASS on all 7
horizons. Adopted config becomes the baseline of the next experiment. Rejected arm =
documented in the change + config comment, no code flag left behind.

### Experiment A — LightGBM hyperparameter tuning (`add-pun-lgbm-tuning`)

- `scratch/compare_tuning.py`: 6–8 candidate configs over
  {learning_rate, num_leaves, min_child_samples, feature_fraction, n_estimators},
  hand-picked around the current values (300 / 0.05 / 63 / 40 / no feature_fraction) —
  no automated search, walk-forward is too expensive for grids.
- Adoption target: update `config.yaml v2.lightgbm` with the winning config + comment
  with measured deltas.

### Experiment B — per-horizon models (`add-pun-per-horizon-models`)

- Config flag `v2.per_horizon_models: true` → train 7 separate LightGBM (one per
  horizon) instead of pooled-with-horizon-feature. Runs on the A-tuned baseline.
- Rationale: D+3 is the worst horizon (MAE 9.85); pooled model may blur
  horizon-specific dynamics. Known risk: 7× fewer effective rows per model.
- CQR calibration is already per-horizon — unchanged.

### Experiment C — neighbor day-ahead prices (`add-pun-neighbor-prices`)

- Extend `lib/fetch_entsoe.py`: document type A44 (day-ahead prices) for FR, CH, AT,
  2022→today, cached under `data/raw/entsoe/` like existing ENTSO-E data.
- Features: lagged neighbor prices as-of origin. Same auction/publication cadence as
  the PUN → whatever PUN days are in the information set, the same neighbor days are
  legitimately known. No forward values for target days (leakage-forbidden).
- Config flag `v2.entsoe_price_features`.
- Tests: extend `tests/test_fetch_entsoe.py` for the A44 fetch/parse.

### Success criteria

- Automation: snapshot appears in git each day the laptop is on, with zero manual steps;
  FAIL days produce a notification and no push.
- Sprint: each experiment has a walk-forward comparison table; adopted changes lower
  mean MAE with gate PASS ×7; rejected ones documented. No regression vs the
  2026-06-26 baseline metrics above.

## Execution order

1. Automation (direct implementation, no OpenSpec — small infra) + manual verification run.
2. Experiment A → adopt/reject.
3. Experiment B (on A baseline) → adopt/reject.
4. Experiment C (on B baseline) → adopt/reject.
5. Update PROJECTS.md pun-forecast entry (automation + adopted experiments).

## Out of scope

- MGP-GAS forward D+1-3 features and naive-blend alpha re-tuning (deferred, candidates
  D/E from brainstorm).
- Cloud/scheduled-agent execution.
- Hourly-model improvements (daily p50/p10/p90 is the product).
- Any change to snapshot immutability or gate semantics.
