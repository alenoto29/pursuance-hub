## 1. Project scaffold

- [x] 1.1 Create `work/growth/paid-daily/` with `paid_daily.py`, stage wrappers `00_ingest.py`–`03_render.py`, `run_all.py`, `references/`, `tests/`, `outputs/`
- [x] 1.2 Write `config.example.json` with `timezone`, `currency`, `run_date`, `date_start`, `date_end`, `catalogue`, `install_gap_pct_threshold` (0.25), `cost_settlement_delay_days` (3), `min_denominator_for_ratios` (3), and a `sources` block with `apple_costs`, `google_costs`, `meta_costs`, `appsflyer_installs`, `appsflyer_events`
- [x] 1.3 Add `.gitignore` entries for `.tmp/` and `outputs/`, and confirm no absolute path or manifest is ever committed
- [x] 1.4 Write `references/input-contracts.md` from the `native-cost-ingestion` spec: required columns per source, mandatory `platform`, where to click in each UI to produce the export
- [x] 1.5 Write `references/output-schema.md`: full column list, `None` vs `0` semantics, flag vocabulary, and the stated limits

## 2. Ingest (stage 00)

- [x] 2.1 Implement `load_config` with EUR-only enforcement and required-key validation
- [x] 2.2 Implement CSV reading with encoding fallback, content-hash fingerprinting, and duplicate-file skipping with a counter
- [x] 2.3 Implement the Apple Ads parser (workbook or CSV) requiring `Campaign ID`, `Campaign Name`, `Date`, `Spend`, `Impressions`, `Taps`, `Installs`; stamp `platform = ios`; map Taps to `clicks`
- [x] 2.4 Implement the canonical Google/Meta cost parser requiring `date`, `campaign_id`, `campaign_name`, `platform`, `spend_eur`, `impressions`, `clicks`, `installs`; raise `InputError` on missing or unrecognised `platform`
- [x] 2.5 Implement the AppsFlyer installs and events readers with their required-column checks
- [x] 2.6 Mark absent sources as `not_available` and write `.tmp/00_ingest.json` with records, lineage, and counters

## 3. Normalize (stage 01)

- [x] 3.1 Implement `channel_display` derivation while preserving `media_source_raw` verbatim, including empty values
- [x] 3.2 Implement the FR + iOS/Android scope filter with an excluded-row counter
- [x] 3.3 Implement install and event deduplication with their counters
- [x] 3.4 Implement `campaign_key` (campaign ID, else casefolded whitespace-collapsed name) on both the cost side and the attribution side
- [x] 3.5 Bucket installs and events to their dates: installs on attribution date, events on event date
- [x] 3.6 Map purchase revenue to catalogue credits, flagging off-catalogue prices without discarding revenue
- [x] 3.7 Write `.tmp/01_normalize.json`

## 4. Analyze (stage 02)

- [x] 4.1 Build the join on `(date, platform, channel, campaign_key)` and emit unmatched rows on both sides with their flags
- [x] 4.2 Aggregate per row: spend, impressions, clicks, `installs_native`, `installs_af`, event counts and intra-day unique users for the three events, `other_events`, revenue, purchased credits
- [x] 4.3 Implement `safe_div` returning `None` on a zero or missing denominator, and derive `cpi`, `cost_per_registration`, `cost_per_credit_used`, `cost_per_purchase`, `roas_daily_activity`, `revenue_per_install`
- [x] 4.4 Compute `install_gap_pct` only when both counts exist
- [x] 4.5 Apply the closed flag vocabulary using config thresholds, including `cost_not_settled` relative to `run_date`
- [x] 4.6 Force `spend = None` and all cost metrics to `None` on non-paid rows
- [x] 4.7 Write `.tmp/02_analyze.json` with rows, counters, lineage, and the assumptions block
- [x] 4.8 Verify no verdict or recommendation field exists anywhere in the output

## 5. Render (stage 03)

- [x] 5.1 Write `outputs/daily_latest.csv` with a fixed column order, and `outputs/daily_<run-date>.csv` as the snapshot
- [x] 5.2 Write `outputs/daily_latest.json` with rows, metadata, counters, lineage, and machine-readable limits
- [x] 5.3 Build `outputs/dashboard.html` as a self-contained page: iOS installs by source, Android installs by source, spend vs revenue, events per day, and the full filterable table
- [x] 5.4 Apply ratio suppression below `min_denominator_for_ratios` in the dashboard only, keeping computed values in CSV and JSON
- [x] 5.5 Mark `cost_not_settled` rows as provisional and surface flags on each row
- [x] 5.6 Print the limits in the page body next to the numbers: gross revenue, attribution is not incrementality, `roas_daily_activity` is not cohort ROAS, `credit_used` undercount and missing `credit_origin`, `Europe/Paris` assumption
- [x] 5.7 Implement `privacy_scan` over every written file and fail the run on any identifier match

## 6. Tests

- [x] 6.1 Zero denominator returns `None`, never `0`
- [x] 6.2 Non-paid row has `spend = None` and `None` for every cost metric
- [x] 6.3 `media_source_raw` survives normalization unchanged while `seo` and `Organic` both display as `Organic`
- [x] 6.4 Cost without attribution and attribution without cost each produce a flagged row, and total spend is preserved across the join
- [x] 6.5 Missing `platform` on a cost row raises `InputError`
- [x] 6.6 Duplicate installs and duplicate events are counted once
- [x] 6.7 Off-catalogue price preserves revenue, sets credits to `None`, and flags `catalogue_mismatch`
- [x] 6.8 Event count and intra-day unique users diverge correctly when one user fires the same event repeatedly
- [x] 6.9 `install_gap_high` respects the configured threshold and is absent when one side is missing
- [x] 6.10 `privacy_scan` blocks an output containing a forbidden identifier
- [x] 6.11 Rerunning on identical inputs produces identical rows

## 7. First real run and documentation

- [x] 7.1 Pull the five exports (Apple Ads, Google Ads, AppsFlyer installs, AppsFlyer events, Meta when live) at campaign × day grain into a local folder outside the repo
- [x] 7.2 Create `.tmp/manifest.local.json` from the example and run `python3 run_all.py --config .tmp/manifest.local.json`
- [ ] 7.3 Reconcile installs and events per day against the AppsFlyer dashboard for the same period, and record any residual difference in the README instead of forcing the numbers to match
- [ ] 7.4 Check the AppsFlyer app timezone setting and record the result in the README; if it is not `Europe/Paris`, raise the one-day skew as a follow-up change
- [x] 7.5 Write `README.md`: purpose, how it differs from `paid-profitability`, the five exports, the commands, and the known limits
- [x] 7.6 Add `paid-daily/` to the structure table and gotchas in `work/growth/CLAUDE.md`, noting the duplicated Apple parser shared in spirit with `paid-profitability`

## 8. EDL dashboard feedback round — 2026-07-30

- [x] 8.1 Update title and source-provenance lede; replace the ambiguous Blended CPI label with a stated Paid CPI formula
- [x] 8.2 Add global source toggles and exclude `user_referral` from the shared dashboard payload only
- [x] 8.3 Define stable source, event and mixed-ratio colour tokens
- [x] 8.4 Render ROI as a decimal unit rather than a percentage
- [x] 8.5 Add AppsFlyer installs to the unique-user funnel and render grouped columns
- [x] 8.6 Add the install-to-inventory drop line using `credit_used_users`
- [x] 8.7 Rewrite cost-per-inventory copy and keep its numerator and denominator filter-aware
- [x] 8.8 Add a visible AppsFlyer-style media-source summary table
- [x] 8.9 Add regression tests and verify desktop/mobile interactions
- [x] 8.10 Regenerate, deploy to the existing protected Pages project and verify both production URLs
- [x] 8.11 Add paid cost per registration to the KPI strip, time-series panel and source summary table
- [x] 8.12 Change Week and Month funnel and Product/BI count series from daily averages to sums
- [x] 8.13 Add regression tests for the new cost formula and aggregation semantics
- [x] 8.14 Regenerate the dashboard and visually verify Day, Week and Month

## 9. Reconciliation refresh — 2026-10-06

- [x] 9.1 Audit source coverage, output identity, browser aggregates and BQ control totals
- [x] 9.2 Reject non-daily Apple exports and ingest multiple campaigns without native/AF double count
- [x] 9.3 Exclude SDK test traffic and preserve unknown purchased credits
- [x] 9.4 Implement metric-specific event windows and aligned registration/ROI coverage
- [x] 9.5 Generate aggregate BQ cohort and source-funnel reports from one run and cutoff
- [x] 9.6 Merge source history through 4 October; retain Google iOS unchanged with explicit user-authorized 3-install exception
- [x] 9.7 Run regression suite, end-to-end pipeline and source/browser reconciliation
- [x] 9.8 Update canonical documentation, comprehension quiz and deploy all three pages with six Access redirects
