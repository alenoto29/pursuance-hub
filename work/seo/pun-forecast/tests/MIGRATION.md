# v1 → v2 test migration (task 9.1-9.2, OpenSpec add-pun-forecast-v2)

16 test v1 inventariati. Decisione per ciascuno: **port** (resta invariato),
**adapt** (riscritto per v2), **retire** (rimosso col modulo v1 — commit renumber 8.1).

| # | Test (file) | Decisione | Ragione | Copertura v2 |
|---|---|---|---|---|
| 1 | `test_parse_returns_hourly_pun_rows` (test_gme_parse) | **port** | `lib/gme_parse.py` condiviso v1/v2: `lib/canonical.py` lo importa | test_canonical (path zip→canonical) |
| 2 | `test_parse_handles_pun_index_element` (test_gme_parse) | **port** | idem | — |
| 3 | `test_parse_skips_rows_without_pun` (test_gme_parse) | **port** | idem | — |
| 4 | `test_parse_skips_rows_missing_data_or_ora` (test_gme_parse) | **port** | idem | — |
| 5 | `test_daily_from_zips_aggregates_hourly_to_daily_mean` (test_ingest) | **retire** | `lib/ingest.daily_from_zips` sostituito da `lib/canonical` (hourly + daily derivato) | test_canonical: daily = mean 24h, continuity, DST |
| 6 | `test_daily_from_zips_empty_dir_returns_empty` (test_ingest) | **retire** | idem | test_canonical |
| 7 | `test_build_features_columns_present` (test_features) | **retire** | feature daily-lag v1 sostituite da matrice direct-horizon | test_matrix: shape + FEATURE_COLS |
| 8 | `test_lag_30_equals_value_30_rows_earlier` (test_features) | **retire** | idem | test_matrix: lag-7@h7 legge origine−7, leakage fixture |
| 9 | `test_no_nan_rows_returned` (test_features) | **retire** | v2 RITIENE righe NaN (LightGBM native NaN) — contratto opposto by design | test_matrix + test_model_q (NaN training) |
| 10 | `test_forecast_a_shape_and_band_order` (test_model_a) | **adapt** | `model_a` (Prophet) resta SOLO trend 30g (design 5.4, no gate/archivio); test già scoped al trend, invariato nel codice | se stesso |
| 11 | `test_forecast_b_returns_horizon_rows` (test_model_b) | **retire** | `model_b` non esiste in v2 (sostituito da LightGBM quantile) | test_model_q |
| 12 | `test_metrics_perfect_prediction_zero_error` (test_backtest) | **retire** | `lib/backtest.metrics` v1 sostituito da `backtest_v2._metrics`/`metrics_by_horizon` | test_backtest_v2 |
| 13 | `test_metrics_known_values` (test_backtest) | **retire** | idem | test_backtest_v2 |
| 14 | `test_run_all_models_output_structure` (test_run_forecast) | **retire** | orchestratore `run_all_models` sostituito da `03_train_forecast` + `QuantileModel` | test_model_q + test_backtest_v2 |
| 15 | `test_write_outputs_creates_xlsx_and_json` (test_export) | **retire** | export xlsx v1 sostituito da archivio JSON + dashboard.json | test_archive (schema, idempotenza, gitignore) |
| 16 | `test_end_to_end_modeling_contract` (test_smoke) | **adapt** | riscritto e2e v2 su fixture sintetica: canonical → matrice → quantile fit → origin forecast → archivio | test_smoke (nuovo) |

## Bilancio

- Port: 4 (gme_parse — modulo condiviso, resta)
- Adapt: 2 (model_a invariato ma scope dichiarato trend-only; smoke riscritto)
- Retire: 10 — rimossi nel commit renumber insieme ai moduli v1
  (`lib/ingest.py`, `lib/features.py`, `lib/model_b.py`, `lib/backtest.py`,
  `lib/run_forecast.py`, `lib/export.py` + script `01_build_features.py`,
  `02_train_forecast.py`, `03_export.py`)
