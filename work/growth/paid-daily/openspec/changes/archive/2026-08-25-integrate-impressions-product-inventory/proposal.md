# Change: integrate native impressions and product inventory activity

## Why

The dashboard has now received the missing Meta, Google Play and App Store impression
exports plus a BigQuery inventory snapshot. It must ingest them without double counting
Apple Ads or exposing product identifiers, and show inventories created and signed next
to the existing AppsFlyer funnel users.

## What changes

- Ingest Meta spend, impressions and link clicks at campaign × day after aggregating its
  device breakdown; replace overlapping manual Meta iOS estimates.
- Ingest Google Play total impressions by summing its mutually exclusive traffic-source
  columns and accept the App Store export preamble.
- Aggregate BigQuery inventory snapshots by inventory ID into daily created and signed
  counts, with no IDs in analytical outputs.
- Add created and signed product-wide series to the funnel chart and state that acquisition
  source/platform filters do not apply to them.
- Update source contracts, coverage, update workflow and tests.

## Out of scope

- No media-source attribution for BigQuery inventories: the supplied export has no join key.
- No use of Apple Ads ad-group impressions when the campaign export already carries the
  identical rows.
- No use of Meta `Results` as installs while its result indicator is blank.
