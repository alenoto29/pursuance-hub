# Tasks: add-pun-lgbm-tuning

## 1. Fresh matrix

- [x] 1.1 Verify `.tmp/matrix.csv` exists and is dated today (rebuild via `02_build_features.py` is idempotent; skipped since Task 4's run already produced today's matrix)

## 2. Comparison script

- [x] 2.1 `scratch/compare_tuning.py`: walk-forward on the SAME matrix/origins, production feature set (entsoe + res + holiday ext) + hl365 recency + crossfit naive blend, 7 arms (baseline + 6 LightGBM hyperparameter variants), verdict JSON `.tmp/backtest_tuning_comparison.json`

## 3. Run + verdict

- [x] 3.1 Run `scratch/compare_tuning.py` (long: 7 arms x 52 origins x 3 quantile fits, ~30-90 min)
- [x] 3.2 Inspect verdict: per-arm gate + mean MAE delta, `adopt` / `best_arm`

## 4. Adopt or reject

- [x] 4.1 If `adopt=True`: set `config.yaml v2.lightgbm` to the winning arm's params with an inline adoption comment (established format); re-run `run_all.py` once to confirm gate PASS end-to-end; do not commit a modified already-committed snapshot (verify only + `git restore` forecast outputs if today's origin is already committed) — N/A, `adopt=False`
- [x] 4.2 If `adopt=False`: leave `config.yaml` untouched, record the verdict numbers in this change doc — see proposal.md § Verdict

## 5. Commit + archive

- [x] 5.1 Commit (English, prefix `update:` if adopted / `docs:` if rejected) with the verdict numbers
- [x] 5.2 Archive the change via `opsx:archive`
