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

### Requirement: Feedback-aligned shared dashboard
The standalone dashboard SHALL be titled `App EDL performances` and SHALL state
that installs and in-app events come from AppsFlyer while paid costs come from
the active ad platforms. It SHALL provide global multi-select media-source
filters that compose with date, grain and platform filters and update all KPIs,
charts and tables together. `user_referral` SHALL be absent from the shared
dashboard while remaining available in the full-grain analytical outputs.

#### Scenario: Organic-only cross-platform view
- **WHEN** the viewer disables every source except Organic and keeps platform set to All
- **THEN** the KPIs, every chart and the summary table show Organic rows for both iOS and Android only

#### Scenario: Unclear referral source
- **WHEN** the analytical rows contain `user_referral`
- **THEN** it is not embedded in or displayed by the shared dashboard, while the CSV and JSON rows remain unchanged

### Requirement: Stable semantic colour system
The dashboard SHALL use one stable colour per media source, a separate set of
four colours for AppsFlyer installs, registrations, inventory users and credit
purchasers, and Papernest purple for mixed-ratio metrics such as ROI. A colour
assigned to one semantic entity SHALL NOT change when filters or grain change.

#### Scenario: Grain changes
- **WHEN** the viewer switches from Day to Week
- **THEN** Apple Ads, Google App Campaigns, Organic and every funnel stage retain their previous colours

### Requirement: ROI is rendered in unit form
ROI SHALL keep the formula `(revenue - spend) / spend` and SHALL be displayed as
a decimal unit, where `3.4` is equivalent to `340%`. ROI SHALL NOT be multiplied
by 100 or carry a percent sign in the shared dashboard.

#### Scenario: ROI of three point four
- **WHEN** the ROI formula returns `3.4`
- **THEN** the axis and tooltip display `3.4`, not `340%`

### Requirement: Unique-user funnel views
The dashboard SHALL show AppsFlyer installs, registrations, inventory users and
credit purchasers as grouped columns. It SHALL additionally show a line for
install-to-inventory drop, defined as `1 - inventory unique users / AppsFlyer
installs`. Inventory SHALL use `credit_used_users`, never the event counter, so a
user consuming two inventories on one day is counted once.

#### Scenario: One user consumes two inventories
- **WHEN** one AppsFlyer user fires `credit_used` twice in the selected day
- **THEN** the funnel column counts one inventory user and the drop line uses one in its numerator

#### Scenario: Weekly funnel
- **WHEN** grain is Week
- **THEN** the four columns show sums over measured days and the tooltip states the measured-day count

### Requirement: Paid cost per registration
The dashboard SHALL expose paid cost per registration as native paid spend divided
by AppsFlyer daily-unique registration users attributed to paid sources. The metric
SHALL follow date, platform and source filters. Week and Month SHALL divide summed
spend by summed registrations, never average daily ratios.

#### Scenario: Weekly paid registrations
- **GIVEN** EUR 30 paid spend and 6 paid registration users across one week
- **WHEN** grain is Week
- **THEN** cost per registration is EUR 5

### Requirement: Additive count aggregation
Week and Month views SHALL sum additive delivery, funnel and Product/BI count
metrics across the visible measured days. Ratio metrics SHALL be recomputed from
the corresponding period totals.

#### Scenario: Two registration days in one week
- **GIVEN** 2 registrations on Monday and 3 on Tuesday
- **WHEN** grain is Week
- **THEN** the registration column shows 5, not the daily average 2.5

### Requirement: Filter-aware cost per inventory explanation
Cost per inventory SHALL be calculated as total cost from the currently active
paid sources divided by inventory unique users from all currently active
sources, including Organic inventories that carry no cost, on the same measured
activity-date window. A selected range extending outside inventory coverage SHALL
return unavailable rather than mixing uncovered spend with a partial denominator. The definition SHALL
appear beside the chart and the tooltip SHALL expose cost, inventory users and
the resulting ratio.

#### Scenario: Organic included with one paid source
- **WHEN** Apple Ads and Organic are active
- **THEN** Apple cost is the numerator and inventory users from Apple Ads plus Organic are the denominator

### Requirement: AppsFlyer-style source summary table
The dashboard SHALL include a visible, filter-synchronised table with one row per
active media source plus a total row. It SHALL expose spend, installs,
registrations, inventory users, credit purchasers, revenue, paid CPI, cost per
inventory and ROI using the same missing-value semantics and formulas as the
charts.

#### Scenario: Source is disabled
- **WHEN** Google App Campaigns is disabled in the source filter
- **THEN** its row disappears and the total row and every derived metric are recalculated without Google data
