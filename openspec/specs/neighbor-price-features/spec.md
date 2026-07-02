# neighbor-price-features Specification

## Purpose
TBD - created by archiving change add-pun-neighbor-prices. Update Purpose after archive.
## Requirements
### Requirement: Leakage-safe neighbor day-ahead price features
The system SHALL build FR/CH/AT day-ahead price features whose information set never exceeds the origin day: `price_<zone>_lag1d` = the neighbor price at `target_ts − 24·(h+1)h` (same hour of day origin−1, mirroring `pun_lag_1d`) and `price_<zone>_dmean_lag1` = the neighbor daily mean of day origin−1 (mirroring `pun_dmean_lag1`), both declared with `FEATURE_MIN_LAG_DAYS = 1`. SDAC coupling justifies the rule: neighbor auctions are published together with the PUN auction, so any delivery day ≤ origin is known at origin.

#### Scenario: Lag always points one day before the origin
- **WHEN** the training matrix is built with a neighbor price series
- **THEN** every non-NaN `price_<zone>_lag1d` value equals the neighbor price of day origin−1 at the matching hour, for every horizon 1-7

#### Scenario: Missing zone degrades to NaN
- **WHEN** a zone has no cached A44 data
- **THEN** its `price_<zone>_*` columns are NaN and the build never raises

### Requirement: A44 cache with the established discipline
The A44 fetch SHALL cache one JSON per (zone, year) under `data/raw/entsoe/` with the same layout as the existing ENTSO-E kinds: immutable past years (`price_<zone>_<year>.json`), self-describing partial current year (`price_<zone>_<year>.upto-YYYYMMDD.json`, stale partials replaced), quarterly chunks, throttle + single retry on 429/5xx, Acknowledgement documents parsed as empty (no data ≠ error).

#### Scenario: Cache hit costs zero HTTP calls
- **WHEN** `fetch_price_year_cached` is called for an already-cached (zone, year)
- **THEN** the cached path is returned without any API call

### Requirement: Adoption via comparison protocol
`NEIGHBOR_PRICE_COLS` SHALL stay OUT of `FEATURE_COLS` and enter training only behind `v2.entsoe_price_features`, set to true only if the walk-forward comparison shows mean per-horizon daily MAE improvement over the baseline arm AND the publication gate passes on all 7 horizons with unchanged thresholds.

#### Scenario: Negative result
- **WHEN** the `neighbor_prices` arm does not beat the baseline on mean MAE with gate PASS
- **THEN** the flag stays unset/false, the fetch/loader/matrix code remains (NaN-gated), and the verdict numbers are documented honestly

#### Scenario: Adoption
- **WHEN** the `neighbor_prices` arm beats the baseline on mean MAE with gate PASS on all 7 horizons
- **THEN** `config.yaml v2.entsoe_price_features: true` is set with an inline comment recording the adoption date, mean MAE delta, and gate result, and `03_train_forecast.py` feeds the features to training and the live origin

