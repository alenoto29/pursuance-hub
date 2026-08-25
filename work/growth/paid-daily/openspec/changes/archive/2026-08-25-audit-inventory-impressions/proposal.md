# Change: audit paid dashboard and add inventory/impression clarity

## Why

The Paid EDL dashboard is now read by executive stakeholders. Its data lineage,
metric names and missing-source semantics must therefore be understandable without
reconstructing the pipeline from code. The current dashboard exposes one ambiguous
"cost per inventory" ratio and no impression view, while some coverage metadata and
project documentation no longer reflect the daily Partners-report architecture.

## What changes

- Add one canonical dashboard memory describing objectives, state, source-of-truth
  ownership, formulas, known gaps and the safe modification/update workflow.
- Expose two different ratios: paid cost per `credit_used` event (inventory unit) and
  paid cost per daily-unique `credit_used` user.
- Add an impressions panel using native ad-platform impressions and an explicit
  optional contract for store impressions. Missing Meta, Google Play or App Store
  inputs remain unavailable, never zero and never substituted with clicks/visitors.
- Correct stale coverage metadata and remove zero-only AppsFlyer sentinel rows whose
  literal source is `None`.
- Reduce duplicated/stale project documentation and protect each correction with tests.

## Out of scope

- No new backend, database, API credentials or Cloudflare configuration.
- No cohort/incrementality verdicts.
- No approximation of missing impression data.
- No cross-day user deduplication: the available denominator is the sum of daily-unique
  users, not a unique-user count across the whole selected period.
