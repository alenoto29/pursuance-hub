# entsoe-exog-ingestion Specification

## Purpose
TBD - created by archiving change add-pun-entsoe-exog. Update Purpose after archive.
## Requirements
### Requirement: ENTSO-E fetch isolated and token-safe
All ENTSO-E API code SHALL live in `lib/fetch_entsoe.py`. The security token SHALL be read at runtime from `docs/superpowers/entsoe.env` (key `Entsoen_APIKEY`) and SHALL never be committed, logged, or echoed in output.

#### Scenario: Token missing
- **WHEN** `entsoe.env` is absent or the key is empty
- **THEN** the fetch is skipped with a warning and the pipeline continues (no crash, no token value in any message)

#### Scenario: Code isolation
- **WHEN** the test suite greps the codebase for ENTSO-E references
- **THEN** they appear only in `lib/fetch_entsoe.py`, its tests, and the `01_fetch_exog.py` orchestrator import

### Requirement: Incremental cached backfill with throttle
`lib/fetch_entsoe.py` SHALL cache fetched data under `data/raw/entsoe/` incrementally (only missing ranges fetched), with request throttling and a single retry on 429/5xx, covering 2022→today.

#### Scenario: Re-run with full cache
- **WHEN** the fetch runs and all ranges are already cached
- **THEN** zero HTTP requests are made

#### Scenario: API returns no-data acknowledgement
- **WHEN** ENTSO-E returns an Acknowledgement_MarketDocument for a range
- **THEN** the range is recorded as empty (NaN downstream), not treated as an error

### Requirement: Warn-skip orchestration
`01_fetch_exog.py` SHALL treat ENTSO-E as an optional source: any fetch failure SHALL produce a warning and NaN features downstream, never an aborted pipeline.

#### Scenario: ENTSO-E down
- **WHEN** the ENTSO-E API is unreachable during `01_fetch_exog.py`
- **THEN** the script completes successfully with a warning and gas/meteo outputs intact

### Requirement: Honest declared lag for ENTSO-E features
ENTSO-E features in `lib/matrix.py` SHALL declare a minimum lag in `FEATURE_MIN_LAG_DAYS` derived from empirically verified publication timing (spike evidence), and matrix rows SHALL only use forecast values available at their origin.

#### Scenario: Target beyond available lead time
- **WHEN** a matrix row's horizon exceeds the lead time covered by day-ahead publications available at the origin
- **THEN** the ENTSO-E feature for that row is NaN

#### Scenario: Leakage test
- **WHEN** the leakage test shifts the origin date back one day
- **THEN** no ENTSO-E feature value for the original origin appears in the shifted row set

### Requirement: MAE-gated adoption
ENTSO-E features SHALL enter `FEATURE_COLS` (the product) only if the full walk-forward comparison (identical origins, identical config) shows per-horizon daily MAE improvement with no horizon falling below its gate threshold. Gate thresholds SHALL NOT be lowered.

#### Scenario: Neutral or worse MAE
- **WHEN** the with-ENTSO-E walk-forward MAE is neutral or worse vs the saved baseline
- **THEN** the features stay out of the product, the fetch code remains as dormant tier-2, and the outcome is reported honestly

#### Scenario: Improvement
- **WHEN** the with-ENTSO-E walk-forward improves MAE and all horizons still pass the gate
- **THEN** the features are enabled, and a new live forecast is archived only for a new origin date (committed origins immutable)

### Requirement: Guard test superseded deliberately
The v2 test `test_no_entsoe_anywhere` SHALL be replaced — in the same commit as the integration — by tests asserting isolation, warn-skip, and leakage safety; the commit message SHALL state the supersession.

#### Scenario: Integration commit
- **WHEN** the integration commit lands
- **THEN** `test_no_entsoe_anywhere` is gone, replacement tests pass, and the commit message references the deliberate replacement

### Requirement: Wind & solar day-ahead forecast ingestion
`lib/fetch_entsoe.py` SHALL ingest the ENTSO-E wind & solar day-ahead forecast (documentType A69, processType A01) for the IT bidding zone as a cached kind `da_wind_solar`, with the parser capturing `psrType` per TimeSeries, and SHALL expose two hourly feature columns: `entsoe_solar_da` (B16) and `entsoe_wind_da` (B18+B19 summed).

#### Scenario: psrType split
- **WHEN** an A69 response contains TimeSeries for B16, B18 and B19
- **THEN** the loader maps B16 to `entsoe_solar_da` and the sum of B18+B19 to `entsoe_wind_da`, aggregated to hourly means

#### Scenario: Backward-compatible cache
- **WHEN** existing cached load/gen JSON files (without psr_type) are loaded after the parser change
- **THEN** they parse identically and existing features are unchanged

### Requirement: Renewables features availability and gated adoption
`entsoe_solar_da` and `entsoe_wind_da` SHALL be NaN for horizons h>=2 (day-ahead covers origin+1 only, spike-verified), SHALL live behind a dedicated config flag `v2.entsoe_res_features` (default false), and SHALL enter the product only after a walk-forward comparison (identical origins and config, baseline = adopted feature set) shows mean per-horizon daily MAE improvement with the gate still passing on all 7 horizons. Gate thresholds SHALL NOT be lowered.

#### Scenario: Horizon beyond day-ahead coverage
- **WHEN** a matrix row has horizon h>=2
- **THEN** `entsoe_solar_da` and `entsoe_wind_da` are NaN for that row

#### Scenario: Comparison verdict negative
- **WHEN** the comparison shows neutral or worse mean MAE, or any horizon falls below its gate threshold
- **THEN** the flag stays false, the fetch remains dormant tier-2, and the outcome is reported honestly

#### Scenario: Comparison verdict positive
- **WHEN** the comparison improves mean MAE and the gate passes on all horizons
- **THEN** `v2.entsoe_res_features` is set true and a new live forecast is archived only for a new origin date (committed origins immutable)

