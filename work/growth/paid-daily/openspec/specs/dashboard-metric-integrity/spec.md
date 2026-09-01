# dashboard-metric-integrity Specification

## Purpose
TBD - created by archiving change audit-inventory-impressions. Update Purpose after archive.
## Requirements
### Requirement: distinct inventory cost denominators

The first dashboard tab SHALL expose paid cost per signed inventory and paid cost per
first-time signed user as separate metrics. A signed inventory SHALL be one BigQuery
inventory counted on its earliest `finalized` date. A first-time signed user SHALL be one BigQuery
`owner_id`, counted once on the earliest `updated_at` at which any owned inventory is
`finalized`.

#### Scenario: one owner signs two inventories on different days

- **GIVEN** paid spend of EUR 10 and one owner whose two inventories become `finalized`
- **WHEN** the dashboard calculates the signed-user denominator
- **THEN** the owner is counted only on the earlier finalized date
- **AND** later signatures do not count the owner again.

#### Scenario: inventory event and first-time owner denominators differ

- **GIVEN** paid spend of EUR 10, two signed inventories and one first-time signed owner
- **THEN** cost per signed inventory is EUR 5
- **AND** cost per first-time signed user is EUR 10.

#### Scenario: acquisition source is isolated

- **GIVEN** BigQuery inventory rows have no acquisition attribution key
- **WHEN** a user isolates one Source or Platform in the first dashboard tab
- **THEN** both signed-inventory cost series keep total paid spend and total BigQuery denominators
- **AND** only date and grain filters change those series.

### Requirement: paid cost per registration follows acquisition filters

The dashboard SHALL calculate cost per registration as native paid spend divided by
AppsFlyer daily-unique registration users attributed to paid sources. The metric SHALL
follow date, platform and source filters and SHALL remain unavailable when registrations
are zero or unmeasured.

#### Scenario: paid source is isolated

- **GIVEN** Apple Ads has EUR 20 spend and 4 registration users
- **WHEN** Apple Ads is the only active source
- **THEN** cost per registration is EUR 5.

### Requirement: weekly and monthly additive metrics are totals

The dashboard SHALL sum additive delivery, funnel and Product/BI count metrics in Week
and Month views. It SHALL recompute CPI, ROI, conversion and cost metrics from the summed
period numerator and denominator rather than averaging daily values or ratios.

#### Scenario: registrations span two days

- **GIVEN** 2 registration users on one day and 3 on the next day
- **WHEN** the dashboard uses Week grain
- **THEN** it displays 5 registrations for the week.

### Requirement: native impression ownership

Apple Ads, Google Ads and Meta impressions SHALL come from their native platform export.
Google Play and App Store impressions SHALL come from their store-console export. A
missing source SHALL remain unavailable and SHALL NOT be replaced by clicks, visitors,
installs or attributed AppsFlyer delivery.

#### Scenario: wrong Google Play metric

- **GIVEN** an export containing `Unique user install clicks`
- **WHEN** the store-impression parser reads it
- **THEN** it raises an actionable input error instead of charting the clicks as impressions.

### Requirement: coverage metadata matches active layers

When the daily Partners report supplies paid events or paid revenue, coverage SHALL say
available at daily media-source grain and SHALL NOT repeat the obsolete raw-export-only
limitation.

#### Scenario: paid Partners events are supplied

- **GIVEN** at least one paid Partners daily row with a measured funnel event
- **THEN** daily event coverage is `available`
- **AND** the detail names Partners daily as the source.

### Requirement: zero-only AppsFlyer sentinel rows do not reach outputs

The pipeline SHALL ignore Partners rows whose media source and campaign are literal
`None` when every measured value is zero. It SHALL preserve a non-zero row with that raw
source for investigation.

#### Scenario: empty and non-empty sentinels coexist

- **GIVEN** one zero-only `None`/`None` row and one non-zero `None`/`None` row
- **THEN** only the non-zero row reaches normalized data.

### Requirement: split store impression columns form one daily total

The pipeline SHALL sum all Google Play traffic-source components into one daily total and
SHALL NOT render them as duplicate total series.

#### Scenario: explore and paid/direct are present

- **GIVEN** 25 Google Play explore impressions and 2 paid/direct impressions on one day
- **THEN** the Google Play Store series reports 27 impressions for that day.

### Requirement: native Meta delivery replaces overlapping estimates

Meta spend, impressions and link clicks SHALL come from its native daily export when
present. A manual Meta row for the same date and platform SHALL NOT be added beside it.

#### Scenario: native and manual iOS rows overlap

- **GIVEN** a native Meta iOS row and a manual Meta iOS estimate for the same date
- **THEN** only the native row contributes to daily delivery.

### Requirement: product inventory snapshots are deduplicated before display

The pipeline SHALL count each inventory once on its earliest creation date and at most once
on the earliest `finalized` snapshot date. It SHALL count each owner once on the owner's
earliest finalized inventory date. It SHALL NOT expose inventory or owner IDs in analytical
output.

#### Scenario: one inventory has draft and repeated finalized snapshots

- **GIVEN** one ID with a draft row and two finalized snapshots
- **THEN** it contributes one created inventory and one signed inventory.

### Requirement: product totals do not inherit acquisition filters

Inventory created/signed series SHALL remain independent of media-source and platform
filters because the input provides no attribution join key. Their labels SHALL stay concise;
the independence rule belongs in the panel explanation rather than the legend.

#### Scenario: Apple Ads is isolated

- **WHEN** the user isolates Apple Ads
- **THEN** AppsFlyer funnel stages filter to Apple Ads
- **AND** product-wide created/signed counts remain unchanged for the selected dates.

### Requirement: modeled credit-used attribution remains auditable

The pipeline SHALL preserve AppsFlyer `credit_used` event counts for aggregate coverage
comparison, but SHALL NOT use AppsFlyer source labels to attribute the modeled metric.
The modeled component SHALL reconcile to BigQuery signed inventories over the common
measured window when eligible authoritative installs exist.

#### Scenario: six signed inventories are missing from AppsFlyer

- **GIVEN** BigQuery reports 117 signed inventories and AppsFlyer observes 111 credit-used
  events over the common window
- **WHEN** the pipeline models attributed credit use
- **THEN** the measurement gap is reported as 6
- **AND** all 117 signed inventories are distributed by authoritative install share.

### Requirement: full-total attribution follows install share

The pipeline SHALL allocate the full BigQuery signed-inventory total across day ×
platform × source cells in proportion to authoritative installs in the same common
window. Paid channels SHALL use native installs where available and Organic SHALL use
AppsFlyer installs. Meta and `user_referral` SHALL receive zero modeled credit use.

#### Scenario: Meta has installs

- **GIVEN** Meta has native installs in the common window
- **WHEN** the total is modeled
- **THEN** Meta receives zero modeled credit used
- **AND** its installs are excluded from the allocation weight total.

### Requirement: estimated credit cost follows acquisition filters

The dashboard SHALL show a separate cost-per-modeled-credit-used series calculated as
active paid spend divided by modeled credit used in the active date, platform and source
slice. Only paid sources SHALL enter this panel. It SHALL expose spend, authoritative
install weight and modeled credits in the tooltip.

#### Scenario: Apple Ads is isolated

- **WHEN** the viewer isolates Apple Ads
- **THEN** the new panel uses Apple spend and Apple estimated credit used
- **AND** the existing BigQuery cost panel keeps its product-wide numerator and
  denominators unchanged.
