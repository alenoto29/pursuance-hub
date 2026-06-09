# exog-data-ingestion

## ADDED Requirements

### Requirement: MGP-GAS download via shared GME downloader
The system SHALL download MGP-GAS zips through the same GME endpoint as MGP electric, parametrized with `Mercato=MGPGAS`, `Settore=SintesiScambio`, headers `ModuleId: 12091`, `TabId: 1869`. The downloader function SHALL be shared between markets (market params, not duplicated code).

#### Scenario: Gas range download
- **WHEN** a 2022+ date range is requested for MGP-GAS
- **THEN** the zip contains one `YYYYMMDDMGPGASSintesiScambio.xml` per session day

### Requirement: Dedicated gas parser
The system SHALL parse `NewDataSet/negoziazione_continua` rows with a parser separate from the electric one: decimals use the dot (xs:decimal, not Italian comma), products without trades have empty or absent price tags and SHALL be skipped via `.get()` without error.

#### Scenario: Tradeless product rows
- **WHEN** a session file contains MGP-* products with no trades (absent `PrezzoMedio`)
- **THEN** those rows are skipped silently and rows with prices are parsed correctly

### Requirement: Gas day-ahead price feature source
The gas price series SHALL be built from products `NomeProdotto` starting with `MGP-` using `PrezzoMedio` (€/MWh), keyed by `DataSessione`. For any origin t, the value used SHALL be the latest `PrezzoMedio` with `DataSessione ≤ t − 2 days` (declared minimum lag 2 days, per measured publication lag of 1-2 days).

#### Scenario: Origin with fresh gas data
- **WHEN** a forecast origin t has sessions published up to t−2
- **THEN** the gas feature uses the t−2 session value

#### Scenario: Gas lag exceeds 2 days
- **WHEN** no session exists at t−2 (publication delayed)
- **THEN** the system uses the most recent older session, emits a warning, and does not crash

### Requirement: Open-Meteo training fetch (Previous Runs)
Training meteo features SHALL come exclusively from `previous-runs-api.open-meteo.com` using `<var>_previous_day1..7` (forecast at lead time matching the row's horizon), with `timezone=UTC`, for the three points Milano (45.4642, 9.19), Roma (41.8919, 12.5113), Napoli (40.8518, 14.2681) and variables `temperature_2m`, `wind_speed_10m`, `shortwave_radiation`. Observations (Archive API) SHALL NEVER be used as features.

#### Scenario: Honest lead time per horizon
- **WHEN** a training row has horizon h
- **THEN** its meteo features are the `*_previous_day{h}` values for the target hour

### Requirement: Open-Meteo production fetch
Production forecasts (for live origins) SHALL come from `api.open-meteo.com/v1/forecast` with `forecast_days=16`, same points and variables, `timezone=UTC`.

#### Scenario: Live origin forecast
- **WHEN** a forecast is emitted for D+1..D+7
- **THEN** meteo features for all 7 target days come from the current forecast run, fetched at emission time

### Requirement: Known meteo gaps handled as NaN
The system SHALL represent known unavailability as NaN features without dropping origins or rows: the archive gap 2023-12-30 → 2024-01-24 (all variables) and wind/radiation per-lead history before 2024-01-25.

#### Scenario: Training row in the gap
- **WHEN** a training row's target date falls in the 2023-12-30→2024-01-24 gap
- **THEN** its meteo features are NaN and the row is retained

### Requirement: Meteo caching
Open-Meteo responses SHALL be cached as JSON per city/year under `data/raw/meteo/` (gitignored); the fetcher SHALL only request missing ranges (incremental), keeping well under the free-tier rate limits (10k/day, 5k/h, 600/min).

#### Scenario: Warm meteo cache
- **WHEN** the pipeline re-runs with all required city/year files present and current
- **THEN** no Open-Meteo training-history call is made

### Requirement: Italian holidays without fetch
Calendar holiday features SHALL be computed offline via the `holidays` Python library (country IT) at feature-build time; no network fetch and no cache file is involved.

#### Scenario: Holiday flag
- **WHEN** features are built for a row whose target date is an Italian public holiday
- **THEN** the holiday feature is set from the `holidays` library deterministically

### Requirement: Per-source warn-skip orchestration
`01_fetch_exog` SHALL fetch each source independently: failure of one source produces a warning and degraded (NaN) features downstream, not a pipeline abort.

#### Scenario: Open-Meteo down
- **WHEN** Open-Meteo requests fail during a run
- **THEN** gas and holidays still update, the run completes with a warning, and meteo features are NaN for the affected range

### Requirement: ENTSO-E placeholder only
The system SHALL contain no ENTSO-E fetch code in v2; at most a commented config placeholder. Integration requires a separate spike after token activation.

#### Scenario: v2 run
- **WHEN** the full v2 pipeline runs
- **THEN** no request is made to any ENTSO-E endpoint
