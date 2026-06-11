# Tasks: add-pun-recency-weights

## 1. Model + helper

- [x] 1.1 `lib/model_q.py`: `QuantileModel.fit(X, y, sample_weight=None)` pass-through (LightGBM + sklearn fallback)
- [x] 1.2 `lib/backtest_v2.py`: helper `recency_weights(target_date, origin, half_life)`; `run_walk_forward(..., recency_half_life_days=None)` computes weights on the train slice

## 2. Live fit + config

- [x] 2.1 `03_train_forecast.py`: read `v2.recency_half_life_days`, pass to walk-forward and to the final fit via the shared helper; record in `model_info`
- [x] 2.2 `config.yaml`: `v2.recency_half_life_days: null`

## 3. Tests

- [x] 3.1 Weight semantics: age 0 → 1.0, age = half_life → 0.5, monotone decay, future age clipped
- [x] 3.2 `fit` pass-through: weighted vs unweighted fits differ; `sample_weight=None` ≡ current behavior
- [x] 3.3 Full suite green

## 4. Comparison + verdict

- [x] 4.1 `scratch/compare_recency.py`: 3 arms (off / 365 / 730), identical matrix + origins + 30-feature set, verdict JSON `.tmp/backtest_recency_comparison.json`
- [x] 4.2 Apply verdict: set config value only if best arm mean MAE delta < 0 AND gate PASS 7/7; else leave null
- [x] 4.3 Commit (English, prefix) with numbers; archive change
