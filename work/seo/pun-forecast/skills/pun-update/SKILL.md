---
name: pun-update
description: Run the full PUN v2 forecast pipeline (fetch → exog → features → train → export), refresh dashboard.json, then auto-commit + push the dated snapshot. Daily refresh wrapper. Trigger: /pun-update, "aggiorna il pun", "update pun forecast", "pun daily".
---

# pun-update

## Intent
One command, daily: re-run `work/seo/pun-forecast/run_all.py` end-to-end, refresh the
dashboard, and commit + push the new immutable forecast snapshot for multi-PC sync.
Thin orchestration wrapper — all forecasting logic lives in the numbered Python steps.

## Gotchas
- **Use the venv.** Deps (LightGBM, etc.) live in `.venv`; system python lacks them.
  Run `.venv/bin/python run_all.py`, NOT bare `python3`. `run_all.py` calls
  `sys.executable`, so the interpreter you launch is the one every step uses.
- **libomp required.** LightGBM needs `brew install libomp`. If the run dies with a
  `libomp`/`liblightgbm` load error, relay it and tell the user to `brew install libomp`
  — do NOT retry the pipeline blindly.
- **Snapshots are immutable post-commit.** Files are named by forecast *origin*
  (`data/forecasts/<origin>.json`), NOT "today". Same-day re-run before commit
  overwrites the uncommitted origin (idempotent, fine). Re-running after that origin
  was already committed, with different output, would MODIFY committed history — a
  violation. See Runtime Rule 5.
- **Three verdicts, never conflated.** `drift` grades the model on the 52-origin
  backtest (monitoring — a FAIL means investigate, it does NOT withhold today's
  forecast). `status` grades *this* forecast's live D+1 information set
  (`champion` = complete, `degraded` = a source was missing at the cutoff).
  Release — whether new code replaces the champion — is a human decision taken
  against the backtest, not something the daily run performs. Withholding the
  forecasts the model finds hard is how a track record becomes a highlight reel.
- **The cutoff is 18:30, and it is load-bearing.** ENTSO-E only guarantees the
  D+1 generation (A71) and wind/solar (A69) documents by 18:00 Brussels. Run
  earlier and those features are NaN in production while the backtest replays
  them from history — training-serving skew. An early run is not forbidden; it
  is honestly labelled `degraded`.
- **Never COMMIT a pre-cutoff forecast.** One immutable snapshot per origin: the
  first commit wins, so a morning run would lock the day as `degraded` and get
  the evening's champion forecast rejected by the immutability guard. Run the
  pipeline as often as you like before 18:30 — read the numbers, publish
  nothing. `scripts/daily_update.sh` enforces this itself (`PUN_CUTOFF_HOUR`);
  when running /pun-update by hand, it is on you. See Runtime Rule 4.
- **Origin ≠ today.** The origin is derived from the latest available PUN data, which
  can lag the calendar by a day or two. Read the actual origin from the run output /
  git status; never hardcode the date in the commit message.
- **Daily automation exists (this task may already be done).** A launchd job
  `com.pun-update` (installed via `scripts/install-launchd.sh`, one laptop only)
  runs `scripts/daily_update.sh` at **18:30** from a dedicated production
  worktree (`~/pun-forecast-prod`, branch `pun-prod`) — never from your working
  checkout. Log in that worktree's `.tmp/daily_update.log`. Before running
  /pun-update manually, check `git log data/forecasts/` — today's origin may
  already be committed. Manual runs stay safe (idempotent same-day re-run).
  Never install the job on both laptops.

## Runtime Rules
1. Always run `.venv/bin/python run_all.py` from `work/seo/pun-forecast/` — no flags.
2. Read the final print: capture the **origin**, the **status** and the **drift**
   verdict (`OK: forecast origin=… status=… drift=…`).
3. Confirm the snapshot `data/forecasts/<origin>.json` is present (new or updated)
   before touching git. `dashboard.json` is gitignored — regenerated, never staged.
4. **Publish every forecast produced at the cutoff — and only those.** Before
   18:30 Europe/Rome: report the numbers, commit nothing. At/after the cutoff:
   drift FAIL → report the failing horizon(s), say the backtest needs
   investigation, publish anyway; status `degraded` → report which sources were
   missing, publish anyway (the snapshot records them).
5. **Immutability guard.** `git status data/forecasts/` — if an *already-tracked*
   `*.json` was MODIFIED (not a brand-new untracked file), STOP and warn: re-running
   would overwrite a committed origin. Only commit when the snapshot is a new file
   (or an uncommitted same-day re-run). New file = safe.
6. On a safe snapshot: stage only `data/forecasts/`, commit
   `add: pun-forecast <origin> snapshot (<status>)`, `git pull --rebase origin main`,
   `git push origin main`. Never `--force`. A push failure is not a forecast
   failure: keep the commit, retry next run.
7. Never hand-edit `data/forecasts/*.json` or `dashboard.json`.
8. After push, point the user at `dashboard.html` (serve with `python3 -m http.server`).

## Test Prompt
"/pun-update" → runs the pipeline on latest PUN data, reports origin + status +
drift verdict + per-horizon p50, commits & pushes the snapshot, points at the dashboard.

## Input
- `work/seo/pun-forecast/` — the pipeline (`run_all.py` → `00..04`), `config.yaml`, `.venv`.
- Live data fetched by `00_fetch_pun.py` / `01_fetch_exog.py` (PUN, gas, meteo,
  ENTSO-E). ENTSO-E token in gitignored `docs/superpowers/entsoe.env`.

## Workflow
1. `cd work/seo/pun-forecast`.
2. `.venv/bin/python run_all.py` (if `.venv` missing: `python3 -m venv .venv &&
   .venv/bin/pip install -r requirements.txt` + `brew install libomp`, then retry).
3. Read final output → origin, status, drift verdict, `n_forecasts` archived.
4. drift FAIL or status degraded → report it; publish regardless.
5. `git status --short data/forecasts/` → apply Runtime Rule 5
   (modified-tracked-file → STOP; new file → safe).
6. Safe snapshot: `git add data/forecasts` →
   `git commit -m "add: pun-forecast <origin> snapshot (<status>)"` →
   `git pull --rebase origin main` → `git push origin main`.
7. Report: origin, status, drift, the 7 daily p50 (D+1..D+7), snapshot path,
   and remind the user to open `dashboard.html`.

## Output
- `work/seo/pun-forecast/data/forecasts/<origin>.json` — immutable dated snapshot
  (schema 2: carries `status`, `data_quality`, `drift`).
- `work/seo/pun-forecast/dashboard.json` — regenerated payload, gitignored.
- A pushed commit `add: pun-forecast <origin> snapshot (<status>)`.
- A short chat summary (origin, status, drift, p50 path, dashboard reminder).

## QA Gates
- [ ] Ran via `.venv/bin/python` (not system python).
- [ ] Captured origin + status + drift verdict from the run output.
- [ ] Every forecast produced at the cutoff was archived — none withheld.
- [ ] No already-committed forecast file was overwritten with different content.
- [ ] Snapshot committed AND pushed (multi-PC sync); `dashboard.json` NOT staged.
- [ ] User pointed at `dashboard.html`.
