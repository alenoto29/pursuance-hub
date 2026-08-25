# Dashboard metric integrity

## ADDED Requirements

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
on the earliest `finalized` snapshot date. It SHALL NOT expose inventory or owner IDs in
analytical output.

#### Scenario: one inventory has draft and repeated finalized snapshots

- **GIVEN** one ID with a draft row and two finalized snapshots
- **THEN** it contributes one created inventory and one signed inventory.

### Requirement: product totals do not inherit acquisition filters

Inventory created/signed series SHALL be labelled product-wide and SHALL remain independent
of media-source and platform filters because the input provides no attribution join key.

#### Scenario: Apple Ads is isolated

- **WHEN** the user isolates Apple Ads
- **THEN** AppsFlyer funnel stages filter to Apple Ads
- **AND** product-wide created/signed counts remain unchanged for the selected dates.
