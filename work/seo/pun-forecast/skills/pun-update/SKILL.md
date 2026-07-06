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
- **Gate is reported, not fatal.** `04_export.py` always writes `dashboard.json` and
  prints `gate PASS|FAIL`. A FAIL means the forecast lost to seasonal-naive on ≥1
  horizon — that's a regression you should NOT auto-publish. See Runtime Rule 4.
- **Origin ≠ today.** The origin is derived from the latest available PUN data, which
  can lag the calendar by a day or two. Read the actual origin from the run output /
  git status; never hardcode the date in the commit message.
- **Daily automation exists (this task may already be done).** A launchd job
  `com.pun-update` (installed via `scripts/install-launchd.sh`, one laptop only)
  runs `scripts/daily_update.sh` at 13:30 — same rules as this skill, log in
  `.tmp/daily_update.log`. Before running /pun-update manually, check
  `git log data/forecasts/` — today's origin may already be committed. Manual
  runs stay safe (idempotent same-day re-run). Never install the job on both
  laptops.

## Runtime Rules
1. Always run `.venv/bin/python run_all.py` from `work/seo/pun-forecast/` — no flags.
2. Read the final print: capture the **origin** and the **gate PASS/FAIL** verdict.
3. Confirm `dashboard.json` changed and the snapshot `data/forecasts/<origin>.json`
   is present (new or updated) before touching git.
4. **Gate FAIL → STOP.** Report the failing horizon(s), do NOT commit/push, ask the
   user whether to publish anyway. Gate PASS → proceed to commit.
5. **Immutability guard.** `git status data/forecasts/` — if an *already-tracked*
   `*.json` was MODIFIED (not a brand-new untracked file), STOP and warn: re-running
   would overwrite a committed origin. Only commit when the snapshot is a new file
   (or an uncommitted same-day re-run). New file = safe.
6. On gate PASS + safe snapshot: stage only `data/forecasts/` + `dashboard.json`,
   commit `add: pun-forecast <origin> snapshot`, `git pull --rebase origin main`,
   `git push origin main`. Never `--force`.
7. Never hand-edit `data/forecasts/*.json` or `dashboard.json`.
8. After push, point the user at `dashboard.html` (serve with `python3 -m http.server`).

## Test Prompt
"/pun-update" → runs the pipeline on latest PUN data, reports origin + gate verdict +
per-horizon p50, commits & pushes the snapshot, points at the dashboard.

## Input
- `work/seo/pun-forecast/` — the pipeline (`run_all.py` → `00..04`), `config.yaml`, `.venv`.
- Live data fetched by `00_fetch_pun.py` / `01_fetch_exog.py` (PUN, gas, meteo,
  ENTSO-E). ENTSO-E token in gitignored `docs/superpowers/entsoe.env`.

## Workflow
1. `cd work/seo/pun-forecast`.
2. `.venv/bin/python run_all.py` (if `.venv` missing: `python3 -m venv .venv &&
   .venv/bin/pip install -r requirements.txt` + `brew install libomp`, then retry).
3. Read final output → origin, gate verdict, `n_forecasts` archived.
4. Gate FAIL → STOP, report, ask before committing.
5. `git status --short data/forecasts/ dashboard.json` → apply Runtime Rule 5
   (modified-tracked-file → STOP; new file → safe).
6. Gate PASS + safe: `git add data/forecasts dashboard.json` →
   `git commit -m "add: pun-forecast <origin> snapshot"` →
   `git pull --rebase origin main` → `git push origin main`.
7. Report: origin, gate PASS/FAIL, the 7 daily p50 (D+1..D+7), snapshot path,
   and remind the user to open `dashboard.html`.

## Output
- `work/seo/pun-forecast/data/forecasts/<origin>.json` — immutable dated snapshot.
- `work/seo/pun-forecast/dashboard.json` — regenerated weekly-product payload.
- A pushed commit `add: pun-forecast <origin> snapshot` (gate PASS only).
- A short chat summary (origin, gate, p50 path, dashboard reminder).

## QA Gates
- [ ] Ran via `.venv/bin/python` (not system python).
- [ ] Captured origin + gate verdict from the run output.
- [ ] Gate FAIL → did NOT auto-commit; asked the user.
- [ ] No already-committed forecast file was overwritten with different content.
- [ ] On PASS: snapshot + dashboard.json committed AND pushed (multi-PC sync).
- [ ] User pointed at `dashboard.html`.
