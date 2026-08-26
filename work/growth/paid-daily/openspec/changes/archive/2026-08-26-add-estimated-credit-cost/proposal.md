## Why

BigQuery measures signed inventories but does not carry acquisition source or device.
AppsFlyer exposes `credit_used` event counts by day, media source and app platform, but
misses a small share of the signed inventories. The existing BigQuery cost panel must
remain product-wide; a separate estimated metric is needed to inspect cost by acquisition
source without presenting the estimate as observed attribution.

## What Changes

- Add the two AppsFlyer `credit_used` daily widget exports, one declared as iOS and one as
  Android, to the required update inputs.
- Treat the widget event count as the observed component of signed inventories.
- Over the common AppsFlyer-widget/BigQuery window, compute the positive residual
  `BigQuery signed inventories - AppsFlyer observed credit_used`.
- Allocate that residual across eligible day × platform × source cells in proportion to
  their install count. Meta and `user_referral` receive no allocation.
- Add a filter-aware `Cost per estimated credit used` panel. Its numerator is spend from
  the active paid sources and its denominator is observed plus allocated credit-used
  events for the active source/platform slice.
- Keep the existing BigQuery signed-inventory and first-time-user panel independent of
  source and platform filters.

## Impact

- `paid_daily.py`: parser, normalized records, deterministic allocation and dashboard
  payload.
- `dashboard.js`: one new panel whose date, grain, platform and source filters apply.
- classifier, manifest and export checklist: two additional required AppsFlyer files.
- tests and dashboard documentation: numerical reconciliation and filter contracts.
