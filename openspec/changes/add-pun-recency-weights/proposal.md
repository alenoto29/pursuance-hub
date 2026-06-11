# Proposal: add-pun-recency-weights

## Why

The training window contains the 2022 gas-crisis regime (PUN > 500 €/MWh) which is structurally different from the 2026 market; uniform sample weights let that regime pull the quantile fits away from current dynamics (DoorDash COVID retraining lesson: weight the recent under regime change). A cheap, flag-gated exponential recency weighting may reduce MAE, with priority on the weak horizons D+3..D+7 (9-11 €/MWh).

## What Changes

- `lib/model_q.py`: `QuantileModel.fit(X, y, sample_weight=None)` — pass-through to LightGBM (and sklearn fallback) for all three quantile boosters.
- `lib/backtest_v2.py`: `run_walk_forward` computes per-row exponential weights on the train slice (`w = 0.5 ** (age_days / half_life)`, age = origin − target_date) when a `recency_half_life_days` value is passed; `None` = uniform (today's behavior, bit-identical).
- `03_train_forecast.py`: live final fit uses the same weighting when `v2.recency_half_life_days` is set.
- `config.yaml`: `v2.recency_half_life_days: null` (default off).
- Comparison run `scratch/compare_recency.py` (clone of `compare_entsoe_a69.py`): walk-forward 52 origins, identical matrix/config/features (adopted 30-feature set), three arms — unweighted vs half-life 365 vs half-life 730. **Adoption only if mean per-horizon daily MAE improves AND gate passes all 7 horizons; thresholds never lowered.** Negative result = flag stays null, numbers reported honestly.
- Tests: weight computation (monotone decay, half-life semantics), `fit` pass-through, `None` ≡ current behavior.

## Capabilities

### New Capabilities

- `recency-weighted-training`: model training MAY apply exponential recency sample weights controlled by `v2.recency_half_life_days` (null = uniform), applied identically in walk-forward backtest and live fit, adopted only via the MAE+gate comparison protocol.

### Modified Capabilities

(none — `entsoe-exog-ingestion` untouched)

## Impact

- Code: `lib/model_q.py`, `lib/backtest_v2.py`, `03_train_forecast.py`, `config.yaml`, `tests/test_model_q.py` / `tests/test_backtest_v2.py`, `scratch/compare_recency.py`.
- Data: none (no matrix rebuild — weights are computed at fit time).
- Archive: committed forecasts under `data/forecasts/` immutable; no archive rewrite from the comparison run.
- Budget: compute only (~2× walk-forward runs, ~10-15 min each).
