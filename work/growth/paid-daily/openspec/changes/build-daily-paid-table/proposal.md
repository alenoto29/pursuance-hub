## Why

AppsFlyer does not ingest ad cost for the FR app (no ROI360), so attribution and spend live in separate tools and nobody can read cost per install, cost per credit consumed, or ROAS for a given day and campaign. The existing `paid-profitability` pipeline answers a different question — iOS-only, channel-level, cohort-based, decision-oriented — and cannot be stretched to a daily operational table without destroying its cohort semantics. Google Ads campaigns are about to be approved and Meta is about to be connected, so the daily reading has to exist before spend starts flowing.

## What Changes

- New local project `work/growth/paid-daily/`, independent from `paid-profitability/` (which keeps its cohort/verdict role unchanged).
- New manual pipeline that joins native cost exports (Apple Ads, Google Ads, later Meta) with AppsFlyer installs and in-app events into one daily fact table at grain **day × platform × channel × campaign**, iOS and Android, France.
- Event-date (activity date) semantics: installs on attribution date, events and revenue on the date the event happened, mirroring the AppsFlyer dashboard. Daily ROAS is explicitly *not* cohort ROAS.
- Cost/attribution join on `campaign_id` with normalized-name fallback; unmatched rows on either side are preserved and flagged, never merged or dropped.
- Fixed event set: `af_complete_registration`, `credit_used`, `af_purchase`, each reported as event count **and** intra-day unique users, each with its own cost-per metric. No generic "CPA" column.
- `credit_used` sourced from the AppsFlyer event export (not Product/BI), which makes `cost_per_credit_used` — the cost per inventory unit — computable today, with its coverage limit stated in the output.
- Non-paid traffic kept as context rows with `spend = None` (never 0); `media_source_raw` preserved verbatim while `channel_display` folds `seo` into `Organic`.
- Mismatch surface: numeric `install_gap_pct` plus a closed flag vocabulary with thresholds in config.
- Outputs: full-grain CSV, JSON checkpoint, and a standalone `dashboard.html` with charts equivalent to the AppsFlyer panels currently in use.
- Stateless recomputation from exports on every run, plus a dated snapshot so restatements of past days are visible.
- No verdicts, no recommendations, no scheduler, no campaign actions, no mobile instrumentation.

## Capabilities

### New Capabilities
- `daily-paid-fact-table`: the daily grain, its dimensions, the cost↔attribution join, and the rules for missing versus zero values.
- `native-cost-ingestion`: input contracts for Apple Ads, Google Ads, and Meta cost exports, including the mandatory `platform` column and hard failure on missing columns.
- `daily-metrics-and-flags`: derived metrics (CPI, cost-per-event, ROAS, cost per credit) and the closed mismatch-flag vocabulary with configurable thresholds.
- `daily-outputs`: CSV/JSON/dashboard artifacts, dated snapshots, privacy guarantees, and the limits every output must state.

### Modified Capabilities
<!-- None. paid-profitability keeps its own specs and behaviour unchanged. -->

## Impact

- New directory `work/growth/paid-daily/` (pipeline module, stage wrappers, `references/`, `tests/`, `config.example.json`, `outputs/`).
- New manual export routine for Apple Ads and Google Ads at campaign × day grain, with an OS/app segment on the Google side; Meta added when the integration is live.
- `work/growth/CLAUDE.md` gains the new project in the structure table and its gotchas.
- Python 3, stdlib only except `openpyxl` for the Apple workbook. No new services, no database, no network calls.
- Source exports and `outputs/` stay outside version control; nothing user-level is committed.
- Assumption carried from the grill: all sources are read as `Europe/Paris`. Worth a one-off check of the AppsFlyer app timezone, since at daily grain a mismatch silently shifts evening events to the next day.

## Feedback addendum — 2026-07-30

The shared dashboard SHALL incorporate the accepted EDL review round without
changing the fact-table grain or source-of-truth rules. The round adds
media-source toggles, clearer source provenance, stable semantic colours, ROI in
unit form, an AppsFlyer-style source table, and a unique-user funnel view with
both grouped columns and install-to-inventory drop.

## Dashboard aggregation fix — 2026-09-01

The shared dashboard SHALL add paid cost per registration, calculated from native
paid spend and AppsFlyer paid registration users on activity date. Week and Month
views SHALL show sums for additive count metrics; ratios SHALL continue to be
recalculated from the summed numerator and denominator rather than averaged.

## Reconciliation refresh — 2026-10-06

Following the complete audit and user-supplied exports, the dashboard SHALL support
multiple daily Apple campaigns without adding attributed installs to native delivery.
SDK test traffic SHALL be excluded. Event coverage SHALL be metric-specific: missing
purchase exports remain unknown. Generated source-funnel and BQ cohort pages SHALL
share the Daily run and 2026-10-04 cutoff, with explicit population reconciliation.
User-confirmed purchases with unknown attribution SHALL remain separate from AF
attributed revenue and ROI. The refresh SHALL preserve historical source observations
outside replacement windows and reconcile Google daily/period delivery before deploy.
