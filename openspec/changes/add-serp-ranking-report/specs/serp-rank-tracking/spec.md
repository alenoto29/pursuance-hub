## ADDED Requirements

### Requirement: Keyword list input
The system SHALL read the keywords to track from `work/seo/serp-ranking/keywords.txt`, one keyword per line, freely editable. Blank lines and lines beginning with `#` SHALL be ignored.

#### Scenario: Reading the keyword list
- **WHEN** `run.py` starts
- **THEN** it loads each non-blank, non-comment line of `keywords.txt` as one keyword to query

#### Scenario: Empty or missing keyword list
- **WHEN** `keywords.txt` is missing or contains no usable keywords
- **THEN** `run.py` exits with a non-zero status and a clear message, writing no snapshot

### Requirement: Real google.it SERP query via Serper.dev
The system SHALL query each keyword against the real google.it SERP using the Serper.dev API with `gl=it` and `hl=it` hardcoded, reading the API key from gitignored `work/seo/serp-ranking/serper.env`.

#### Scenario: Successful query
- **WHEN** a keyword is queried and Serper returns organic results
- **THEN** the system captures the top-20 organic results, each with position, domain, url, and title

#### Scenario: Missing API key
- **WHEN** `serper.env` is absent or has no key
- **THEN** `run.py` exits with a non-zero status and a message telling the user where to put the key, before making any API call

#### Scenario: API error or rate limit on a keyword
- **WHEN** Serper returns an error (e.g. HTTP 402/429/5xx) for a keyword after retries
- **THEN** the system records that keyword with an `error` field and continues with the remaining keywords

### Requirement: papernest rank detection
The system SHALL detect papernest's position by matching any subdomain or path of `papernest.it` in the organic results, and SHALL record the true rank up to position 100.

#### Scenario: papernest on page 1
- **WHEN** a `papernest.it` URL appears at organic position ≤ 10
- **THEN** `papernest_rank` is set to that position, `on_page_1` is `true`, and the exact matched URL is stored

#### Scenario: papernest beyond page 1 but within top 100
- **WHEN** a `papernest.it` URL appears at organic position 11–100
- **THEN** `papernest_rank` is set to that true position and `on_page_1` is `false`

#### Scenario: papernest not in top 100
- **WHEN** no `papernest.it` URL appears within the top 100 results
- **THEN** `papernest_rank` is `null` and `on_page_1` is `false`

#### Scenario: Selectra and other owned brands are not papernest
- **WHEN** a result domain is Selectra or another papernest-owned brand other than `papernest.it`
- **THEN** it is recorded as an ordinary competitor in the results list and is NOT treated as papernest

### Requirement: Immutable dated snapshots
The system SHALL write one JSON snapshot per run to `work/seo/serp-ranking/data/runs/<today>.json` and SHALL treat committed snapshots as immutable.

#### Scenario: Snapshot schema
- **WHEN** a run completes
- **THEN** the snapshot contains, per keyword: `keyword`, `results` (list of `{pos, domain, url, title}`), `papernest_rank`, `on_page_1`, and the run `date`

#### Scenario: Same-day re-run is idempotent
- **WHEN** `run.py` is run more than once on the same calendar date
- **THEN** it overwrites that date's snapshot file rather than creating a duplicate, and the last run wins

### Requirement: Run cost transparency
The system SHALL report the keyword count and estimated query cost so the user understands spend before and after a run.

#### Scenario: Pre-run summary
- **WHEN** `run.py` begins
- **THEN** it prints the number of keywords to query and the estimated Serper cost for the run
