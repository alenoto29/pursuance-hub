# Tasks: add-pun-holiday-features

## 1. Feature layer

- [x] 1.1 `lib/matrix.py`: `HOLIDAY_EXT_COLS`, helper `_holiday_ext(dates, hol)` (daily table, bridge rule, ±3 clip, ISO weeks 32-34), wired into `_frame_for_horizon`, lag declarations 0
- [x] 1.2 Rebuild `.tmp/matrix.csv` via `02_build_features.py`

## 2. Training wiring + config

- [x] 2.1 `config.yaml`: `v2.holiday_ext_features: false`
- [x] 2.2 `03_train_forecast.py`: fold `HOLIDAY_EXT_COLS` into feature set when flag true; record in `model_info`

## 3. Tests

- [x] 3.1 Known dates: 2026-06-01 bridge, 2026-06-02 holiday (0/0 distance), clip ±3, mid-August flag
- [x] 3.2 Full suite green

## 4. Comparison + verdict

- [x] 4.1 `scratch/compare_holiday.py`: 2 arms (without/with HOLIDAY_EXT_COLS), adopted config (incl. recency outcome), verdict JSON `.tmp/backtest_holiday_comparison.json`
- [x] 4.2 Apply verdict: flip flag only if mean MAE delta < 0 AND gate PASS 7/7
- [x] 4.3 Commit with numbers; archive change
