# Tasks — WHALE CRM dashboard

## 0. Grilling + stack spike
- [ ] 0.1 Confirm terminology: `WHALE project/dashboard module` vs existing `Whale` skill
- [ ] 0.2 Collect 2-3 real WHALE CSV/report samples into `work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/data/raw/sample/`
- [ ] 0.3 Create a field inventory from samples: campaigns, reports, publishers, contacts, sends, placements, metrics
- [ ] 0.4 Run a Twenty spike with one custom object pair (`Campaign`, `Report`) and one imported sample row
- [ ] 0.5 Decide stack: Twenty app vs local Flask/SQLite/custom dashboard
- [ ] 0.6 If stack decision is hard-to-reverse, write ADR in `vault/decisions/`

## 1. Domain model + contracts
- [ ] 1.1 Define canonical WHALE entities and stable IDs
- [ ] 1.2 Define CSV import contract and accepted date/status formats
- [ ] 1.3 Define normalized store schema (`Project`, `Campaign`, `Report`, `Publisher`, `Contact`, `OutreachSend`, `Placement`, `MetricSnapshot`, `ImportBatch`)
- [ ] 1.4 Define dashboard payload contract with `_meta`, `projects`, `campaigns`, `reports`, `publishers`, `contacts`, `sends`, `placements`, `metrics`, `imports`
- [ ] 1.5 Add tiny golden dataset for KPI math

## 2. Manual import pipeline
- [ ] 2.1 `00_profile_inputs.py`: inspect CSV headers/sample rows and output proposed mapping
- [ ] 2.2 `01_import_batch.py`: validate, normalize, dedup, preserve unknown columns
- [ ] 2.3 `02_compute_metrics.py`: compute KPI cards, time series and breakdowns
- [ ] 2.4 `03_export_payload.py`: emit dashboard/API payload
- [ ] 2.5 Tests: invalid dates/statuses, duplicate publisher/contact/report, missing required fields, idempotent re-import

## 3. Dashboard shell
- [ ] 3.1 Build top-level navigation with `Overview`, `PR`, `WHALE`, `Imports`, `Settings`
- [ ] 3.2 Add PR placeholder that links/statuses the existing PR engine without rebuilding it
- [ ] 3.3 Add WHALE overview with KPI cards, latest activity and campaign health
- [ ] 3.4 Add global filters for WHALE: period, campaign, report, publisher, status, market, topic, tier/DR
- [ ] 3.5 Add empty states that explain missing input/action

## 4. WHALE drill-down views
- [ ] 4.1 Campaigns list/table with sorting, saved filters and status chips
- [ ] 4.2 Campaign detail: reports, sends, publishers, placements, timeline, missing fields
- [ ] 4.3 Report library/detail: generated files, sent-to list, associated campaign, outcomes
- [ ] 4.4 Publisher/contact CRM table + detail panel
- [ ] 4.5 Placement/outcome table with backlink URL, publisher, report, date and status
- [ ] 4.6 Import/history view with batch summaries, errors and source files

## 5. Analytics
- [ ] 5.1 Campaign performance charts: sent, responses, placements over time
- [ ] 5.2 Publisher distribution charts: DR/tier, market, media type, status
- [ ] 5.3 Report funnel: produced -> sent -> responded -> placed
- [ ] 5.4 Clickable KPI drill-down to underlying rows
- [ ] 5.5 Export filtered rows to CSV

## 6. QA gates
- [ ] 6.1 Parser/import tests pass on golden dataset
- [ ] 6.2 Dashboard smoke test passes for desktop and mobile widths
- [ ] 6.3 Manual reload from new CSV batch updates metrics and import history
- [ ] 6.4 Existing PR engine and outreach-publishers dashboard remain untouched except read-only references
- [ ] 6.5 OpenSpec validation passes before implementation apply
