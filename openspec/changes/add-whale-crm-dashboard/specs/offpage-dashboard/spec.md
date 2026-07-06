# Spec — offpage-dashboard

## ADDED Requirements

### Requirement: Project-level CRM navigation
The dashboard SHALL expose `PR` and `WHALE` as top-level project sections under
`work/seo/new-off-page/`. The initial implementation SHALL provide a complete WHALE section and
MAY show PR as a placeholder/summary linked to the existing PR engine.

#### Scenario: WHALE is implemented first
- **WHEN** the user opens the dashboard
- **THEN** they can navigate to `WHALE` and see real WHALE CRM views
- **AND** they can navigate to `PR` without the PR engine being rebuilt in this change

#### Scenario: Shared shell does not merge project data
- **WHEN** WHALE campaign metrics are displayed
- **THEN** PR journalist-discovery data is not counted in WHALE analytics unless explicitly
  imported into WHALE

### Requirement: WHALE CRM data model
The WHALE dashboard SHALL model off-page operations with normalized records for Project,
Campaign, Report, Publisher, Contact, OutreachSend, Placement, MetricSnapshot, and
ImportBatch.

#### Scenario: Campaign drill-down
- **WHEN** the user opens a WHALE campaign
- **THEN** the dashboard shows associated reports, outreach sends, publishers/contacts,
  placements, metrics, import history, and missing data warnings for that campaign

#### Scenario: Traceable metrics
- **WHEN** the dashboard shows a KPI such as placement rate
- **THEN** the user can drill down to the rows and import batches that produced the number

### Requirement: Manual CSV/report import
The dashboard SHALL support manual updates from CSV/report files as the MVP input path.
Imports SHALL be tracked as ImportBatch records with source file, mapping, row counts,
errors, and created_at metadata.

#### Scenario: Preview before import
- **WHEN** a new WHALE CSV with unknown headers is added
- **THEN** the import pipeline profiles headers/sample rows and proposes a mapping before
  mutating normalized data

#### Scenario: Invalid rows are reviewable
- **WHEN** a row has an invalid date, status, missing publisher, or missing campaign
- **THEN** the row is recorded in the import error/review output and is not silently dropped

#### Scenario: Re-import is idempotent
- **WHEN** the same CSV batch is imported twice with the same mapping
- **THEN** stable IDs prevent duplicate campaigns, reports, publishers, contacts, sends and
  placements

### Requirement: Layered drill-down UX
The WHALE dashboard SHALL be navigable from overview to details: project overview ->
campaign list -> campaign detail -> report/publisher/contact/placement detail.

#### Scenario: KPI drill-down
- **WHEN** the user clicks a KPI card on WHALE overview
- **THEN** the dashboard opens the filtered table behind that KPI

#### Scenario: Campaign timeline
- **WHEN** the user opens a campaign detail
- **THEN** the dashboard shows a chronological timeline of report generation, outreach
  sends, responses/updates, placements and import batches where dates are available

### Requirement: Filterable analytics and graphs
The WHALE dashboard SHALL provide filterable analytics for campaigns, reports, publishers,
contacts, sends and placements. Filters SHALL include at least period, campaign, report,
publisher, status, market, topic, and DR/tier when available.

#### Scenario: Cumulative filters
- **WHEN** the user selects a campaign and a publisher status
- **THEN** all visible KPI cards, charts and tables reflect both filters
- **AND** active filters are visible as removable chips

#### Scenario: Missing optional metrics
- **WHEN** DR, response status, placement URL or date fields are unavailable in imported CSVs
- **THEN** charts that depend on those fields show a clear missing-data state instead of
  fabricating values

### Requirement: Non-expert Papernest CRM experience
The dashboard SHALL use operational Papernest/off-page language and avoid exposing schema
jargon as primary labels.

#### Scenario: Empty state guidance
- **WHEN** WHALE has no imported campaign data
- **THEN** the UI tells the user which CSV/report input is needed next

#### Scenario: Campaign health
- **WHEN** a campaign has reports produced but no sends or placements
- **THEN** the dashboard marks the campaign as needing follow-up rather than requiring the
  user to infer that from raw tables

### Requirement: Twenty evaluation gate
Before implementation commits to Twenty, the project SHALL complete a spike that tests
whether Twenty can represent at least Campaign and Report objects, import one sample row,
and render a useful WHALE view without excessive setup friction.

#### Scenario: Twenty passes spike
- **WHEN** the spike proves custom objects, relations, import path and view/dashboard UX are
  practical for the WHALE MVP
- **THEN** implementation MAY proceed as a Twenty app or self-hosted Twenty setup

#### Scenario: Twenty fails spike
- **WHEN** Twenty setup, alpha app constraints, beta dashboard limits, or maintenance burden
  block a fast WHALE MVP
- **THEN** implementation SHALL use a local dashboard architecture while preserving the
  Twenty-inspired object model and UX principles
