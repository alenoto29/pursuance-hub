## ADDED Requirements

### Requirement: Closed event set with counts and unique users
Each fact row SHALL report, for `af_complete_registration`, `credit_used`, and `af_purchase`, both the event count and the number of distinct users within that day, and SHALL report the count of events outside the set as `other_events`. The pipeline SHALL NOT add or remove columns based on the events present in an export.

#### Scenario: One user consumes several credits
- **WHEN** a single user fires `credit_used` five times on 2026-07-27
- **THEN** the row reports `credit_used_events = 5` and `credit_used_users = 1`

#### Scenario: New event appears in the export
- **WHEN** the export contains an event name outside the closed set
- **THEN** the schema is unchanged and the event is counted in `other_events`

#### Scenario: Unique users are not additive
- **WHEN** any output shows unique users for a period longer than one day
- **THEN** the value is recomputed from the underlying records and is not the sum of the daily unique columns

### Requirement: Derived cost metrics
Each paid fact row SHALL compute `cpi = spend / installs_af`, `cost_per_registration`, `cost_per_credit_used`, and `cost_per_purchase` on event counts, `roas_daily_activity = revenue / spend`, and `revenue_per_install`. Every division SHALL return `None` when the denominator is zero or unavailable.

#### Scenario: Spend with no installs
- **WHEN** a campaign has EUR 12.40 of spend and zero attributed installs on a day
- **THEN** `cpi` is `None`, not `0` and not an error, and the spend is still reported

#### Scenario: Credits consumed with known spend
- **WHEN** a campaign row has EUR 30.00 of spend and 6 `credit_used` events
- **THEN** `cost_per_credit_used` is 5.00

#### Scenario: Missing is distinguished from zero
- **WHEN** a metric cannot be computed because a source was not supplied
- **THEN** the field is `None` and the row carries `availability = not_available`, distinct from a measured zero

### Requirement: Purchase catalogue mapping
Purchase revenue SHALL be mapped to credits using the configured catalogue, where EUR 4.99 is one credit and EUR 19.99 is five. A price outside the catalogue SHALL preserve the revenue, set purchased credits to `None`, and flag the row.

#### Scenario: Off-catalogue price
- **WHEN** a purchase reports EUR 9.99
- **THEN** revenue EUR 9.99 is preserved, purchased credits is `None`, and the row carries the flag `catalogue_mismatch`

### Requirement: Install gap measurement
When both a native install count and an attributed install count exist for a row, the pipeline SHALL compute `install_gap_pct = (installs_native - installs_af) / installs_native` and SHALL always expose it. The gap SHALL NOT be treated as an error, since native delivery and attribution measure different things.

#### Scenario: Native exceeds attributed
- **WHEN** Apple reports 10 installs and AppsFlyer attributes 7 for the same campaign-day
- **THEN** `install_gap_pct` is 0.30 and both counts remain visible in their own columns

#### Scenario: One side missing
- **WHEN** a row has attributed installs but no native install figure
- **THEN** `install_gap_pct` is `None` and no gap flag is raised

### Requirement: Closed flag vocabulary with configurable thresholds
Each fact row SHALL carry a `flags` list drawn only from `install_gap_high`, `cost_without_attribution`, `attribution_without_cost`, `catalogue_mismatch`, `cost_not_settled`, `platform_ambiguous`, and `no_native_export`. Thresholds SHALL come from config, not from code constants.

#### Scenario: Gap above threshold
- **WHEN** `install_gap_pct` is 0.42 and the configured threshold is 0.25
- **THEN** the row carries `install_gap_high`

#### Scenario: Recent day not yet settled
- **WHEN** a row's date is within `cost_settlement_delay_days` of the run date
- **THEN** the row carries `cost_not_settled` and its spend is presented as provisional

#### Scenario: Threshold changed in config
- **WHEN** `install_gap_pct_threshold` is set to 0.50
- **THEN** a row with a 0.42 gap no longer carries `install_gap_high` and no code change was required

### Requirement: No verdicts or recommendations
The pipeline SHALL NOT emit `scale`, `test`, `hold`, or any equivalent recommendation on a daily row or on any aggregation of daily rows.

#### Scenario: Strong single day
- **WHEN** a campaign shows a daily ROAS above 1 on one day
- **THEN** no verdict, recommendation, or suggested campaign action is produced

### Requirement: Ratio suppression at low volume
Ratio metrics SHALL be hidden in rendered outputs when the denominator is below the configured minimum, while the underlying absolute counts SHALL always remain visible. Suppression SHALL apply to presentation only; CSV and JSON SHALL retain the computed values.

#### Scenario: Two installs on a row
- **WHEN** a row has 2 attributed installs and the configured minimum is 3
- **THEN** the dashboard shows the counts and hides the ratio, while the CSV still contains the computed ratio
