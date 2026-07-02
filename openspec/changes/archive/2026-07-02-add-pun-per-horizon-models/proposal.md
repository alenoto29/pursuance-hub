# Proposal: add-pun-per-horizon-models

## Why

The live pipeline trains a single pooled `QuantileModel` across all 7 horizons, with `horizon` as one feature among many. A pooled tree ensemble may under-fit horizon-specific dynamics (D+1 day-ahead auction behavior differs structurally from D+7 seasonal drift). A walk-forward comparison of the pooled model against a per-horizon router (`PerHorizonModel`: 7 independent `QuantileModel`s, one fit per horizon, same fit/predict contract) can surface whether specializing by horizon improves generalization; adopt only if mean per-horizon daily MAE improves and the publication gate passes on all 7 horizons.

## What Changes

- `lib/model_q.py`: new `PerHorizonModel` class — dispatches rows to one `QuantileModel` per horizon value in `X["horizon"]` at fit time; at predict time routes each row to its horizon's model, falling back to the nearest trained horizon for unseen horizons. Same `fit(X, y, sample_weight=None)` / `predict(X) -> DataFrame[p10,p50,p90]` contract as `QuantileModel`.
- `lib/backtest_v2.py`: `run_walk_forward` gains `per_horizon=False` — when `True`, constructs `PerHorizonModel` instead of `QuantileModel` at each origin.
- Comparison run `scratch/compare_per_horizon.py` (clone of the `compare_*.py` pattern): walk-forward on the SAME matrix/origins, production feature set + hl365 recency + crossfit naive blend, 2 arms (`pooled`, `per_horizon`). **Adoption only if mean per-horizon daily MAE improves AND gate passes all 7 horizons; thresholds never lowered.** No archive write.
- `config.yaml` / `03_train_forecast.py`: wired only if adopted (Step 8 of the task; not part of this scaffold's initial commit).

## Capabilities

### New Capabilities

- `per-horizon-models`: walk-forward comparison protocol for pooled vs per-horizon quantile models, adopted only via the MAE+gate comparison protocol (mirrors `lgbm-hyperparameter-tuning` / `recency-weighted-training` / `naive-blend` adoption gates).

## Impact

- Code: `work/pun-forecast/lib/model_q.py` (new `PerHorizonModel`), `work/pun-forecast/lib/backtest_v2.py` (`per_horizon` param), `work/pun-forecast/tests/test_model_q.py` (3 new tests), `work/pun-forecast/scratch/compare_per_horizon.py` (new), `work/pun-forecast/config.yaml` + `work/pun-forecast/03_train_forecast.py` (only if adopted).
- Data: none (no matrix rebuild — comparison run reads the already-rebuilt `.tmp/matrix.csv`).
- Archive: committed forecasts under `data/forecasts/` immutable; no archive rewrite from the comparison run.
- Budget: compute only (2 walk-forward runs x 52 origins x 3 quantile fits x up to 7 horizon-splits, comparable order to a single tuning arm).
