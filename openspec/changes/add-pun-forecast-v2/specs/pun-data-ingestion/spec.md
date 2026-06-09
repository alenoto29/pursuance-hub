# pun-data-ingestion

## ADDED Requirements

### Requirement: Programmatic GME MGP download
The system SHALL download GME MGP price zips via `GET https://www.mercatoelettrico.org/DesktopModules/GmeDownload/API/ExcelDownload/downloadzipfile` with params `DataInizio/DataFine/Date` (YYYYMMDD), `Mercato=MGP`, `Settore=Prezzi`, `FiltroDate=InizioFine`, and mandatory headers `ModuleId: 12067`, `TabId: 1706`. Header values SHALL be hardcoded with an automatic fallback that re-scrapes them from the download page when the API returns 401.

#### Scenario: Successful range download
- **WHEN** a date range within available history (2022-01-01 → today) is requested
- **THEN** the system receives a zip containing one `YYYYMMDDMGPPrezzi.xml` per day in the range

#### Scenario: Stale header values
- **WHEN** the API returns 401 with the hardcoded ModuleId/TabId
- **THEN** the system re-fetches the download page, re-extracts ModuleId/TabId via regex, retries once, and fails with an explicit error naming the header-extraction step if still 401

### Requirement: Incremental zip caching
Downloaded zips SHALL be cached under `data/raw/zips/` (gitignored) and the fetcher SHALL only request date ranges not already covered by the cache.

#### Scenario: Re-run with warm cache
- **WHEN** the pipeline runs and all required days are already cached
- **THEN** no network call is made to GME

### Requirement: Zip member filtering
The parser SHALL process only zip members named `*MGPPrezzi.xml` and SHALL skip `*MGPPrezzi15.xml` (15-minute prices, out of scope) by filename, without parsing them.

#### Scenario: 2026 zip with 15-minute files
- **WHEN** a zip containing both `20260610MGPPrezzi.xml` and `20260610MGPPrezzi15.xml` is processed
- **THEN** only the hourly file is parsed and the 15-minute file contributes zero rows

### Requirement: Raw hourly parsing as-is
The system SHALL parse `NewDataSet/Prezzi` rows verbatim: `Data` (YYYYMMDD), `Ora` (integer 1-25, positional), `PUN` with Italian comma decimals. The raw layer SHALL NOT reinterpret, renumber, or "fix" `Ora`.

#### Scenario: Normal day
- **WHEN** a standard day's XML is parsed
- **THEN** 24 rows with `Ora` 1..24 are produced with PUN as float

### Requirement: Canonical UTC series
The system SHALL build a canonical hourly UTC series from raw rows using `UTC = (local midnight Europe/Rome of Data → UTC) + (k−1) hours`, where k is the row position ordered by `Ora`. The resulting series MUST be continuous: zero gaps and zero duplicate timestamps over the full ingested range.

#### Scenario: Full-year continuity
- **WHEN** a full calendar year is ingested (e.g. 2024)
- **THEN** the UTC series has exactly the expected hour count (8784 for 2024), `gaps=0`, `dups=0`

#### Scenario: DST spring day
- **WHEN** the DST-start day is ingested (2024-03-31)
- **THEN** the raw day has exactly 23 rows (`Ora` 1..23) and maps to 23 consecutive UTC hours

#### Scenario: DST autumn day
- **WHEN** the DST-end day is ingested (2024-10-27)
- **THEN** the raw day has exactly 25 rows (`Ora` 1..25) and maps to 25 consecutive UTC hours

### Requirement: Daily aggregate derived from hourly
The daily PUN series consumed by the product SHALL be computed as the mean of the canonical hourly series grouped by local (Europe/Rome) calendar day, not fetched or maintained separately.

#### Scenario: Daily value
- **WHEN** the daily series is built for a normal day
- **THEN** its value equals the arithmetic mean of that local day's 24 hourly PUN values
