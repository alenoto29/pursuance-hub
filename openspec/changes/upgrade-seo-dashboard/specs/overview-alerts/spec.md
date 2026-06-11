## ADDED Requirements

### Requirement: Precomputed alerts
Ingest SHALL compute alert lists into `data/overview.json` from the join index, with thresholds in a single `CONFIG` dict. Initial rules: (a) thin content with traffic — word count < 300 AND GSC clicks > 0; (b) GSC traffic on URLs absent from the WP export (template/non-nrj0 pages — status codes are unavailable, no per-URL SF data); (c) anchor-gap pages — no incoming anchors in the linking data; (d) pages without any `ppn-*` CTA component. Each alert SHALL carry the affected URLs.

#### Scenario: Alerts generated
- **WHEN** ingest runs on current data
- **THEN** `data/overview.json` contains the four alert lists with counts and URL arrays

### Requirement: Overview as entry point
The Overview tab SHALL show cross-dataset KPI tiles and the alert cards. Every KPI and alert SHALL be clickable: KPIs deep-link to the relevant tab pre-filtered via hash params; alert URLs link to page profiles.

#### Scenario: Alert drill-down
- **WHEN** the user clicks "12 pagine con traffico ma contenuto corto"
- **THEN** the alert expands to its URL list and clicking a URL opens that page profile

#### Scenario: KPI deep-link
- **WHEN** the user clicks the GSC clicks KPI
- **THEN** navigation goes to the GSC tab with the default period already applied (hash-encoded state)
