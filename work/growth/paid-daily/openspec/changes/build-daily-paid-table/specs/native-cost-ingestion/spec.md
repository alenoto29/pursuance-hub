## ADDED Requirements

### Requirement: Declared sources in a local manifest
The pipeline SHALL read source file paths from a config manifest supplied via `--config`, and SHALL treat any source key that is absent or null as `not_available`. The manifest SHALL NOT be committed and SHALL NOT be embedded in code.

#### Scenario: Meta not yet connected
- **WHEN** the manifest has no Meta cost source
- **THEN** Meta rows are reported with `availability = not_available` and are never rendered as zero spend

#### Scenario: Declared file missing on disk
- **WHEN** the manifest points at a path that does not exist
- **THEN** ingest raises `InputError` naming the missing path and no output is written

### Requirement: Apple Ads cost export contract
The Apple Ads source SHALL provide, per campaign and per day, the fields `Campaign ID`, `Campaign Name`, `Date`, `Spend`, `Impressions`, `Taps`, and `Installs`. The parser SHALL stamp every Apple row with `platform = ios`. Missing required columns SHALL raise `InputError` listing them.

#### Scenario: Account-level export supplied by mistake
- **WHEN** the Apple export has no `Campaign ID` and no `Campaign Name` column
- **THEN** ingest raises `InputError` naming the missing columns and does not fall back to an account-level row

#### Scenario: Taps map to clicks
- **WHEN** an Apple row reports Taps
- **THEN** the value populates the canonical `clicks` field of the fact row

### Requirement: Google and Meta cost export contract
Google Ads and Meta cost sources SHALL provide, per campaign and per day, the fields `date`, `campaign_id`, `campaign_name`, `platform`, `spend_eur`, `impressions`, `clicks`, and `installs`. Missing required columns SHALL raise `InputError` listing them.

#### Scenario: Google export segmented by day and campaign
- **WHEN** a Google Ads export contains all required columns for 2026-07-24
- **THEN** each campaign-day is ingested as one cost row with its native install count preserved separately from the AppsFlyer count

### Requirement: Platform is declared, never inferred
Every cost row SHALL carry `platform` equal to `ios` or `android`. The pipeline SHALL NOT derive platform from campaign names, keywords, creatives, or any other heuristic. A missing or unrecognised value SHALL raise `InputError`.

#### Scenario: Unsegmented Google export
- **WHEN** a Google Ads export has an empty `platform` column
- **THEN** ingest raises `InputError` and the run stops before any number is produced

#### Scenario: Naming convention is not a source of truth
- **WHEN** a campaign is named `fr_elec_search_ios` but its `platform` column says `android`
- **THEN** the declared value `android` is used and the campaign name is not consulted

### Requirement: AppsFlyer install export contract
The AppsFlyer installs source SHALL provide `Install Time`, `Media Source`, `Campaign`, `Campaign ID`, `AppsFlyer ID`, `Country Code`, `Platform`, and `Attributed Touch Type`. Missing required columns SHALL raise `InputError`.

#### Scenario: Aggregated export supplied instead of raw
- **WHEN** the supplied installs file lacks `AppsFlyer ID`
- **THEN** ingest raises `InputError`, because per-user records are required for deduplication and unique-user counts

### Requirement: AppsFlyer event export contract
The AppsFlyer events source SHALL provide `Install Time`, `Event Time`, `Event Name`, `Event Revenue EUR`, `AppsFlyer ID`, `Media Source`, `Campaign`, `Campaign ID`, `Platform`, and `Country Code`. Missing required columns SHALL raise `InputError`.

#### Scenario: Revenue column absent
- **WHEN** the events export has no `Event Revenue EUR` column
- **THEN** ingest raises `InputError` rather than treating revenue as zero

### Requirement: Multiple files per source and deduplication by content
Each AppsFlyer source SHALL accept a list of files. Files whose content hash is identical to an already-ingested file SHALL be skipped and counted.

#### Scenario: Same export listed twice
- **WHEN** the manifest lists the same events file under two paths with identical content
- **THEN** the file is ingested once and the duplicate-file counter reports one skip

### Requirement: Input fingerprinting
Ingest SHALL record for every consumed file its name, SHA-256 hash, modification time, and row count, and SHALL carry that lineage through to the analysis checkpoint.

#### Scenario: Reproducing a past run
- **WHEN** an output is questioned
- **THEN** the lineage identifies exactly which export files and hashes produced it

### Requirement: Currency and timezone assumptions
The pipeline SHALL accept EUR only and SHALL raise `InputError` for any other configured currency. It SHALL interpret all source timestamps as `Europe/Paris` and SHALL state that assumption in its outputs.

#### Scenario: Non-EUR configuration
- **WHEN** the manifest declares a currency other than EUR
- **THEN** the run stops with `InputError`

#### Scenario: Assumption is visible
- **WHEN** any output artifact is produced
- **THEN** it states that all sources are read as `Europe/Paris` and that a source in another timezone would shift rows by one day
