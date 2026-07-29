## ADDED Requirements

### Requirement: Daily fact table grain
The pipeline SHALL produce one fact row per unique combination of `date`, `platform`, `channel_display`, and `campaign_key`, where `campaign_key` is the campaign ID when available and the normalized campaign name otherwise. No two rows in an output SHALL share the same combination.

#### Scenario: Two campaigns on the same day and platform
- **WHEN** Apple Ads reports spend on 2026-07-24 for campaign IDs 111 and 222, both iOS
- **THEN** the output contains exactly two rows for 2026-07-24 / ios / Apple Ads, one per campaign ID

#### Scenario: Same campaign across two platforms
- **WHEN** a Google Ads campaign name appears with `platform = ios` and with `platform = android` on the same date
- **THEN** the output contains two distinct rows, one per platform, and their spend is never summed into a single row

### Requirement: Event-date semantics
The pipeline SHALL place installs on their attribution date and events and revenue on the date the event occurred. It SHALL NOT reattach event revenue to the install cohort date.

#### Scenario: Purchase occurs after install
- **WHEN** a user is attributed as an install on 2026-07-15 and fires `af_purchase` on 2026-07-22
- **THEN** the install is counted on the 2026-07-15 row and the purchase and its revenue are counted on the 2026-07-22 row

#### Scenario: Daily ROAS is labelled
- **WHEN** an output presents daily return on ad spend
- **THEN** it is named `roas_daily_activity` and is accompanied by the statement that it mixes users acquired on other days and is not a cohort ROAS

### Requirement: Scope filter
The pipeline SHALL restrict attributed rows to `Country Code = FR` and to platforms `ios` and `android`. Rows outside the scope SHALL be excluded and counted in a quality counter reported with the outputs.

#### Scenario: Non-FR install
- **WHEN** the AppsFlyer export contains an install with `Country Code = IT`
- **THEN** the install does not appear in any fact row and the excluded-row counter increases by one

### Requirement: Media source is preserved and separately displayed
Every fact row SHALL carry `media_source_raw` exactly as supplied by the export, including empty values, and a derived `channel_display`. The derivation SHALL map the known paid sources to `Apple Ads`, `Google App Campaigns`, and `Meta`; SHALL map `organic`, `seo`, and empty to `Organic`; and SHALL pass any other value through under its raw name. The pipeline SHALL NOT overwrite, blank, or normalize `media_source_raw`.

#### Scenario: seo folded for display only
- **WHEN** the export contains installs with media source `seo` and installs with media source `Organic` on the same day and platform
- **THEN** both rows carry their own `media_source_raw` values and both carry `channel_display = Organic`

#### Scenario: Unknown media source appears
- **WHEN** the export contains a media source that is neither a known paid channel nor an organic value
- **THEN** a row is emitted with that raw value as `channel_display` and `is_paid = false`, and the row is not dropped

### Requirement: Non-paid rows carry no cost
Rows whose `is_paid` is false SHALL have `spend = None`, and every cost-derived metric on those rows SHALL be `None`. The pipeline SHALL NOT write `0` as the spend of a non-paid row.

#### Scenario: Organic row metrics
- **WHEN** an Organic row has 6 installs and no cost source
- **THEN** `spend`, `cpi`, `roas_daily_activity`, and every `cost_per_*` field on that row are `None`, while installs, events, and revenue are populated

### Requirement: Cost and attribution join
The pipeline SHALL join native cost rows to attributed rows on `date`, `platform`, `channel`, and campaign ID; when a campaign ID is absent on either side it SHALL fall back to the casefolded, whitespace-collapsed campaign name. Rows that fail to join SHALL be emitted individually and flagged, never merged into another row and never discarded.

#### Scenario: Successful join by campaign ID
- **WHEN** a cost row and an attributed row share date, platform, channel, and campaign ID
- **THEN** one fact row carries both the cost metrics and the attribution metrics

#### Scenario: Cost without attribution
- **WHEN** a cost row has no matching attributed row
- **THEN** a fact row is emitted with the spend and delivery metrics, `None` for attribution metrics, and the flag `cost_without_attribution`

#### Scenario: Attribution without cost
- **WHEN** a paid attributed row has no matching cost row
- **THEN** a fact row is emitted with the attribution metrics, `spend = None`, and the flag `attribution_without_cost`

### Requirement: Deduplication of attributed records
The pipeline SHALL discard duplicate install records sharing user identifier, install time, and media source, and duplicate event records sharing user identifier, event time, event name, and revenue. Discarded counts SHALL be reported as quality counters.

#### Scenario: Overlapping exports
- **WHEN** two AppsFlyer exports covering overlapping date ranges are supplied
- **THEN** each install and each event is counted once and the duplicate counters report how many records were discarded
