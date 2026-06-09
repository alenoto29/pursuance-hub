# forecast-export

## ADDED Requirements

### Requirement: dashboard.json with weekly product view
`04_export` SHALL write `dashboard.json` containing: the current weekly forecast (D+1..D+7 daily triplets + anchor), recent history, the 30-day Prophet trend (separate section), backtest metrics with the gate verdict, and the track record.

#### Scenario: Export after forecast
- **WHEN** the pipeline completes at origin t
- **THEN** `dashboard.json` contains the 7 daily triplets for t+1..t+7 and the gate verdict from the latest backtest

### Requirement: Track record rebuilt from archive
The forecast-vs-actual track record SHALL be reconstructed at every export by joining all committed `data/forecasts/*.json` with the canonical PUN series: per past origin and horizon, predicted triplet vs realized daily PUN, plus rolling empirical coverage of the band.

#### Scenario: Track record growth
- **WHEN** a new week's actuals become available and export re-runs
- **THEN** the previous origin's forecast gains its realized values in the track record without modifying the archive file

#### Scenario: Duplicate-origin tolerance
- **WHEN** the archive unexpectedly contains conflicting data for one origin
- **THEN** export warns and uses the last committed version, never crashing

### Requirement: Relative claims with anchored level
The exported product view SHALL express the week's shape in relative terms (per-day % vs the forecast week's mean) and anchor absolute levels to the last fully known week, mirroring the archive `anchor`. No bare absolute claim at D+5..D+7 without the band.

#### Scenario: Product payload
- **WHEN** the weekly view is exported
- **THEN** each day carries both the absolute triplet and its relative deviation from the forecast week mean, plus the anchor reference

### Requirement: Dashboard for the weekly product
`dashboard.html` SHALL render from `dashboard.json` alone (standalone, no server beyond `python3 -m http.server`): weekly forecast with band, track record (forecast vs actual), backtest metric table with gate verdict, trend section.

#### Scenario: Standalone render
- **WHEN** `dashboard.html` is opened with a valid `dashboard.json` alongside
- **THEN** all four sections render without any network dependency
