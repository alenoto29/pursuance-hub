# Delta: entsoe-exog-ingestion (add-pun-entsoe-renewables)

## ADDED Requirements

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
