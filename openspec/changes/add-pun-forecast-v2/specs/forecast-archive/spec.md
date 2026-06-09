# forecast-archive

## ADDED Requirements

### Requirement: Versioned per-origin archive file
Each emitted forecast SHALL be written to `data/forecasts/<origin>.json` (origin = ISO date) following schema_version 1 as defined in design.md D6: `schema_version`, `origin`, `created_utc`, `model` (name, library version, `code_version` git sha, `config_hash`, train window, train rows), `information_set` (pun_max_date, gas_last_session, meteo_forecast_fetched_utc), `calibration` (method, origins_used, target_coverage), `daily` (7 entries: date, horizon, p10, p50, p90), `anchor` (last known week mean + range).

#### Scenario: Schema validity
- **WHEN** a forecast is emitted
- **THEN** the written JSON validates against schema_version 1 with exactly 7 daily entries, horizons 1-7, p10 ≤ p50 ≤ p90 each

### Requirement: Append-only semantics
A committed origin file SHALL never be modified or regenerated. Re-running on the same origin before commit MAY overwrite the uncommitted file (idempotent re-run); after commit the file is immutable by convention.

#### Scenario: Re-run before commit
- **WHEN** the pipeline runs twice on the same origin in one session
- **THEN** the second run overwrites the uncommitted file without error

#### Scenario: Historic origins untouched
- **WHEN** the pipeline runs at a new origin
- **THEN** no existing `data/forecasts/*.json` file is modified

### Requirement: Git tracking exception
`data/forecasts/` SHALL be committed to git as a scoped exception to the `data/` gitignore (negation pattern), while `data/raw/` stays ignored.

#### Scenario: Gitignore behavior
- **WHEN** `git status` runs after emitting a forecast
- **THEN** the new `data/forecasts/<origin>.json` appears as trackable and `data/raw/` contents do not

### Requirement: No actuals in archive
Archive files SHALL NOT contain actual PUN values; the forecast-vs-actual join is performed by export against the canonical series.

#### Scenario: File content
- **WHEN** an archive file is inspected
- **THEN** it contains only forecast triplets, metadata, and the anchor — no realized prices

### Requirement: Forward-compatible reading
Export SHALL read every schema_version ever committed; a schema change increments `schema_version` and adds a reader, never rewrites old files.

#### Scenario: Mixed-version archive
- **WHEN** the archive contains files with different schema_version values
- **THEN** export builds the full track record without skipping or rewriting any file
