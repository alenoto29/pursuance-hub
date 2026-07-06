# Tasks: add-pun-forecast-v2

## 1. Branch & setup

- [x] 1.1 Create branch `feature/pun-v2` from `main`; verify v1 suite green first (`python3 -m pytest tests/` in `work/seo/pun-forecast/`, 16 tests)
- [x] 1.2 Add `lightgbm` + `holidays` to `requirements.txt`, install in project `.venv`; if LightGBM install fails, record fallback activation (design D1/D5) before proceeding
- [x] 1.3 Add scoped gitignore negation for `data/forecasts/` (keep `data/raw/` ignored); verify with `git status` after touching a dummy file (spec forecast-archive)

## 2. GME fetch layer (00_fetch_pun extended + shared downloader)

- [x] 2.1 Implement shared GME downloader in `lib/` (endpoint + params + ModuleId/TabId per market, hardcoded + 401 → page re-scrape fallback + explicit error) — spec pun-data-ingestion
- [x] 2.2 Extend `00_fetch_pun.py`: yearly-range zips → `data/raw/zips/`, incremental cache, zip member filter (`MGPPrezzi.xml` only, skip `MGPPrezzi15.xml`)
- [x] 2.3 Implement canonical UTC series builder (positional `Ora`, local-midnight recipe) producing hourly series + derived daily mean; keep raw layer verbatim
- [x] 2.4 Tests: DST 2024-03-31 = 23 rows / 2024-10-27 = 25 rows, full-2024 continuity (8784, gaps=0, dups=0), zip filter ignores Prezzi15, 401-fallback unit test (mocked), daily = mean of 24 hourly

## 3. Exogenous fetch layer (01_fetch_exog new)

- [x] 3.1 Implement `lib/fetch_gas.py`: MGP-GAS via shared downloader (ModuleId 12091 / TabId 1869, `Mercato=MGPGAS&Settore=SintesiScambio`), dedicated parser (dot decimals, `.get()` + skip tradeless, `MGP-*` products, `PrezzoMedio` by `DataSessione`) → `data/raw/gas_daily.csv`
- [x] 3.2 Implement `lib/fetch_meteo.py`: Previous Runs API (`<var>_previous_day1..7`, 3 cities, 3 variables, `timezone=UTC`) for training history + Forecast API `forecast_days=16` for production; JSON cache per city/year in `data/raw/meteo/`, incremental
- [x] 3.3 Implement `01_fetch_exog.py` orchestrator with per-source warn-skip (one source down → NaN downstream, run completes)
- [x] 3.4 Tests: gas parser on spike-like fixture (prices present/absent, dot decimals, multi-delivery session), gas lag rule (latest session ≤ t−2, warn on staler), meteo gap range → NaN (2023-12-30→2024-01-24, wind/radiation pre-2024-01-25), warn-skip orchestration, no ENTSO-E request anywhere

## 4. Feature engineering (02_build_features)

- [x] 4.1 Implement training matrix builder: row = (origin, target hour, horizon 1-7), `hour` local + `horizon` features, all features vs information set of origin (design D2)
- [x] 4.2 Implement declared-lag enforcement (PUN ≥1d, gas ≥2d, meteo = lead-h forecast, calendar deterministic) — structural, not by convention; short PUN lags 1/2/7d hourly-aligned
- [x] 4.3 Calendar features in Europe/Rome from UTC series, holidays via `holidays` lib offline; NaN rows retained, target-less rows dropped
- [x] 4.4 Tests: leakage fixture (origin shift changes/NaNs every lag feature), lag-7 at horizon-7 reads origin−7 not target−7, DST boundary rows neither duplicated nor lost, holiday flag deterministic

## 5. Quantile model + calibration (03_train_forecast)

- [x] 5.1 Implement LightGBM quantile ×3 (alpha .1/.5/.9) single-model training with native NaN; sklearn GBR fallback path with median-by-(hour,month) imputation + missing indicators, `model.name` marks degraded mode
- [x] 5.2 Implement anti-crossing sort applied to every output path (forecast, backtest, archive)
- [x] 5.3 Implement per-horizon conformal calibration on origin-grouped out-of-sample errors; coverage measurement per horizon with 75–85% flagging
- [x] 5.4 Keep `model_a.py` (Prophet) wired only to the 30-day daily trend output; no gate/archive participation
- [x] 5.5 Tests: 3 artifacts exactly, NaN training succeeds, crossed quantiles sorted, calibration per-horizon offsets differ, daily product = 7 triplets aggregated from hourly, fallback marks name

## 6. Walk-forward backtest + gate

- [x] 6.1 Implement weekly-origin walk-forward (~52 origins, retrain per origin, train only ≤ origin), expanding default + `train_window: rolling_3y` config flag with side-by-side reporting
- [x] 6.2 Implement the 3 baselines (persistence, seasonal-naive-7d, rolling-mean-7d) on identical (origin, horizon) sets
- [x] 6.3 Implement metrics MAE/RMSE/MAPE per horizon 1-7, daily and hourly separately; hourly day-ahead under diagnostics section
- [x] 6.4 Implement gate evaluation (beat seasonal-naive daily on ALL horizons, ≥15% D+1-2, ≥5-10% D+5-7, thresholds in config) → verdict in backtest output, non-blocking
- [x] 6.5 Tests: origin isolation (no training rows > origin), baseline alignment (same origin set), gate fail-on-one-horizon → overall FAIL + pipeline completes, window flag changes training span

## 7. Archive + export (04_export)

- [x] 7.1 Implement archive writer: `data/forecasts/<origin>.json` schema_version 1 (design D6 fields incl. `code_version` git sha + `config_hash`), idempotent pre-commit overwrite, never touch other origins
- [x] 7.2 Implement track-record builder in export: join all committed archive files (every schema_version) with canonical series, rolling band coverage, duplicate-origin warn + last-committed-wins
- [x] 7.3 Implement `dashboard.json`: weekly product view (triplets + relative % vs week mean + anchor), trend section, metric tables + gate verdict, track record
- [x] 7.4 Rewrite `dashboard.html` for the weekly product (4 sections, standalone render from `dashboard.json` only)
- [x] 7.5 Tests: archive schema validation (7 entries, horizons 1-7, p10≤p50≤p90, no actuals), gitignore exception works, mixed-schema-version read, track record gains actuals without touching archive files

## 8. Pipeline assembly & config

- [x] 8.1 Renumber scripts to final layout (00_fetch_pun / 01_fetch_exog / 02_build_features / 03_train_forecast / 04_export) in ONE commit at end of branch; update `run_all.py`
- [x] 8.2 Reshape `config.yaml`: horizons 1-7, gate thresholds, train_window flag, calibration target, cities/variables, paths (incl. `data/forecasts/`), ENTSO-E commented placeholder
- [x] 8.3 Update `work/seo/pun-forecast` docs pointer + root CLAUDE.md project-table row for the v2 pipeline shape (after merge)

## 9. v1 test migration (explicit, one-by-one)

- [x] 9.1 Inventory the 16 v1 tests; classify each: port as-is / adapt (reason) / retire (reason) — record the table in this file or a `MIGRATION.md` next to tests
- [x] 9.2 Port/adapt: `test_gme_parse` (parser unchanged, extend for hourly path), `test_ingest`, `test_features` (rewrite for v2 matrix), `test_backtest` (rewrite walk-forward), `test_export` (rewrite schema), `test_model_a` (trend-only scope), `test_run_forecast`, `test_smoke` (end-to-end on fixture)
- [x] 9.3 Retire `test_model_b.py` with `model_b.py` removal (merge-prep commit)
- [x] 9.4 Full suite green on branch (migrated + new v2 tests)

## 10. Validation & cutover

- [x] 10.1 Backfill: fetch 2022→today (PUN + gas + meteo training history), build canonical series, verify continuity on every year
- [x] 10.2 Run full walk-forward backtest (expanding + rolling-3y comparison); record gate verdict and coverage in `dashboard.json`; sanity-check D5 choice (expanding vs rolling) against the comparison run
- [x] 10.3 Emit first real forecast at a live origin; commit first `data/forecasts/<origin>.json`
- [x] 10.4 Merge-prep commit: delete `model_b.py` + `test_model_b.py`; merge `feature/pun-v2` → `main`; v1 retired same commit; verify rollback = single merge revert
