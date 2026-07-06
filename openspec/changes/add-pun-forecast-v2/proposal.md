# Proposal: add-pun-forecast-v2

## Why

pun-forecast v1 forecasts daily PUN 30 days ahead with weak honesty guarantees: no exogenous drivers, a single point forecast, and a backtest that does not reflect how the product is actually consumed. The grill of 2026-06-10 (ADR `vault/decisions/2026-06-10_pun-v2-weekly-product-honest-backtest.md`) locked a different product: a **weekly forecast D+1..D+7, daily with calibrated p10–p90 band**, published only if it beats seasonal-naive on every horizon, with a committed append-only forecast archive as track record. The data spike (2026-06-10, `work/seo/pun-forecast/docs/superpowers/2026-06-10-pun-v2-data-spike.md`) verified all fetches programmatically — GME MGP hourly, GME MGP-GAS, Open-Meteo Previous Runs — removing the main build risk. v2 is now buildable.

## What Changes

The four v2 leaps, plus the supporting schemas and migration:

- **Daily → hourly foundation**: ingest GME MGP hourly XML (positional `Ora` 1-25), build a canonical UTC series (continuous, no gaps/dups, explicit DST tests), compute features in local time Europe/Rome. Daily aggregates derive from the hourly series.
- **Exogenous features (tier 1)**: Italian calendar (`holidays` lib), Open-Meteo forecasts at honest lead time (Previous Runs API for training, Forecast API 16d for production — never observations), MGP-GAS day-ahead price (min lag 2 days). Every feature declares its minimum lag vs the origin (information set). Tier 2 ENTSO-E = placeholder only (token activation pending).
- **Quantile forecast + calibration**: single LightGBM quantile model ×3 (p10/p50/p90) with `hour` + `horizon` (1-7) as features (direct strategy), anti-crossing sort, per-horizon conformal calibration on out-of-sample origin errors. Coverage target 75–85% post-calibration.
- **Honest walk-forward backtest + publication gate**: weekly origins (~52, last year), retrain per origin, expanding window default + rolling-3-year comparison run. Baselines on the same origins: persistence, seasonal-naive-7d, rolling-mean-7d. Gate: beat seasonal-naive daily on ALL horizons 1-7 (MAE ≥15% D+1-2, ≥5-10% D+5-7). Metrics MAE/RMSE/MAPE per horizon, daily and hourly separately.
- **Committed forecast archive**: `data/forecasts/<origin>.json`, append-only, committed to git (deliberate exception to `data/` gitignore — it is the product). Versioned schema (model/config version per file) designed in this change. `04_export` rebuilds the forecast-vs-actual track record into `dashboard.json`.
- **Pipeline restructure** — **BREAKING** for the v1 script layout: `00_fetch_pun` (extended hourly+daily) / `01_fetch_exog` (new) / `02_build_features` / `03_train_forecast` / `04_export`. `model_b.py` (sklearn GBR) dies at cutover; `model_a.py` (Prophet) survives only for the 30-day daily trend. v1 stays green on `main` until merge of `feature/pun-v2`; the 16 v1 tests are migrated explicitly.

Out of scope: public landing page, Monday textual report (Alessandro writes it), 15-minute prices (MGPPrezzi15), ENTSO-E integration (placeholder only), Terna (excluded by ADR).

## Capabilities

### New Capabilities

- `pun-data-ingestion`: programmatic GME download (MGP hourly + MGP-GAS) with required DNN headers, incremental caching of yearly zips, raw-as-is parsing, canonical UTC series construction with DST handling, zip member filtering (skip `MGPPrezzi15.xml`).
- `exog-data-ingestion`: exogenous data fetch — Open-Meteo Previous Runs (training, per-lead `<var>_previous_day1..7`) and Forecast 16d (production) for Milano/Roma/Napoli (temperature, wind, radiation); MGP-GAS day-ahead price (dot decimals, missing-price skip, session→delivery mapping); Italian holidays; per-source caching and known-gap handling (meteo 2023-12-30→2024-01-24, wind/radiation from 2024-01-25).
- `feature-engineering`: training matrix with one row per (origin, target hour, horizon), every feature computed strictly within the origin's information set with declared minimum lags; local-time calendar features; short lags (1/2/7d) unlocked by the direct-horizon strategy.
- `quantile-forecast`: LightGBM quantile ×3 single model with `hour`+`horizon` features, anti-crossing, per-horizon conformal calibration; sklearn GBR fallback only if LightGBM install fails; Prophet retained for 30-day trend output.
- `walk-forward-backtest`: weekly-origin walk-forward with retrain per origin, three fixed baselines on identical origins, per-horizon metrics (daily + hourly), publication gate vs seasonal-naive, expanding vs rolling-3y comparison.
- `forecast-archive`: versioned append-only `data/forecasts/<origin>.json` committed to git; never overwritten; consumed by export to build the forecast-vs-actual track record.
- `forecast-export`: `dashboard.json` + dashboard with weekly product view (D+1..D+7 daily + band), track record section, backtest metrics; relative claims + level anchored to last known week.

### Modified Capabilities

(none — `openspec/specs/` is empty; v1 predates OpenSpec and has no spec to delta)

## Impact

- **Code**: `work/seo/pun-forecast/` — all pipeline scripts renumbered, `lib/` extended (new gas parser, meteo fetcher, UTC canonicalization, quantile model, conformal calibration), `config.yaml` reshaped, `dashboard.html` rewritten for the weekly product. `model_b.py` removed at cutover.
- **Tests**: 16 v1 tests migrated explicitly; new tests for DST (2024-03-31 = 23 rows, 2024-10-27 = 25), UTC continuity, gas parser, information-set lags, calibration coverage, archive schema, gate logic.
- **Dependencies**: + `lightgbm`, `holidays` (project `.venv`, zero budget — all sources free/no key; ENTSO-E token pending, unused in v2).
- **Data/Git**: new committed path `data/forecasts/` (gitignore exception); `data/raw/zips/` + `data/raw/meteo/` stay gitignored.
- **Process**: work on branch `feature/pun-v2`; `main` keeps v1 green until merge.
