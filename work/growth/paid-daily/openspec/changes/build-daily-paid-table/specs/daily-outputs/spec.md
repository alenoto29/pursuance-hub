## ADDED Requirements

### Requirement: Full-grain CSV and JSON
The render stage SHALL write `outputs/daily_latest.csv` containing every fact row at full grain with a stable column order, and `outputs/daily_latest.json` containing the same rows plus run metadata, quality counters, lineage, and the stated assumptions.

#### Scenario: Column order stable across runs
- **WHEN** two consecutive runs are compared
- **THEN** the CSV header is identical and the files are diffable line by line

#### Scenario: Metadata present
- **WHEN** the JSON output is opened
- **THEN** it contains the run date, currency, timezone assumption, source availability per channel, duplicate and exclusion counters, and the input fingerprints

### Requirement: Dated snapshots
Each run SHALL additionally write `outputs/daily_<run-date>.csv`, preserving previous snapshots so that restatements of past days can be detected by comparison.

#### Scenario: A past day changes between runs
- **WHEN** a late-arriving event changes the revenue of 2026-07-22 between two runs
- **THEN** both snapshots remain on disk and the difference is visible by diffing them

### Requirement: Standalone dashboard
The render stage SHALL write `outputs/dashboard.html` as a single self-contained file with no external assets or network requests, showing installs per day split by source for iOS and for Android, spend against revenue per day, the three tracked events per day, and the full fact table.

#### Scenario: Opened offline
- **WHEN** the dashboard is opened without a network connection
- **THEN** every chart and the table render correctly

#### Scenario: Flagged rows are visible
- **WHEN** rows carry flags
- **THEN** the flags are shown on the row and rows carrying `cost_not_settled` are visually marked as provisional

### Requirement: Stated limits on every artifact
Every rendered artifact SHALL state that revenue is gross, that attribution is not incrementality, that `roas_daily_activity` is not a cohort ROAS, that `credit_used` comes from AppsFlyer and undercounts relative to Product/BI while carrying no `credit_origin`, and that all timestamps are assumed to be `Europe/Paris`.

#### Scenario: Dashboard limits
- **WHEN** the dashboard is rendered
- **THEN** the limits appear in the page body next to the numbers, not only in a footnote

#### Scenario: Machine-readable limits
- **WHEN** the JSON output is produced
- **THEN** the same limits are present as fields, so a downstream reader cannot consume the numbers without them

### Requirement: Privacy gate on rendered outputs
The render stage SHALL scan every file it writes for identifier strings including AppsFlyer ID, customer user ID, IDFA, IDFV, advertising ID, Android ID, IMEI, and IP address, and SHALL raise `InputError` and refuse the run if any is found. Rendered outputs SHALL be aggregate-only; user-level records SHALL remain in local checkpoints.

#### Scenario: Identifier leaks into an output
- **WHEN** a rendered file contains a forbidden identifier string
- **THEN** the run fails with `InputError` naming the match

#### Scenario: Checkpoints are not outputs
- **WHEN** user-level records are needed for deduplication and unique counts
- **THEN** they stay in `.tmp/`, which is neither committed nor rendered

### Requirement: Stateless recomputation
Every run SHALL rebuild all rows from the declared sources without reading any previous output, and SHALL NOT append to or incrementally update prior results.

#### Scenario: Rerun with unchanged inputs
- **WHEN** the pipeline runs twice on identical exports
- **THEN** `daily_latest.csv` is byte-identical apart from the run timestamp, and no row is duplicated

### Requirement: Stage checkpoints and independent execution
Each stage SHALL write its checkpoint to `.tmp/0N_*.json` and read only the preceding checkpoint, so any stage can be rerun in isolation. A missing preceding checkpoint SHALL produce a clear error naming the stage to rerun.

#### Scenario: Running a later stage first
- **WHEN** the analyze stage runs without an existing normalize checkpoint
- **THEN** it fails with a message naming the stage that must be run first
