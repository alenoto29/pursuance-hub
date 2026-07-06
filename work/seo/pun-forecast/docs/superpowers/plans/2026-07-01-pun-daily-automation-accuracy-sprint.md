# PUN Daily Automation + Accuracy Sprint 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The PUN forecast refreshes and publishes itself every day via launchd, and three walk-forward experiments (LightGBM tuning, per-horizon models, neighbor day-ahead prices) lower per-horizon MAE, each adopted only on gate PASS.

**Architecture:** A deterministic shell script replicates the /pun-update runtime rules (run pipeline → parse gate → commit/push only on PASS + safe snapshot), registered as a macOS launchd job at 13:30. Experiments follow the repo's established pattern: one OpenSpec change each, a `scratch/compare_*.py` walk-forward comparison at 52 origins on the same matrix/origins, adoption = mean MAE improves AND gate PASS on all 7 horizons; each adopted config becomes the next experiment's baseline.

**Tech Stack:** bash + launchd (automation), Python 3 in `work/seo/pun-forecast/.venv` (LightGBM 4.6, pandas, requests), ENTSO-E Transparency API, pytest.

**Spec:** `work/seo/pun-forecast/docs/superpowers/specs/2026-07-01-pun-daily-automation-accuracy-sprint-design.md`

## Global Constraints

- All Python runs use `work/seo/pun-forecast/.venv/bin/python` — system python lacks LightGBM/libomp.
- Snapshots `data/forecasts/<origin>.json` are immutable post-commit; an already-tracked snapshot showing as *modified* must never be committed.
- Gate FAIL → never publish (no commit/push of forecast outputs).
- ENTSO-E token lives in `work/seo/pun-forecast/docs/superpowers/entsoe.env` (key `Entsoen_APIKEY`, gitignored) — never committed, logged, or printed.
- Leakage rule: every feature must be available at the origin by construction; declared min-lags in `lib/matrix.FEATURE_MIN_LAG_DAYS`.
- Comparison runs never write to `data/forecasts/` (no archive writes).
- Adoption criterion (every experiment): mean per-horizon MAE delta < 0 AND gate PASS on all 7 horizons, measured walk-forward at 52 origins on the SAME matrix and origins as the baseline arm re-run in the same script.
- Commit prefixes: `add | update | fix | refactor | remove | docs`.
- launchd automation installed on THIS laptop only (never both — two machines pushing the same origin can violate snapshot immutability).
- Pre-commit hook is NOT active on this machine (`.git/hooks` empty, verified 2026-07-01). Known pre-existing contract-check FAIL (ROUTING.md route 13c → missing `work/seo/team-kit/skills/report-journalist-finder/SKILL.md`) is unrelated; if the `.githooks` gate is ever activated, that failure will block the daily commit — surface to Alessandro, do not silently `--no-verify`.
- Paths below are relative to `work/seo/pun-forecast/` unless they start with `work/seo/`.

---

### Task 1: daily_update.sh — parse functions with shell test

**Files:**
- Create: `work/seo/pun-forecast/scripts/daily_update.sh`
- Test: `work/seo/pun-forecast/scripts/test_daily_update.sh`

**Interfaces:**
- Produces: `parse_origin "<text>"` → `YYYY-MM-DD` or empty; `parse_gate "<text>"` → `PASS`|`FAIL` or empty. Script is source-safe (a `BASH_SOURCE` guard keeps `main` from running when sourced). Task 2 fills in `main`.

The line being parsed is printed by `04_export.py:80`:
`OK: dashboard.json — weekly origin 2026-06-26, 9 archived forecasts, gate PASS -> dashboard.json`

- [ ] **Step 1: Write the failing test**

```bash
#!/bin/bash
# Unit test for the parse functions in daily_update.sh (sourced; the
# BASH_SOURCE guard in daily_update.sh keeps main from running).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/daily_update.sh"

pass_line="OK: dashboard.json — weekly origin 2026-06-26, 9 archived forecasts, gate PASS -> dashboard.json"
fail_line="OK: dashboard.json — weekly origin 2026-07-01, 10 archived forecasts, gate FAIL -> dashboard.json"
multi="$(printf 'walk-forward: 52 origins\n%s\ntrailing noise' "$pass_line")"

t=0; f=0
check() { # desc expected actual
  if [ "$2" = "$3" ]; then t=$((t+1)); else f=$((f+1)); echo "FAIL: $1 (expected '$2', got '$3')"; fi
}
check "origin from PASS line" "2026-06-26" "$(parse_origin "$pass_line")"
check "gate from PASS line"   "PASS"       "$(parse_gate "$pass_line")"
check "origin from FAIL line" "2026-07-01" "$(parse_origin "$fail_line")"
check "gate from FAIL line"   "FAIL"       "$(parse_gate "$fail_line")"
check "origin from multiline" "2026-06-26" "$(parse_origin "$multi")"
check "gate from multiline"   "PASS"       "$(parse_gate "$multi")"
check "missing origin -> empty" "" "$(parse_origin "no export line here")"
check "missing gate -> empty"   "" "$(parse_gate "no export line here")"

echo "$t passed, $f failed"
[ $f -eq 0 ]
```

Save as `scripts/test_daily_update.sh`, `chmod +x scripts/test_daily_update.sh scripts/daily_update.sh` (create an empty `daily_update.sh` so sourcing fails loudly, or skip straight to Step 2's skeleton).

- [ ] **Step 2: Run test to verify it fails**

Run: `bash work/seo/pun-forecast/scripts/test_daily_update.sh`
Expected: FAIL (source error or `parse_origin: command not found`)

- [ ] **Step 3: Write the parse functions + script skeleton**

`scripts/daily_update.sh` (BSD-tool-safe: `grep -Eo`, no GNU sed alternation):

```bash
#!/bin/bash
# Daily PUN forecast refresh — deterministic replica of the /pun-update
# runtime rules (skills/pun-update/SKILL.md). Registered as a launchd job
# by scripts/install-launchd.sh; manual runs are safe (idempotent same-day).
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # .../work/seo/pun-forecast/scripts
PROJ="$(dirname "$HERE")"                              # .../work/seo/pun-forecast
REPO="$(cd "$PROJ/../.." && pwd)"                      # repo root
LOG="$PROJ/.tmp/daily_update.log"

parse_origin() {
  grep -Eo 'weekly origin [0-9]{4}-[0-9]{2}-[0-9]{2}' <<<"$1" | tail -1 | awk '{print $3}'
}
parse_gate() {
  grep -Eo 'gate (PASS|FAIL)' <<<"$1" | tail -1 | awk '{print $2}'
}

main() {
  echo "TODO Task 2"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
```

- [ ] **Step 4: Run test to verify it passes**

Run: `bash work/seo/pun-forecast/scripts/test_daily_update.sh`
Expected: `8 passed, 0 failed`, exit 0

- [ ] **Step 5: Commit**

```bash
git add work/seo/pun-forecast/scripts/daily_update.sh work/seo/pun-forecast/scripts/test_daily_update.sh
git commit -m "add: pun daily_update.sh parse functions + shell test"
```

---

### Task 2: daily_update.sh — full publish logic

**Files:**
- Modify: `work/seo/pun-forecast/scripts/daily_update.sh` (replace the `main` stub)

**Interfaces:**
- Consumes: `parse_origin` / `parse_gate` from Task 1.
- Produces: a script that exits 0 on healthy outcomes (published / gate-FAIL-not-published / nothing new) and 1 on operational failures (pipeline crash, git errors, missing export line). Log at `.tmp/daily_update.log` (gitignored via repo `.tmp/` rule).

Decision table for `main` (mirrors SKILL.md runtime rules 2-6):

| Condition | Action | Exit |
|---|---|---|
| `git pull --rebase --autostash` fails | notify, skip run | 1 |
| `run_all.py` exits non-zero | notify | 1 |
| export line missing | notify | 1 |
| gate FAIL | notify, NO commit, leave tree dirty (evidence) | 0 |
| tracked snapshot modified | `git restore` it, notify, NO commit | 0 |
| no changes under forecasts/ + dashboard.json | log only | 0 |
| new snapshot staged (`--diff-filter=A`) | commit `add: pun-forecast <origin> snapshot`, pull --rebase --autostash, push | 0 |
| only dashboard.json changed (same-origin refresh) | commit `update: pun-forecast dashboard (origin <origin>)`, pull, push | 0 |

- [ ] **Step 1: Replace the `main` stub**

```bash
notify() {
  /usr/bin/osascript -e "display notification \"$1\" with title \"pun-update\"" 2>/dev/null || true
}
log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >>"$LOG"; }

main() {
  mkdir -p "$PROJ/.tmp"
  # rotate: keep the tail when the log passes 1 MB
  if [ -f "$LOG" ] && [ "$(wc -c <"$LOG")" -gt 1048576 ]; then
    tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
  fi
  log "=== run start ==="

  cd "$REPO" || { notify "pun-update: repo missing"; exit 1; }
  if ! git pull --rebase --autostash origin main >>"$LOG" 2>&1; then
    log "git pull failed — run skipped"
    notify "pun-update: git pull failed — run skipped"
    exit 1
  fi

  out="$("$PROJ/.venv/bin/python" "$PROJ/run_all.py" 2>&1)"
  status=$?
  printf '%s\n' "$out" >>"$LOG"
  if [ $status -ne 0 ]; then
    log "pipeline FAILED (exit $status)"
    notify "pun-update: pipeline failed — see .tmp/daily_update.log"
    exit 1
  fi

  origin="$(parse_origin "$out")"
  verdict="$(parse_gate "$out")"
  if [ -z "$origin" ] || [ -z "$verdict" ]; then
    log "export line not found in pipeline output"
    notify "pun-update: export line missing — see log"
    exit 1
  fi
  log "origin=$origin gate=$verdict"

  if [ "$verdict" = "FAIL" ]; then
    log "gate FAIL — forecast NOT published (tree left dirty for inspection)"
    notify "pun-update: gate FAIL origin $origin — NOT published"
    exit 0
  fi

  # Immutability guard: a modified already-tracked snapshot must never be
  # committed (SKILL.md rule 5). New untracked files ('??') are the safe case.
  modified="$(git status --porcelain -- work/seo/pun-forecast/data/forecasts/ | grep -v '^??' || true)"
  if [ -n "$modified" ]; then
    printf '%s\n' "$modified" | awk '{print $2}' | while read -r f; do git restore -- "$f"; done
    log "immutability guard tripped: $modified"
    notify "pun-update: committed snapshot re-generated differently — restored, NOT pushed"
    exit 0
  fi

  if [ -z "$(git status --porcelain -- work/seo/pun-forecast/data/forecasts/ work/seo/pun-forecast/dashboard.json)" ]; then
    log "no changes to publish"
    exit 0
  fi

  git add work/seo/pun-forecast/data/forecasts/ work/seo/pun-forecast/dashboard.json
  new_snapshot="$(git diff --cached --name-only --diff-filter=A -- work/seo/pun-forecast/data/forecasts/)"
  if [ -n "$new_snapshot" ]; then
    msg="add: pun-forecast $origin snapshot"
  else
    msg="update: pun-forecast dashboard (origin $origin)"
  fi
  if ! git commit -m "$msg" >>"$LOG" 2>&1; then
    log "commit failed"
    notify "pun-update: commit failed — see log"
    exit 1
  fi
  if ! git pull --rebase --autostash origin main >>"$LOG" 2>&1 \
     || ! git push origin main >>"$LOG" 2>&1; then
    log "push failed (commit kept locally)"
    notify "pun-update: push failed — commit local only"
    exit 1
  fi
  log "published: $msg"
  notify "pun-update: $origin published (gate $verdict)"
}
```

- [ ] **Step 2: Re-run the parse test (regression)**

Run: `bash work/seo/pun-forecast/scripts/test_daily_update.sh`
Expected: `8 passed, 0 failed` (sourcing still side-effect-free)

- [ ] **Step 3: Dry-verify the git-facing paths without running the pipeline**

Run: `cd /Users/alessandro.noto/pursuance-hub && git status --porcelain -- work/seo/pun-forecast/data/forecasts/`
Expected: empty (clean) — confirms the guard's happy path reads correctly. Full end-to-end verification happens in Task 4 (real run).

- [ ] **Step 4: Commit**

```bash
git add work/seo/pun-forecast/scripts/daily_update.sh
git commit -m "add: pun daily_update.sh publish logic (gate + immutability rules)"
```

---

### Task 3: install-launchd.sh + job registration

**Files:**
- Create: `work/seo/pun-forecast/scripts/install-launchd.sh`

**Interfaces:**
- Consumes: `scripts/daily_update.sh` (absolute path resolved at install time).
- Produces: launchd job `com.pun-update`, daily 13:30 (after GME publishes MGP results ~12:42 CET → freshest origin). Plist at `~/Library/LaunchAgents/com.pun-update.plist`, NOT committed.

- [ ] **Step 1: Write the installer**

```bash
#!/bin/bash
# One-time launchd registration for the daily PUN refresh.
# THIS LAPTOP ONLY — installing on both machines can push conflicting bytes
# for the same origin (snapshot immutability violation).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LABEL="com.pun-update"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"

mkdir -p "$HOME/Library/LaunchAgents"
cat >"$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$HERE/daily_update.sh</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key><integer>13</integer>
    <key>Minute</key><integer>30</integer>
  </dict>
  <key>StandardOutPath</key><string>/tmp/pun-update-launchd.log</string>
  <key>StandardErrorPath</key><string>/tmp/pun-update-launchd.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "OK: $LABEL installed — daily 13:30 (a run missed while asleep fires at next wake; powered off = skipped)"
launchctl print "gui/$(id -u)/$LABEL" | grep -E "state|program" | head -5
```

`chmod +x scripts/install-launchd.sh`

- [ ] **Step 2: Install and verify registration**

Run: `bash work/seo/pun-forecast/scripts/install-launchd.sh`
Expected: `OK: com.pun-update installed ...` + `launchctl print` shows the program path.
Then: `launchctl list | grep pun-update` → row with the label present.

- [ ] **Step 3: Commit**

```bash
git add work/seo/pun-forecast/scripts/install-launchd.sh
git commit -m "add: pun launchd installer (daily 13:30 refresh)"
```

---

### Task 4: End-to-end verification run + SKILL.md gotcha

**Files:**
- Modify: `work/seo/pun-forecast/skills/pun-update/SKILL.md` (Gotchas section)

**Interfaces:**
- Consumes: the installed launchd job from Task 3.

- [ ] **Step 1: Kickstart the job (real run — also fixes the 5-day staleness)**

Run: `launchctl kickstart gui/$(id -u)/com.pun-update`
Then watch: `tail -f work/seo/pun-forecast/.tmp/daily_update.log` until `published:` or a terminal log line appears (pipeline takes minutes: fetches + 52-origin walk-forward).

- [ ] **Step 2: Verify the outcome**

Run: `git log --oneline -2 && git status --porcelain -- work/seo/pun-forecast/`
Expected: a new commit `add: pun-forecast <origin> snapshot` (origin ≈ 2026-07-01/02), pushed (check `git status` says up to date with origin/main), clean tree under `work/seo/pun-forecast/data/`.
If gate FAIL instead: log shows `gate FAIL — forecast NOT published` and NO new commit — that is also a correct outcome for the script; report the regression to Alessandro before proceeding.
If push auth fails under launchd (keychain/ssh-agent not available to the job): report — likely fix is running once from a login shell or switching the remote to an authenticated HTTPS credential; do not bury the error.

- [ ] **Step 3: Add the automation gotcha to SKILL.md**

In `work/seo/pun-forecast/skills/pun-update/SKILL.md`, append to `## Gotchas`:

```markdown
- **Daily automation exists (this task may already be done).** A launchd job
  `com.pun-update` (installed via `scripts/install-launchd.sh`, one laptop only)
  runs `scripts/daily_update.sh` at 13:30 — same rules as this skill, log in
  `.tmp/daily_update.log`. Before running /pun-update manually, check
  `git log data/forecasts/` — today's origin may already be committed. Manual
  runs stay safe (idempotent same-day re-run). Never install the job on both
  laptops.
```

- [ ] **Step 4: Commit + push**

```bash
git add work/seo/pun-forecast/skills/pun-update/SKILL.md
git commit -m "docs: pun-update gotcha — daily launchd automation"
git pull --rebase origin main && git push origin main
```

---

### Task 5: Experiment A — LightGBM hyperparameter tuning

**Files:**
- Create: `work/seo/pun-forecast/scratch/compare_tuning.py`
- Modify (only if adopted): `work/seo/pun-forecast/config.yaml` (`v2.lightgbm`)
- OpenSpec change: `openspec/changes/add-pun-lgbm-tuning/` (thin wrapper: proposal = this task's rationale, tasks = these steps; create with the opsx:propose skill)

**Interfaces:**
- Consumes: `lib/backtest_v2.run_walk_forward(matrix, origins, train_window, params, feature_cols, recency_half_life_days)`, `crossfit_blend(daily_preds, base_df)`, `evaluate(daily, hourly, base, gate_thresholds)`, `lib/model_q.crossfit_calibrated_coverage(daily, cov)`.
- Produces: `.tmp/backtest_tuning_comparison.json` with per-arm metrics + `verdict` block; possibly updated `v2.lightgbm` in config.yaml.

- [ ] **Step 1: Create the OpenSpec change** (opsx:propose, name `add-pun-lgbm-tuning`; proposal = "walk-forward comparison of LightGBM hyperparameter candidates on the production feature set; adopt best arm if mean MAE improves and gate PASS ×7")

- [ ] **Step 2: Ensure a fresh matrix exists**

Run: `cd work/seo/pun-forecast && .venv/bin/python 02_build_features.py`
Expected: `OK: <n> rows ... -> .tmp/matrix.csv` (Task 4's run already produced one; rebuild is idempotent).

- [ ] **Step 3: Write `scratch/compare_tuning.py`**

```python
"""Comparison run (add-pun-lgbm-tuning): walk-forward on the SAME matrix and
origins, production feature set (entsoe + res + holiday ext) + hl365 recency
+ crossfit naive blend, arms = LightGBM hyperparameter candidates around the
adopted defaults. NO archive write.

Output: .tmp/backtest_tuning_comparison.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import yaml

from lib.matrix import (FEATURE_COLS, ENTSOE_COLS, ENTSOE_RES_COLS,
                        HOLIDAY_EXT_COLS)
from lib.backtest_v2 import (run_walk_forward, weekly_origins, baselines_daily,
                             evaluate, crossfit_blend)
from lib.model_q import crossfit_calibrated_coverage

HERE = Path(__file__).parent.parent

cfg = yaml.safe_load((HERE / "config.yaml").read_text())
v2 = cfg["v2"]
matrix = pd.read_csv(HERE / ".tmp/matrix.csv", parse_dates=["ts_utc", "origin_date"])
pun_daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"], dtype={"date": str})

origins = weekly_origins(matrix, n_origins=int(v2["backtest_origins"]))
print(f"{len(origins)} origins, window={v2['train_window']}")

COLS = FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS + HOLIDAY_EXT_COLS
HL = v2["recency_half_life_days"]

BASE = dict(v2["lightgbm"])
ARMS = [
    ("baseline",   BASE),
    ("deep_slow",  {**BASE, "n_estimators": 600, "learning_rate": 0.025}),
    ("leaves_127", {**BASE, "num_leaves": 127, "min_child_samples": 80}),
    ("leaves_31",  {**BASE, "num_leaves": 31, "min_child_samples": 20}),
    ("feat_frac",  {**BASE, "colsample_bytree": 0.8, "subsample": 0.8,
                    "subsample_freq": 1}),
    ("deep_ff",    {**BASE, "n_estimators": 600, "learning_rate": 0.025,
                    "colsample_bytree": 0.8}),
    ("reg_l2",     {**BASE, "reg_lambda": 1.0, "min_child_samples": 60}),
]

out = {}
for label, params in ARMS:
    print(f"--- {label}: {params} ---", flush=True)
    hourly, daily = run_walk_forward(matrix, origins=origins,
                                     train_window=v2["train_window"],
                                     params=params, feature_cols=COLS,
                                     recency_half_life_days=HL)
    base = baselines_daily(pun_daily, sorted(daily["origin"].unique()))
    daily_eval, _ = crossfit_blend(daily, base)   # production eval path
    res = evaluate(daily_eval, hourly, base, gate_thresholds=v2.get("gate_thresholds"))
    cov_df, _ = crossfit_calibrated_coverage(daily_eval, float(v2["target_coverage"]))
    res["coverage_calibrated"] = cov_df.to_dict(orient="records")
    res["params"] = params
    out[label] = res
    g = res["gate"]
    print(f"{label}: gate {'PASS' if g['pass'] else 'FAIL'}")
    for h, d in sorted(g["per_horizon"].items()):
        print(f"  D+{h}: MAE {d['mae_model']:.3f} (impr {d['improvement']*100:.1f}%)")

verdict = {"arms": {}}
for label, _ in ARMS[1:]:
    per_h = {}
    for h in sorted(out["baseline"]["gate"]["per_horizon"]):
        m0 = out["baseline"]["gate"]["per_horizon"][h]["mae_model"]
        m1 = out[label]["gate"]["per_horizon"][h]["mae_model"]
        per_h[h] = {"mae_baseline": m0, "mae_arm": m1,
                    "delta_pct": round((m1 - m0) / m0 * 100, 2)}
    mean_delta = round(sum(v["delta_pct"] for v in per_h.values()) / 7, 2)
    verdict["arms"][label] = {"per_horizon": per_h, "mean_delta_pct": mean_delta,
                              "gate_pass": out[label]["gate"]["pass"]}

adoptable = {k: v for k, v in verdict["arms"].items()
             if v["gate_pass"] and v["mean_delta_pct"] < 0}
best = min(adoptable, key=lambda k: adoptable[k]["mean_delta_pct"]) if adoptable else None
verdict["adopt"] = best is not None
verdict["best_arm"] = best
out["verdict"] = verdict

(HERE / ".tmp/backtest_tuning_comparison.json").write_text(
    json.dumps(out, indent=1, default=str))
print("\nVERDICT:")
for label, v in verdict["arms"].items():
    print(f"  {label}: mean MAE delta {v['mean_delta_pct']:+.2f}% | "
          f"gate {'PASS' if v['gate_pass'] else 'FAIL'}")
print(f"adopt={verdict['adopt']} best_arm={best}")
```

- [ ] **Step 4: Run the comparison** (long: 7 arms × 52 origins × 3 quantile fits — expect 30-90 min)

Run: `cd work/seo/pun-forecast && .venv/bin/python scratch/compare_tuning.py`
Expected: per-arm gate + MAE printout, final `VERDICT` block, JSON written.

- [ ] **Step 5: Adopt or reject**

If `adopt=True`: set `config.yaml v2.lightgbm` to the winning arm's params with an inline comment in the established format, e.g.
`lightgbm: {n_estimators: 600, learning_rate: 0.025, ...}  # adopted 2026-07-0X: walk-forward comparison mean MAE -X.XX% vs 300/0.05/63/40, gate PASS all horizons (add-pun-lgbm-tuning)`.
Then re-run the full pipeline once to confirm gate PASS end-to-end: `.venv/bin/python run_all.py` (do NOT commit a modified already-committed snapshot — if today's origin is already committed, verify only and `git restore` forecast outputs).
If `adopt=False`: leave config untouched, record the verdict numbers in the change doc.

- [ ] **Step 6: Commit + archive the change**

```bash
git add work/seo/pun-forecast/config.yaml work/seo/pun-forecast/scratch/compare_tuning.py openspec/
git commit -m "update: pun lightgbm params from tuning comparison (add-pun-lgbm-tuning)"
```
(or `docs: pun lgbm tuning comparison — no adoption` if rejected). Archive via opsx:archive.

---

### Task 6: Experiment B — per-horizon models

**Files:**
- Modify: `work/seo/pun-forecast/lib/model_q.py` (add `PerHorizonModel`)
- Modify: `work/seo/pun-forecast/lib/backtest_v2.py` (`run_walk_forward` gains `per_horizon=False`)
- Modify: `work/seo/pun-forecast/03_train_forecast.py` (flag wiring, only if adopted — see Step 6)
- Modify (adoption only): `work/seo/pun-forecast/config.yaml` (`v2.per_horizon_models`)
- Test: `work/seo/pun-forecast/tests/test_model_q.py` (new file)
- Create: `work/seo/pun-forecast/scratch/compare_per_horizon.py`
- OpenSpec change: `openspec/changes/add-pun-per-horizon-models/`

**Interfaces:**
- Consumes: `QuantileModel` (fit/predict contract: `fit(X, y, sample_weight=None)`, `predict(X) -> DataFrame[p10,p50,p90]` anti-crossed, index preserved).
- Produces: `PerHorizonModel(params=None, force_fallback=False)` with the SAME fit/predict contract; `X` must contain a `horizon` column. `run_walk_forward(..., per_horizon=True)` uses it.

- [ ] **Step 1: Create the OpenSpec change** (opsx:propose, name `add-pun-per-horizon-models`)

- [ ] **Step 2: Write the failing test** — `tests/test_model_q.py`

```python
import numpy as np
import pandas as pd

from lib.model_q import PerHorizonModel, QCOLS


def _toy(n_per_h=200, horizons=(1, 2, 3)):
    """y depends only on horizon: a pooled model with one leaf per horizon
    can fit it, but the per-horizon router must dispatch rows correctly."""
    rng = np.random.default_rng(7)
    frames = []
    for h in horizons:
        frames.append(pd.DataFrame({
            "horizon": h,
            "hour": rng.integers(0, 24, n_per_h),
            "month": rng.integers(1, 13, n_per_h),
            "y": 100.0 * h + rng.normal(0, 0.1, n_per_h),
        }))
    df = pd.concat(frames, ignore_index=True).sample(frac=1, random_state=7)
    return df.reset_index(drop=True)


def test_per_horizon_routes_and_shapes():
    df = _toy()
    cols = ["horizon", "hour", "month"]
    m = PerHorizonModel(params={"n_estimators": 20, "min_child_samples": 5})
    m.fit(df[cols], df["y"])
    assert sorted(m.models) == [1, 2, 3]

    pred = m.predict(df[cols])
    assert list(pred.columns) == list(QCOLS)
    assert (pred.index == df.index).all()
    # anti-crossing
    assert (pred["p10"] <= pred["p50"]).all() and (pred["p50"] <= pred["p90"]).all()
    # each row's p50 lands near its horizon's constant level
    for h in (1, 2, 3):
        got = pred.loc[df["horizon"] == h, "p50"]
        assert np.allclose(got, 100.0 * h, atol=5.0), f"horizon {h} mis-routed"


def test_per_horizon_unseen_horizon_falls_back_to_nearest():
    df = _toy(horizons=(1, 2))
    cols = ["horizon", "hour", "month"]
    m = PerHorizonModel(params={"n_estimators": 20, "min_child_samples": 5})
    m.fit(df[cols], df["y"])
    x7 = pd.DataFrame({"horizon": [7], "hour": [12], "month": [6]})
    pred = m.predict(x7)  # nearest trained horizon = 2
    assert np.isfinite(pred.iloc[0]["p50"])


def test_per_horizon_sample_weight_positional():
    df = _toy(horizons=(1, 2))
    cols = ["horizon", "hour", "month"]
    w = np.ones(len(df))
    m = PerHorizonModel(params={"n_estimators": 20, "min_child_samples": 5})
    m.fit(df[cols], df["y"], sample_weight=w)  # must not raise on slicing
    assert sorted(m.models) == [1, 2]
```

- [ ] **Step 3: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/test_model_q.py -v`
Expected: FAIL — `ImportError: cannot import name 'PerHorizonModel'`

- [ ] **Step 4: Implement `PerHorizonModel`** in `lib/model_q.py` (after `QuantileModel`)

```python
class PerHorizonModel:
    """Seven independent QuantileModels, one per horizon (experiment
    add-pun-per-horizon-models). Same fit/predict contract as QuantileModel;
    X must contain a 'horizon' column. Unseen horizons at predict time fall
    back to the nearest trained one."""

    def __init__(self, params=None, force_fallback=False):
        self._params = params
        self._force_fallback = force_fallback
        self.models = {}
        self.name = None

    def fit(self, X, y, sample_weight=None):
        hz = X["horizon"].to_numpy()
        sw = None if sample_weight is None else np.asarray(sample_weight)
        for h in np.unique(hz):
            mask = hz == h
            m = QuantileModel(params=self._params, force_fallback=self._force_fallback)
            m.fit(X[mask], y[mask],
                  sample_weight=None if sw is None else sw[mask])
            self.models[int(h)] = m
        self.name = next(iter(self.models.values())).name + "-per-horizon"
        return self

    @property
    def use_lgbm(self):
        return next(iter(self.models.values())).use_lgbm if self.models else HAS_LGBM

    def predict(self, X):
        hz = X["horizon"].to_numpy()
        out = pd.DataFrame(np.nan, index=X.index, columns=list(QCOLS))
        for h in np.unique(hz):
            mask = hz == h
            m = self.models.get(int(h)) or self.models[
                min(self.models, key=lambda k: abs(k - int(h)))]
            out.loc[mask, list(QCOLS)] = m.predict(X[mask]).to_numpy()
        return out
```

- [ ] **Step 5: Run tests to verify they pass, plus the existing suite**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/ -q`
Expected: all pass (61 existing + 3 new).

- [ ] **Step 6: Wire `run_walk_forward` + comparison script**

In `lib/backtest_v2.py`, extend the signature and model construction:

```python
def run_walk_forward(matrix, origins=None, train_window="expanding",
                     params=None, force_fallback=False, feature_cols=None,
                     recency_half_life_days=None, per_horizon=False):
```
and replace the model line inside the loop:
```python
        from lib.model_q import PerHorizonModel
        cls = PerHorizonModel if per_horizon else QuantileModel
        model = cls(params=params, force_fallback=force_fallback)
```
(move the import to the top of the file next to `QuantileModel`).

`scratch/compare_per_horizon.py` — copy `scratch/compare_tuning.py` and change only: docstring (change name `add-pun-per-horizon-models`), output path `.tmp/backtest_per_horizon_comparison.json`, and the ARMS block →

```python
ARMS = [("pooled", False), ("per_horizon", True)]

out = {}
for label, ph in ARMS:
    print(f"--- {label} ---", flush=True)
    hourly, daily = run_walk_forward(matrix, origins=origins,
                                     train_window=v2["train_window"],
                                     params=v2.get("lightgbm"), feature_cols=COLS,
                                     recency_half_life_days=HL, per_horizon=ph)
    ...
```
(the eval/verdict blocks stay identical, with `"pooled"` as the baseline key; `v2.get("lightgbm")` automatically picks up whatever Task 5 adopted).

- [ ] **Step 7: Run the comparison**

Run: `cd work/seo/pun-forecast && .venv/bin/python scratch/compare_per_horizon.py`
Expected: 2 arms × 52 origins, VERDICT block with mean delta + gate for `per_horizon`.

- [ ] **Step 8: Adopt or reject**

If adopt: add to `config.yaml`:
`per_horizon_models: true   # adopted 2026-07-0X: walk-forward mean MAE -X.XX% vs pooled, gate PASS all horizons (add-pun-per-horizon-models)`
and wire `03_train_forecast.py`: read `use_ph = bool(v2.get("per_horizon_models", False))` next to the other flags (line ~57) and build the live model with
```python
    from lib.model_q import PerHorizonModel
    model_cls = PerHorizonModel if use_ph else QuantileModel
    model = model_cls(params=params)
```
(replacing `model = QuantileModel(params=params)` at line ~119), add `"per_horizon_models": use_ph` to `model_info`, then run `.venv/bin/python run_all.py` once to confirm end-to-end gate PASS (same snapshot-restore caution as Task 5 Step 5).
If reject: keep `PerHorizonModel` + the `per_horizon` walk-forward arg (tested library code), do NOT touch 03_train or config; record verdict in the change doc.

- [ ] **Step 9: Commit + archive**

```bash
git add work/seo/pun-forecast/lib/model_q.py work/seo/pun-forecast/lib/backtest_v2.py \
        work/seo/pun-forecast/tests/test_model_q.py work/seo/pun-forecast/scratch/compare_per_horizon.py \
        work/seo/pun-forecast/config.yaml work/seo/pun-forecast/03_train_forecast.py openspec/
git commit -m "add: pun per-horizon quantile models (add-pun-per-horizon-models)"
```
Archive via opsx:archive.

---

### Task 7: Experiment C — neighbor day-ahead prices (FR/CH/AT)

**Files:**
- Modify: `work/seo/pun-forecast/lib/fetch_entsoe.py` (A44 fetch + parse + loader)
- Modify: `work/seo/pun-forecast/lib/matrix.py` (`NEIGHBOR_PRICE_COLS` + feature build)
- Modify: `work/seo/pun-forecast/01_fetch_exog.py`, `02_build_features.py` (wiring)
- Modify (adoption only): `work/seo/pun-forecast/03_train_forecast.py`, `config.yaml`
- Test: `work/seo/pun-forecast/tests/test_fetch_entsoe.py` (extend), `work/seo/pun-forecast/tests/test_matrix_neighbor.py` (new)
- Create: `work/seo/pun-forecast/scratch/compare_neighbor_prices.py`
- OpenSpec change: `openspec/changes/add-pun-neighbor-prices/`

**Interfaces:**
- Consumes: existing cache helpers `_cached_rows(cache_dir, kind)`, `_fetch_chunk` chunking pattern, `load_token`.
- Produces:
  - `PRICE_ZONES = {"fr": "10YFR-RTE------C", "ch": "10YCH-SWISSGRIDZ", "at": "10YAT-APG------L"}`
  - `parse_publication_xml(xml_bytes) -> [{"ts_utc": iso, "value": EUR/MWh}]` (Acknowledgement → `[]`)
  - `fetch_price_year_cached(zone, year, cache_dir, token, today=None, fetch=requests.get) -> Path` (cache files `price_<zone>_<year>.json`, current-year `price_<zone>_<year>.upto-YYYYMMDD.json`, same shape as existing kinds)
  - `load_price_hourly(cache_dir) -> DataFrame` indexed hourly ts_utc, columns `price_fr, price_ch, price_at`
  - `lib/matrix.NEIGHBOR_PRICE_COLS = ["price_fr_lag1d", "price_ch_lag1d", "price_at_lag1d", "price_fr_dmean_lag1", "price_ch_dmean_lag1", "price_at_dmean_lag1"]`
  - `build_training_matrix(..., neighbor_prices=None)` / `build_origin_matrix(..., neighbor_prices=None)`

Leakage rule for these features: neighbor auctions are coupled with the PUN auction (SDAC), so any delivery day ≤ origin is known at origin. `price_*_lag1d` = value at `target_ts − 24·(h+1)h` (same hour of day origin−1, mirrors `pun_lag_1d`); `price_*_dmean_lag1` = daily mean of day origin−1 (mirrors `pun_dmean_lag1`). Both get `FEATURE_MIN_LAG_DAYS = 1`.

- [ ] **Step 1: Create the OpenSpec change** (opsx:propose, name `add-pun-neighbor-prices`)

- [ ] **Step 2: Write failing parse/loader tests** — append to `tests/test_fetch_entsoe.py`

```python
PUB_NS = 'xmlns="urn:iec62325.351:tc57wg16:451-3:publicationdocument:7:3"'

PRICE_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<Publication_MarketDocument {PUB_NS}>
  <TimeSeries>
    <businessType>A62</businessType>
    <Period>
      <timeInterval><start>2024-03-09T23:00Z</start><end>2024-03-10T01:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><price.amount>68.42</price.amount></Point>
      <Point><position>2</position><price.amount>61.07</price.amount></Point>
    </Period>
  </TimeSeries>
</Publication_MarketDocument>""".encode()

PRICE_15M_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<Publication_MarketDocument {PUB_NS}>
  <TimeSeries>
    <businessType>A62</businessType>
    <Period>
      <timeInterval><start>2026-05-26T22:00Z</start><end>2026-05-26T23:00Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><price.amount>10.0</price.amount></Point>
      <Point><position>2</position><price.amount>20.0</price.amount></Point>
      <Point><position>3</position><price.amount>30.0</price.amount></Point>
      <Point><position>4</position><price.amount>40.0</price.amount></Point>
    </Period>
  </TimeSeries>
</Publication_MarketDocument>""".encode()


def test_parse_publication_prices_hourly():
    from lib.fetch_entsoe import parse_publication_xml
    rows = parse_publication_xml(PRICE_XML)
    assert [(r["ts_utc"], r["value"]) for r in rows] == [
        ("2024-03-09T23:00:00Z", 68.42), ("2024-03-10T00:00:00Z", 61.07)]


def test_parse_publication_ack_is_empty():
    from lib.fetch_entsoe import parse_publication_xml
    assert parse_publication_xml(ACK_XML) == []


def test_load_price_hourly_aggregates_15m(tmp_path):
    from lib.fetch_entsoe import parse_publication_xml, load_price_hourly
    rows = parse_publication_xml(PRICE_15M_XML)
    (tmp_path / "price_fr_2026.json").write_text(json.dumps(
        {"fetched_utc": "x", "kind": "price_fr", "year": 2026, "rows": rows}))
    df = load_price_hourly(tmp_path)
    assert list(df.columns) == ["price_fr"]
    assert df["price_fr"].iloc[0] == 25.0  # mean of the 4 quarter values


def test_fetch_price_year_cached_writes_and_reuses(tmp_path):
    from lib.fetch_entsoe import fetch_price_year_cached
    calls = []

    class FakeResp:
        status_code = 200
        content = PRICE_XML
        def raise_for_status(self): pass

    def fake_fetch(url, params=None, timeout=None):
        calls.append(params)
        assert params["documentType"] == "A44"
        assert params["in_Domain"] == params["out_Domain"] == "10YFR-RTE------C"
        return FakeResp()

    p = fetch_price_year_cached("fr", 2023, tmp_path, "tok", 
                                today=dt.date(2026, 7, 1), fetch=fake_fetch)
    assert p.name == "price_fr_2023.json"
    assert len(calls) >= 4  # quarterly chunks
    n = len(calls)
    p2 = fetch_price_year_cached("fr", 2023, tmp_path, "tok",
                                 today=dt.date(2026, 7, 1), fetch=fake_fetch)
    assert p2 == p and len(calls) == n  # cache hit, no new calls
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/test_fetch_entsoe.py -v -k "publication or price"`
Expected: FAIL — `ImportError: cannot import name 'parse_publication_xml'`

- [ ] **Step 4: Implement in `lib/fetch_entsoe.py`**

Add after `KINDS`:

```python
# A44 day-ahead prices for coupled neighbor zones (add-pun-neighbor-prices).
# SDAC coupling: published together with the Italian price -> any delivery
# day <= origin is in the origin's information set.
PRICE_ZONES = {"fr": "10YFR-RTE------C", "ch": "10YCH-SWISSGRIDZ",
               "at": "10YAT-APG------L"}
PRICE_AHEAD_DAYS = 2
```

Generalize the point-value tag: in `parse_gl_xml`'s Point loop, the quantity read is `ln == "quantity"`. Extract the whole TimeSeries/Period/Point walk into a private `_parse_market_xml(xml_bytes, value_tag)` (identical body, `ln == value_tag` where it now says `"quantity"`), then:

```python
def parse_gl_xml(xml_bytes):
    ...existing docstring...
    return _parse_market_xml(xml_bytes, "quantity")


def parse_publication_xml(xml_bytes):
    """Publication_MarketDocument (A44 day-ahead prices) -> hourly/sub-hourly
    rows {"ts_utc", "value", ...}; Acknowledgement -> []. Same walk as
    parse_gl_xml but the point value lives in <price.amount>."""
    return _parse_market_xml(xml_bytes, "price.amount")
```

(P1D handling in the shared walk is harmless for A44 — prices are PT60M/PT15M.)

Add fetch + loader:

```python
def _fetch_price_chunk(token, eic, start, end, fetch=requests.get):
    """One A44 call (throttle + single retry on 429/5xx) -> parsed rows."""
    params = {"securityToken": token, "documentType": "A44",
              "in_Domain": eic, "out_Domain": eic,
              "periodStart": start.strftime("%Y%m%d%H%M"),
              "periodEnd": end.strftime("%Y%m%d%H%M")}
    time.sleep(THROTTLE_S)
    r = fetch(BASE_URL, params=params, timeout=120)
    if r.status_code == 429 or r.status_code >= 500:
        time.sleep(RETRY_WAIT_S)
        r = fetch(BASE_URL, params=params, timeout=120)
    r.raise_for_status()
    return parse_publication_xml(r.content)


def fetch_price_year_cached(zone, year, cache_dir, token, today=None,
                            fetch=requests.get):
    """Cache one JSON per (zone, year), same layout/naming discipline as
    fetch_year_cached (immutable past years, self-describing partial current
    year, quarterly chunks). kind name: price_<zone>."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    today = today or dt.date.today()
    kind = f"price_{zone}"
    eic = PRICE_ZONES[zone]
    if year < today.year:
        path = cache_dir / f"{kind}_{year}.json"
        if path.exists():
            return path
        end = dt.datetime(year + 1, 1, 1)
    else:
        end_d = today + dt.timedelta(days=PRICE_AHEAD_DAYS)
        path = cache_dir / f"{kind}_{year}.upto-{end_d.strftime('%Y%m%d')}.json"
        if path.exists():
            return path
        end = dt.datetime(end_d.year, end_d.month, end_d.day)
    rows = []
    chunk_start = dt.datetime(year, 1, 1)
    while chunk_start < end:
        chunk_end = min(chunk_start + dt.timedelta(days=92), end)
        rows.extend(_fetch_price_chunk(token, eic, chunk_start, chunk_end, fetch=fetch))
        chunk_start = chunk_end
    if year >= today.year:
        for old in cache_dir.glob(f"{kind}_{year}.upto-*.json"):
            old.unlink()
    path.write_text(json.dumps({
        "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "kind": kind, "year": year, "rows": rows}))
    return path


def load_price_hourly(cache_dir):
    """Cached A44 rows -> DataFrame indexed hourly ts_utc with one
    price_<zone> column per zone found (PT15M aggregated to hourly mean)."""
    parts = {}
    for zone in PRICE_ZONES:
        rows = [r for r in _cached_rows(cache_dir, f"price_{zone}") if "ts_utc" in r]
        if not rows:
            continue
        s = pd.Series([r["value"] for r in rows],
                      index=pd.to_datetime([r["ts_utc"] for r in rows], utc=True))
        s = s.groupby(level=0).mean()
        parts[f"price_{zone}"] = s.groupby(s.index.floor("h")).mean()
    if not parts:
        return pd.DataFrame()
    out = pd.DataFrame(parts).sort_index()
    out.index.name = "ts_utc"
    return out
```

(Duplication with `fetch_year_cached` is accepted: its skeleton is welded to `KINDS`; a shared-cache refactor is not worth the churn for one new caller.)

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/test_fetch_entsoe.py -q`
Expected: all pass (old + 4 new).

- [ ] **Step 6: Failing matrix test** — `tests/test_matrix_neighbor.py`

```python
"""NEIGHBOR_PRICE_COLS legality: lag features must equal the neighbor price
of day origin-1 (same hour / daily mean), never anything from the target day."""
import numpy as np
import pandas as pd

from lib.matrix import build_training_matrix, NEIGHBOR_PRICE_COLS, FEATURE_MIN_LAG_DAYS


def _hourly(start, days, base):
    idx = pd.date_range(start, periods=24 * days, freq="h", tz="UTC")
    # value encodes the UTC day number so lags are checkable exactly
    return pd.Series(base + np.repeat(np.arange(days), 24), index=idx)


def test_neighbor_price_cols_declared():
    assert set(NEIGHBOR_PRICE_COLS) == {
        "price_fr_lag1d", "price_ch_lag1d", "price_at_lag1d",
        "price_fr_dmean_lag1", "price_ch_dmean_lag1", "price_at_dmean_lag1"}
    assert all(FEATURE_MIN_LAG_DAYS[c] == 1 for c in NEIGHBOR_PRICE_COLS)


def test_neighbor_lag_is_origin_minus_one():
    days = 20
    pun = _hourly("2024-06-01", days, base=100.0)
    canon = pd.DataFrame({"ts_utc": pun.index, "pun": pun.to_numpy()})
    prices = pd.DataFrame({"price_fr": _hourly("2024-06-01", days, base=0.0)})
    prices.index.name = "ts_utc"

    m = build_training_matrix(canon, neighbor_prices=prices)
    m = m.dropna(subset=["price_fr_lag1d"])
    # encoded value = UTC day number of (origin-1)'s matching hour: the lag
    # must always point 1 day before the origin, i.e. h+1 days before target
    expected_day = (m["origin_date"] - pd.Timestamp("2024-06-01")).dt.days - 1
    # tolerate the 1-day UTC/local offset at day boundaries: check range only
    assert ((m["price_fr_lag1d"] - expected_day).abs() <= 1).all()
    # absent zones stay NaN, never crash
    assert m["price_ch_lag1d"].isna().all()
```

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/test_matrix_neighbor.py -v`
Expected: FAIL — `ImportError: cannot import name 'NEIGHBOR_PRICE_COLS'`

- [ ] **Step 7: Implement matrix features** in `lib/matrix.py`

After `HOLIDAY_EXT_COLS` block:

```python
# Neighbor day-ahead prices (add-pun-neighbor-prices): SDAC-coupled zones,
# any delivery day <= origin is known at origin. Kept OUT of FEATURE_COLS —
# training use behind v2.entsoe_price_features after the MAE comparison.
NEIGHBOR_ZONES = ("fr", "ch", "at")
NEIGHBOR_PRICE_COLS = ([f"price_{z}_lag1d" for z in NEIGHBOR_ZONES]
                       + [f"price_{z}_dmean_lag1" for z in NEIGHBOR_ZONES])
```

In `FEATURE_MIN_LAG_DAYS` add: `**{c: 1 for c in NEIGHBOR_PRICE_COLS},`.

New helper next to `_entsoe_features`:

```python
def _neighbor_price_features(f, ts_index, h, neighbor_prices):
    """price_<z>_lag1d: same hour of day origin-1 (target_ts - (h+1)*24h,
    mirrors pun_lag_1d). price_<z>_dmean_lag1: daily mean of origin-1
    (mirrors pun_dmean_lag1). Zones missing from the cache stay NaN."""
    for z in NEIGHBOR_ZONES:
        col = f"price_{z}"
        if neighbor_prices is None or col not in getattr(neighbor_prices, "columns", []):
            f[f"{col}_lag1d"] = np.nan
            f[f"{col}_dmean_lag1"] = np.nan
            continue
        s = neighbor_prices[col]
        f[f"{col}_lag1d"] = s.reindex(ts_index - pd.Timedelta(hours=24 * (h + 1))).to_numpy()
        loc_dates = pd.to_datetime([t.date() for t in s.index.tz_convert(ROME)])
        dmean = s.groupby(loc_dates).mean()
        f[f"{col}_dmean_lag1"] = dmean.reindex(f["origin_date"] - pd.Timedelta(days=1)).to_numpy()
```

Thread the argument through: `_frame_for_horizon(..., neighbor_prices=None)` calls `_neighbor_price_features(f, ts_index, h, neighbor_prices)` right after `_entsoe_features`; `build_training_matrix(..., neighbor_prices=None)` and `build_origin_matrix(..., neighbor_prices=None)` pass it down.

- [ ] **Step 8: Run tests**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/ -q`
Expected: all pass (including the two new files; the whole suite guards the signature changes).

- [ ] **Step 9: Wire fetch + build steps**

`01_fetch_exog.py` — inside the ENTSO-E `else` branch (token present), after the existing KINDS loop:

```python
        from lib.fetch_entsoe import PRICE_ZONES, fetch_price_year_cached
        for zone in PRICE_ZONES:
            for year in range(start_year, dt.date.today().year + 1):
                try:
                    fetch_price_year_cached(zone, year, entsoe_dir, token)
                except Exception as e:
                    failures.append(f"entsoe price_{zone} {year}: {e}")
                    print(f"WARN: ENTSO-E price fetch failed for {zone} {year} ({e}) — NaN downstream")
        print(f"OK: neighbor price cache in {entsoe_dir}")
```

`02_build_features.py` — import `load_price_hourly`, after the `entsoe_res` block:

```python
    neighbor_prices = load_price_hourly(entsoe_dir) if entsoe_dir.exists() else None
    if neighbor_prices is not None and neighbor_prices.empty:
        neighbor_prices = None
    if neighbor_prices is None:
        print("WARN: no A44 price cache — price_* columns will be NaN")
```
and pass `neighbor_prices=neighbor_prices` to `build_training_matrix`.

Then fetch + rebuild (first A44 fetch is long — 3 zones × 5 years, quarterly chunks, 1s throttle):
Run: `cd work/seo/pun-forecast && .venv/bin/python 01_fetch_exog.py && .venv/bin/python 02_build_features.py`
Expected: `price_fr/ch/at_*.json` files under `data/raw/entsoe/`, matrix rebuilt with the 6 new columns populated (spot-check: `.venv/bin/python -c "import pandas as pd; m=pd.read_csv('.tmp/matrix.csv'); print(m[['price_fr_lag1d','price_ch_lag1d','price_at_lag1d']].notna().mean())"` → non-zero fractions).

- [ ] **Step 10: Comparison script + run**

`scratch/compare_neighbor_prices.py` — copy `scratch/compare_tuning.py`, change: docstring (change name `add-pun-neighbor-prices`), output `.tmp/backtest_neighbor_comparison.json`, import `NEIGHBOR_PRICE_COLS` from `lib.matrix`, and the ARMS block →

```python
ARMS = [("baseline", COLS), ("neighbor_prices", COLS + NEIGHBOR_PRICE_COLS)]

out = {}
for label, cols in ARMS:
    print(f"--- {label} ({len(cols)} features) ---", flush=True)
    hourly, daily = run_walk_forward(matrix, origins=origins,
                                     train_window=v2["train_window"],
                                     params=v2.get("lightgbm"), feature_cols=cols,
                                     recency_half_life_days=HL,
                                     per_horizon=bool(v2.get("per_horizon_models", False)))
    ...
```
(eval/verdict identical, baseline key `"baseline"`; picks up Task 5's params and Task 6's verdict automatically).

Run: `cd work/seo/pun-forecast && .venv/bin/python scratch/compare_neighbor_prices.py`
Expected: VERDICT block with mean delta + per-horizon deltas + gate for `neighbor_prices`.

- [ ] **Step 11: Adopt or reject**

If adopt: `config.yaml` → `entsoe_price_features: true  # adopted 2026-07-0X: walk-forward mean MAE -X.XX%, gate PASS all horizons (add-pun-neighbor-prices)`; wire `03_train_forecast.py`:
- flags block: `use_prices = bool(v2.get("entsoe_price_features", False))`; `feature_cols = feature_cols + NEIGHBOR_PRICE_COLS` when set (import from `lib.matrix`);
- live-origin block (where `entsoe_da/wa/res` load, ~line 128): `neighbor_prices = load_price_hourly(entsoe_dir)` guarded like the others (`None` if empty, WARN if flag on but cache missing), pass `neighbor_prices=neighbor_prices` to `build_origin_matrix`;
- `model_info` gains `"entsoe_price_features": use_prices`.
Then `.venv/bin/python run_all.py` once → gate PASS end-to-end (snapshot-restore caution as before).
If reject: fetch/loader/matrix code stays (tested, features NaN-gated behind the flag defaulting false); record verdict.

- [ ] **Step 12: Commit + archive**

```bash
git add work/seo/pun-forecast/lib/fetch_entsoe.py work/seo/pun-forecast/lib/matrix.py \
        work/seo/pun-forecast/01_fetch_exog.py work/seo/pun-forecast/02_build_features.py \
        work/seo/pun-forecast/03_train_forecast.py work/seo/pun-forecast/config.yaml \
        work/seo/pun-forecast/tests/ work/seo/pun-forecast/scratch/compare_neighbor_prices.py openspec/
git commit -m "add: pun neighbor day-ahead price features FR/CH/AT (add-pun-neighbor-prices)"
```
Archive via opsx:archive.

---

### Task 8: Registry + wrap-up

**Files:**
- Modify: `work/seo/PROJECTS.md` (pun-forecast row)

- [ ] **Step 1: Update the pun-forecast entry** — in the row's parenthetical, change "Refresh giornaliero: slash `/pun-update`" to mention the launchd automation, and append the sprint outcomes to the adopted-experiments list, e.g.:

```
**Refresh giornaliero AUTOMATICO**: launchd `com.pun-update` 13:30 (un solo laptop,
`scripts/install-launchd.sh`; script `scripts/daily_update.sh`, log `.tmp/daily_update.log`);
`/pun-update` resta per run manuali. Sprint accuracy 2026-07: tuning LightGBM <esito>,
per-horizon models <esito>, neighbor prices FR/CH/AT <esito> (spec
docs/superpowers/specs/2026-07-01-pun-daily-automation-accuracy-sprint-design.md).
```
(fill `<esito>` with the measured adopt/reject numbers).

- [ ] **Step 2: Final verification**

Run: `cd work/seo/pun-forecast && .venv/bin/python -m pytest tests/ -q && bash scripts/test_daily_update.sh`
Expected: full suite green + `8 passed, 0 failed`.

- [ ] **Step 3: Commit + push**

```bash
git add work/seo/PROJECTS.md
git commit -m "docs: pun-forecast registry — daily automation + sprint outcomes"
git pull --rebase origin main && git push origin main
```
