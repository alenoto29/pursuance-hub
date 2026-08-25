# Design

## Metric split

Both ratios use paid spend from active paid sources and only dates covered by the
inventory measure. The denominators remain filter-aware across all active sources,
matching the existing dashboard definition:

- inventory unit: `paid spend / sum(credit_used_events)`
- daily-unique inventory user: `paid spend / sum(credit_used_users)`

The second denominator is additive only as daily uniques. Week, month and custom-range
labels must not imply cross-period deduplication.

## Impression sources

Ad impressions stay on the daily fact rows and come from their native platforms.
Store impressions have a separate grain and enter through optional
`sources.store_impressions[]` entries with declared source/platform/timezone. The parser
accepts daily totals only and rejects unsupported breakdown columns rather than risking
double counting. The interactive HTML receives those rows separately from the paid fact
table.

## Honest absence

The panel renders only measured series. Coverage metadata identifies missing store and
Meta inputs. Google Play install clicks, store-listing visitors and App Store product-page
views are not aliases for impressions.
