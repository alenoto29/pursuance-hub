# Tasks: add-pun-entsoe-renewables

## 1. Spike (throwaway)

- [x] 1.1 `scratch/spike_entsoe_a69.py`: fetch A69+A01 IT for a 1-week recent sample; verify psrTypes present (B16/B18/B19), resolution, day-ahead-only coverage (ack for h>=2)
- [x] 1.2 Verify history depth: probe 2022-01 sample; record earliest available date

## 2. Fetch layer

- [x] 2.1 `lib/fetch_entsoe.py`: add `da_wind_solar` to KINDS (A69, A01, in_Domain, ahead_days 2)
- [x] 2.2 Extend `parse_gl_xml` to capture `psr_type` per TimeSeries (None when absent)
- [x] 2.3 New loader `load_res_hourly(cache_dir)` -> DataFrame [entsoe_solar_da, entsoe_wind_da] hourly UTC
- [x] 2.4 Backfill cache 2022→today via `01_fetch_exog.py` (automatic via KINDS loop)

## 3. Feature layer

- [x] 3.1 `lib/matrix.py`: `ENTSOE_RES_COLS`, lag declaration, `_entsoe_features` handles RES cols (h==1 only), builders accept `entsoe_res` input
- [x] 3.2 `02_build_features.py`: load + pass `entsoe_res`; rebuild `.tmp/matrix.csv`
- [x] 3.3 `config.yaml`: `v2.entsoe_res_features: false`
- [x] 3.4 `03_train_forecast.py`: fold `ENTSOE_RES_COLS` into feature set when flag true (train + live origin matrix)

## 4. Tests

- [x] 4.1 Parser psrType extraction (fixture XML with B16/B18/B19)
- [x] 4.2 Loader mapping solar/wind (+ sum of onshore/offshore)
- [x] 4.3 Leakage: RES cols NaN for h>=2; isolation grep still green
- [x] 4.4 Full suite green

## 5. Comparison + verdict

- [x] 5.1 `scratch/compare_entsoe_a69.py`: walk-forward 52 origins, 28 vs 30 features, identical config; verdict JSON in `.tmp/`
- [x] 5.2 Apply verdict: flip flag if adopt, else leave false; document numbers honestly
- [x] 5.3 Commit (English, prefix), no archive rewrite
