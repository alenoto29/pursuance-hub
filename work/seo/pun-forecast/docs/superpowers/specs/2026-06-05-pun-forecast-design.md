# PUN 30-Day Forecast — Design

**Date**: 2026-06-05
**Status**: Approved (brainstorm), pre-implementation
**Owner**: Alessandro

## Purpose

Forecast the Italian electricity wholesale price (PUN) as a **daily average**, **30 days ahead**, to feed energy-market report content and a standalone dashboard. Inspired by [Energy Consumption Forecasting](https://github.com/tkarim45/Beginner-Data-Science-Projects/tree/main/Energy%20Consumption%20Forecasting), but adapted: that project forecasts hourly *grid load* with recent lags + tree regression; PUN at 30-day horizon is a different (harder) problem and requires methods built for multi-step forecasting.

## Decisions (locked during brainstorm)

| Decision | Choice | Reason |
|---|---|---|
| Target | PUN, daily average (€/MWh) | Highest SEO/report relevance (users search "prezzo energia") |
| Horizon | 30 days ahead | "Where are prices heading" narrative; smooths hourly noise |
| Data source | GME — Esiti MGP (true PUN) | Real national price, not a zonal proxy (ENTSO-E rejected) |
| Models | A (Prophet/SARIMAX) primary + B (GradientBoosting) benchmark | Comparison column matches existing model-evals habit |
| Deliverable | Standalone HTML dashboard + xlsx (all data) | Self-contained, no infra |
| Refresh | Manual (`run_all.py`) | No scheduler in v1 |

## Honest accuracy expectation

PUN is shock-driven (gas price, demand, renewables, imports). Expect **lower accuracy than the reference repo's R²=0.92** (which forecast highly-cyclic grid load with strong short lags). 30-day-ahead price forecasting is inherently hard. Accuracy reported transparently via backtest metrics; the deliverable's value is the trend + uncertainty band, not a tight point forecast.

## Architecture

New project: `work/seo/pun-forecast/`. Numeric-prefix pipeline scripts, `.tmp/` checkpoints, `config.yaml` — per repo convention.

```
work/seo/pun-forecast/
├── config.yaml              # history depth, horizon=30, backtest window, model params, paths
├── run_all.py               # orchestrates 00→03 in order
├── 00_fetch_pun.py          # GME Esiti MGP (XML/Excel) → daily-avg PUN series → data/raw/
├── 01_build_features.py     # calendar + lag_30 + lag_365 + roll_30 → features table
├── 02_train_forecast.py     # fit A + B, backtest, 30-day forecast + metrics → .tmp/
├── 03_export.py             # → pun_forecast_<date>.xlsx + dashboard.json
├── dashboard.html           # standalone, reads dashboard.json
├── data/raw/                # cached GME pulls (gitignored)
└── tests/test_smoke.py
```

### Data flow

```
GME Esiti MGP → raw daily PUN → features → {Model A, Model B} → forecast + metrics
            → dashboard.json + pun_forecast_<date>.xlsx → dashboard.html
```

## Components

### 00_fetch_pun.py
- Pull PUN from GME Esiti MGP (per-day XML or monthly Excel — format TBD-during-build, this is the hard part).
- Aggregate hourly PUN → daily average.
- Cache raw pulls to `data/raw/` (gitignored); incremental — only fetch missing days.
- **Error handling**: missing days / format drift → warn-skip + cache what succeeds; do not crash pipeline.
- Output: `data/raw/pun_daily.csv` (date, pun_eur_mwh).

### 01_build_features.py
- Input: daily PUN series.
- Features: calendar (day-of-week, month, day-of-year, year, is_weekend), `lag_30`, `lag_365`, `roll_30` (30-day rolling mean, forward-shifted to prevent leakage).
- **Key horizon trick (Model B)**: only lags ≥ horizon (lag_30, lag_365) are used — those values are known at forecast time, so no recursion and no error accumulation for 30-day-ahead.
- Output: features table (`.tmp/features.parquet` or csv).

### 02_train_forecast.py
- **Model A (primary)**: Prophet — trend + weekly + yearly seasonality + native uncertainty interval. Fallback SARIMAX (statsmodels) if Prophet install is painful. 30-day forecast with CI.
- **Model B (benchmark)**: GradientBoosting on calendar + lag_30 + lag_365 + roll_30 → direct daily prediction, 30-day-ahead.
- **Backtest**: walk-forward, holdout last ~90 days, predict 30-ahead windows. Metrics per model: RMSE, MAE, MAPE.
- Output to `.tmp/`: forecast_A (with band), forecast_B, metrics.

### 03_export.py
- xlsx (`pun_forecast_<date>.xlsx`) sheets: `raw_daily`, `features`, `forecast_A`, `forecast_B`, `metrics`.
- `dashboard.json`: history series + forecast A + band + forecast B + metrics.

### dashboard.html
- Standalone, reads `dashboard.json` (no server). History line + 30-day forecast A + uncertainty band + B overlay + metrics table.

## Testing

`tests/test_smoke.py` on a cached sample series:
- forecast length == 30
- uncertainty band present and lower ≤ upper
- metrics computed for both models
- `dashboard.json` schema valid

## YAGNI cuts (v1)

- **Gas exogenous regressor** (TTF/PSV): forecasting future gas compounds error → univariate PUN only in v1. Revisit v1.1.
- Scheduled/auto-refresh: manual run only.
- Model C (hybrid SARIMAX+ML residual): not built.

## Open risks

1. **GME fetch is the main build effort** — per-day XML, possible format drift, auth/rate concerns. Biggest unknown.
2. Prophet dependency weight — SARIMAX fallback documented.
3. 30-day price accuracy may be poor — mitigated by transparent backtest reporting + band-focused narrative.
