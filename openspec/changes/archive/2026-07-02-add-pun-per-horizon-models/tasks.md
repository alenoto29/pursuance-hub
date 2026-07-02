# Tasks: add-pun-per-horizon-models

## 1. Library: PerHorizonModel + wiring

- [x] 1.1 TDD: `tests/test_model_q.py` — 3 new tests (routing/shapes, unseen-horizon nearest-fallback, sample_weight positional slicing) fail with `ImportError` before implementation
- [x] 1.2 Implement `PerHorizonModel` in `lib/model_q.py` (after `QuantileModel`) — full suite green (76 pre-existing + 3 new = 79)
- [x] 1.3 Wire `run_walk_forward(..., per_horizon=False)` in `lib/backtest_v2.py` — model construction branches `PerHorizonModel` vs `QuantileModel`

## 2. Comparison script

- [x] 2.1 `scratch/compare_per_horizon.py`: walk-forward on the SAME matrix/origins, production feature set (entsoe + res + holiday ext) + hl365 recency + crossfit naive blend, 2 arms (`pooled`, `per_horizon`), verdict JSON `.tmp/backtest_per_horizon_comparison.json`

## 3. Run + verdict

- [x] 3.1 Run `scratch/compare_per_horizon.py` (2 arms x 52 origins x 3 quantile fits; `per_horizon` arm fits up to 7x per origin)
- [x] 3.2 Inspect verdict: per-arm gate + mean MAE delta, `adopt` / `best_arm` — see Verdict section below

## 4. Adopt or reject

- [ ] 4.1 If `adopt=True`: set `config.yaml v2.per_horizon_models: true` with inline adoption comment (established format); wire `03_train_forecast.py` (`use_ph` flag next to the other flags, `model_cls` branch, `per_horizon_models` in `model_info`); re-run `run_all.py` once to confirm gate PASS end-to-end (same snapshot-restore caution as prior adoption tasks) — NOT DONE: adopt=False, see Verdict
- [x] 4.2 If `adopt=False`: leave `config.yaml` / `03_train_forecast.py` untouched, record the verdict numbers in this change doc

## 5. Commit + archive

- [x] 5.1 Commit library + tests + comparison script + openspec scaffold (English, `add:` prefix) — WITHOUT `config.yaml` / `03_train_forecast.py` (unchanged pending Step 3-4)
- [x] 5.2 Archive the change via `opsx:archive` (after the Step 3-4 verdict is recorded)

## Verdict (2026-07-02)

Walk-forward, 52 origins, `.tmp/backtest_per_horizon_comparison.json`:

- `per_horizon` arm: mean MAE delta **+3.97%** vs pooled baseline (worse). Gate PASS on all 7 horizons, but MAE regresses.
- Per-horizon delta breakdown (arm vs baseline MAE): D+1 +9.46%, D+2 +7.45%, D+3 -3.87%, D+4 +0.95%, D+5 +1.13%, D+6 +11.59%, D+7 +1.11%.
- `adopt=false`, `best_arm=null`.
- Cause consistent with the known risk noted in the proposal: 7 independent models each see ~1/7th the effective training rows of the pooled model, offsetting any horizon-specialization gain.
- Decision: pooled `QuantileModel` stays in production. `PerHorizonModel` remains in `lib/model_q.py` as tested library code (already committed, 3 tests green). No `config.yaml` flag added, `03_train_forecast.py` untouched.
