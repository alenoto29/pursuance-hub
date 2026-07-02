# Proposal: add-pun-neighbor-prices

## Why

The PUN is coupled with neighboring bidding zones via SDAC (single day-ahead coupling): FR/CH/AT day-ahead prices are published together with the Italian price, so any delivery day ≤ origin is inside the origin's information set. Lagged neighbor prices carry cross-border price pressure (imports/exports, scarcity spillover) that the current feature set (load/gen/RES forecasts, gas, meteo, calendar) does not see. Experiment C of the tuning campaign: add leakage-safe lag features and adopt only via the established MAE+gate comparison protocol.

## What Changes

- `lib/fetch_entsoe.py`: A44 (day-ahead price) fetch for `PRICE_ZONES` FR/CH/AT — `parse_publication_xml` (Publication_MarketDocument, `<price.amount>`; shared walk `_parse_market_xml` with `parse_gl_xml`), `fetch_price_year_cached` (same cache discipline as `fetch_year_cached`: immutable past years, self-describing partial current year, quarterly chunks), `load_price_hourly` (hourly DataFrame `price_fr/ch/at`, PT15M aggregated to hourly mean).
- `lib/matrix.py`: `NEIGHBOR_PRICE_COLS` = `price_{fr,ch,at}_lag1d` (same hour of day origin−1, mirrors `pun_lag_1d`) + `price_{fr,ch,at}_dmean_lag1` (daily mean of origin−1, mirrors `pun_dmean_lag1`), all `FEATURE_MIN_LAG_DAYS = 1`. Kept OUT of `FEATURE_COLS`; `build_training_matrix`/`build_origin_matrix` gain `neighbor_prices=None`.
- `01_fetch_exog.py` / `02_build_features.py`: wire the A44 fetch (warn-skip per zone/year) and pass the loaded prices into the matrix build.
- `scratch/compare_neighbor_prices.py`: walk-forward comparison (baseline vs `neighbor_prices` arm), verdict JSON `.tmp/backtest_neighbor_comparison.json`. **Adoption only if mean per-horizon daily MAE improves AND gate passes all 7 horizons; thresholds never lowered.** No archive write.
- `config.yaml` `v2.entsoe_price_features` + `03_train_forecast.py` wiring — only if adopted (comparison runs after Experiment B's verdict).

## Capabilities

### New Capabilities

- `neighbor-price-features`: leakage-safe FR/CH/AT day-ahead price lag features for the PUN quantile models, adopted only via the walk-forward MAE+gate comparison protocol (mirrors `entsoe-exog` / `entsoe-renewables` adoption gates).

## Impact

- Code: `work/pun-forecast/lib/fetch_entsoe.py`, `work/pun-forecast/lib/matrix.py`, `work/pun-forecast/01_fetch_exog.py`, `work/pun-forecast/02_build_features.py`, `work/pun-forecast/tests/` (extend + new), `work/pun-forecast/scratch/compare_neighbor_prices.py` (new); `config.yaml` + `03_train_forecast.py` only if adopted.
- Data: new cache files `data/raw/entsoe/price_<zone>_<year>.json` (gitignored like the rest of `data/raw/`); `.tmp/matrix.csv` rebuilt with 6 new columns.
- Archive: committed forecasts under `data/forecasts/` immutable; no archive write from the comparison run.
- Budget: one-time A44 backfill ~60 API calls (3 zones × 5 years × quarterly chunks, 1s throttle); comparison run compute only.

## Verdict (2026-07-02)

**REJECT — not adopted.** Walk-forward comparison (52 origins, `work/pun-forecast/.tmp/backtest_neighbor_comparison.json`): `adopt=false`. The `neighbor_prices` arm (baseline 34 features + 6 price features `price_{fr,ch,at}_{lag1d,dmean_lag1}`) has mean per-horizon daily MAE delta **+2.50%** vs baseline — worse, even though the gate PASSes all 7 horizons:

| Horizon | MAE delta vs baseline |
|---|---|
| D+1 | +8.28% |
| D+2 | +7.29% |
| D+3 | +0.29% |
| D+4 | -2.30% |
| D+5 | -0.95% |
| D+6 | +5.98% |
| D+7 | -1.08% |
| **Mean** | **+2.50%** |

Interpretation: FR/CH/AT day-ahead prices are highly collinear with the existing PUN lag features (SDAC coupling means neighbor prices move with `pun_lag_1d`/`pun_dmean_lag1`) — the arm adds variance without new signal, worst at short horizons (D+1/D+2/D+6).

Decision: NOT adopted. Fetch/parse/matrix code stays (tested, features NaN-gated behind `v2.entsoe_price_features` which is never set, defaulting false); `config.yaml` gets no flag; `03_train_forecast.py` untouched.
