# Tasks: add-pun-neighbor-prices

## 1. Fetch + parse + loader (TDD)

- [x] 1.1 Failing tests in `tests/test_fetch_entsoe.py`: `parse_publication_xml` (hourly + ack), `load_price_hourly` (PT15M hourly mean), `fetch_price_year_cached` (A44 params, cache hit = zero HTTP)
- [x] 1.2 Implement in `lib/fetch_entsoe.py`: `PRICE_ZONES`, `_parse_market_xml` shared walk, `parse_publication_xml`, `_fetch_price_chunk`, `fetch_price_year_cached`, `load_price_hourly` — tests green

## 2. Matrix features (TDD)

- [x] 2.1 Failing test `tests/test_matrix_neighbor.py`: `NEIGHBOR_PRICE_COLS` declared with min-lag 1; `price_*_lag1d` always points 1 day before the origin; absent zones stay NaN
- [x] 2.2 Implement in `lib/matrix.py`: `NEIGHBOR_PRICE_COLS`, `_neighbor_price_features`, `neighbor_prices=None` threaded through `build_training_matrix`/`build_origin_matrix` — full suite green

## 3. Wiring + data

- [x] 3.1 `01_fetch_exog.py`: A44 fetch loop (warn-skip per zone/year) inside the token-present branch
- [x] 3.2 `02_build_features.py`: `load_price_hourly` + pass `neighbor_prices` into `build_training_matrix`
- [x] 3.3 Backfill A44 cache (FR/CH/AT × 2022-2026) + rebuild `.tmp/matrix.csv`; spot-check price column NaN fractions

## 4. Comparison run + verdict

- [x] 4.1 `scratch/compare_neighbor_prices.py`: baseline vs `neighbor_prices` arm, verdict JSON `.tmp/backtest_neighbor_comparison.json` (script created; run deferred until Experiment B's verdict)
- [x] 4.2 Run the comparison; inspect verdict (mean delta + per-horizon + gate) — see proposal.md § Verdict

## 5. Adopt or reject

- [x] 5.1 If adopt: N/A — `adopt=False`, mean delta +2.50% (worse); `config.yaml` untouched, `03_train_forecast.py` untouched
- [x] 5.2 If reject: code stays (tested, NaN-gated behind `v2.entsoe_price_features` which is never set, defaulting false); verdict numbers recorded in proposal.md § Verdict

## 6. Commit + archive

- [x] 6.1 Commit the setup (fetch/parse/loader + matrix features + wiring + tests + comparison script + OpenSpec change)
- [x] 6.2 Archive the change via `opsx:archive` after the verdict
