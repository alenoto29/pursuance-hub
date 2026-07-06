## ADDED Requirements

### Requirement: Self-contained HTML history dashboard
The system SHALL provide a single self-contained HTML dashboard that loads all snapshots in `work/seo/serp-ranking/data/runs/*.json` and renders rank history without a backend. It is an internal tool and SHALL NOT be subject to the papernest.it design-system gate.

#### Scenario: Loading history
- **WHEN** the dashboard opens with one or more snapshot files present
- **THEN** it loads every run snapshot client-side and derives trends without a server-side database

#### Scenario: Single run present
- **WHEN** only one snapshot exists (first run)
- **THEN** the dashboard still renders, showing trends as a single data point and movers as "no prior data"

### Requirement: Rank trend panel
The dashboard SHALL show papernest's rank per keyword over time as the primary landing view.

#### Scenario: Viewing a keyword trend
- **WHEN** the user views the rank-trend panel
- **THEN** each keyword shows papernest's position across successive run dates, with off-page-1 and not-found positions visually distinguished

### Requirement: Movers panel
The dashboard SHALL show the biggest rank gainers and losers versus the previous run as a landing view.

#### Scenario: Week-over-week change
- **WHEN** at least two run dates exist
- **THEN** the movers panel lists keywords with the largest position improvements and declines between the two most recent runs

### Requirement: Coverage KPI tiles
The dashboard SHALL show summary KPI tiles for the most recent run.

#### Scenario: Coverage summary
- **WHEN** the dashboard renders the latest run
- **THEN** it shows the number of keywords on page 1, the average papernest position, and the number of keywords where papernest was not found

### Requirement: SERP snapshot drill-down
The dashboard SHALL let the user inspect the full captured top-20 for any keyword in the latest run.

#### Scenario: Inspecting a keyword's SERP
- **WHEN** the user selects a keyword
- **THEN** the dashboard shows that keyword's top-20 results for the latest run, highlighting any papernest.it result

### Requirement: Competitor frequency panel
The dashboard SHALL show which domains appear most often across all tracked keywords.

#### Scenario: Top competitors
- **WHEN** the user views the competitors panel
- **THEN** it ranks domains by how many tracked keywords they appear in for the latest run
