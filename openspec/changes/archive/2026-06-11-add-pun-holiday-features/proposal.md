# Proposal: add-pun-holiday-features

## Why

Calendar events dominate the large errors in load/price forecasting (Greykite/LinkedIn, Grubhub lessons): the current calendar block only has `is_holiday`/`is_weekend`, so Italian bridge days ("ponti"), holiday-adjacent days, and the August industrial shutdown are invisible to the model. All are deterministic (lag 0) — zero leakage risk, cheap to test.

## What Changes

- `lib/matrix.py`: new deterministic column group `HOLIDAY_EXT_COLS`, kept OUT of `FEATURE_COLS` behind config flag `v2.holiday_ext_features` (default false):
  - `is_bridge`: weekday (Mon-Fri) that is not itself a holiday, squeezed between a holiday and a weekend (the Italian "ponte", e.g. Mon 2026-06-01 before Tue 2026-06-02 Festa della Repubblica).
  - `days_to_holiday` / `days_from_holiday`: signed distance to nearest holiday, clipped to ±3.
  - `is_august_weeks`: ISO weeks 32-34 (industrial shutdown).
- `02_build_features.py`: no change needed if columns are always built (deterministic, cheap); matrix rebuilt.
- `03_train_forecast.py`: fold `HOLIDAY_EXT_COLS` into the feature set when the flag is true (train + live origin matrix).
- `config.yaml`: `v2.holiday_ext_features: false`.
- Comparison `scratch/compare_holiday.py` (same pattern): walk-forward 52 origins, adopted feature set (incl. any adopted recency weighting) with vs without `HOLIDAY_EXT_COLS`. **Adoption only if mean daily MAE improves AND gate PASS 7/7, thresholds untouched.**
- Tests: known dates (2026-06-01 bridge; 2026-06-02 holiday with days_from/to 0; mid-August week flag; clip at ±3), columns deterministic for any horizon.

## Capabilities

### New Capabilities

- `holiday-extended-features`: deterministic Italian calendar-event features (bridge days, holiday distance, August shutdown weeks) available to v2 training behind a config flag, adopted only via the MAE+gate comparison protocol.

### Modified Capabilities

(none)

## Impact

- Code: `lib/matrix.py`, `03_train_forecast.py`, `config.yaml`, `tests/test_matrix.py`, `scratch/compare_holiday.py`.
- Data: `.tmp/matrix.csv` rebuilt (new columns; existing columns unchanged).
- Archive: immutable, untouched.
- Budget: compute only (~2 walk-forward runs).
