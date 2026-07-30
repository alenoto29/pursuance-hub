## Context

AppsFlyer is connected for the FR app (Apple Ads and Google Ads integrations live, Meta pending) but has no cost ingestion: ROI360 is not in scope. Native platforms hold spend, impressions, clicks and their own install counts; AppsFlyer holds attributed installs and in-app events (`af_complete_registration`, `credit_used`, `af_purchase`) with revenue. Today the two halves are only readable side by side in two UIs.

`work/growth/paid-profitability/` already merges these sources, but at grain **channel × cohort**, iOS + FR only, with a decision ladder (`not_available → measurement_blocked → hold → test → scale`) and revenue attached to install cohorts. That model answers "should I keep funding this channel"; it cannot answer "what happened on 24 July on campaign X" without breaking its own cohort semantics. Volumes are currently in the single digits of installs per day, so this table is an operational reading, not a statistical one.

Constraints inherited from the surrounding work: Python 3 stdlib only except `openpyxl`; no scheduler, no backend, no network calls; source exports and outputs live outside version control; outputs are aggregate-only and pass a PII scan; roles are never inferred; `media_source_raw` is never falsified (ADR 2026-07-10, revision 2026-07-13).

## Goals / Non-Goals

**Goals:**
- One daily fact table at grain day × platform × channel × campaign covering iOS and Android in France, combining native cost with AppsFlyer attribution and events.
- `cost_per_credit_used` per day — the cost per unit of inventory consumed — computable with the data available today.
- Explicit, non-silent handling of every gap: missing export, unjoined cost row, unjoined attribution row, native-vs-attributed install divergence, off-catalogue purchase price.
- A standalone dashboard that replaces the daily AppsFlyer panels currently read by hand, plus a full-grain CSV for ad-hoc pivots.
- Reproducible from exports alone: same inputs, same outputs, no hidden state.

**Non-Goals:**
- No verdicts, recommendations, or campaign actions — those stay in `paid-profitability`.
- No cohort/LTV analysis, no D7/D30/D90 maturity in this table.
- No incrementality claims: attributed performance is not incremental performance.
- No net profitability: store fees, refunds, taxes, and variable costs are out of reach; all revenue is gross.
- No automation, scheduling, API pulls, or ROI360 replacement; exports stay manual.
- No modification of `paid-profitability`.

## Decisions

### D1 — Separate project rather than a stage inside `paid-profitability`
`paid-daily/` is its own project with its own config, module, tests, and outputs. The two pipelines answer different questions on incompatible grains, and mixing cohort rows with activity-date rows in one artifact set is the single most likely source of a misread number.
*Alternative rejected:* a fourth stage inside `paid-profitability` — cheaper (one ingest, one privacy gate) but it puts two contradictory definitions of "revenue for a day" behind one command.
*Accepted cost:* duplicated Apple workbook parser, AppsFlyer dedup, and privacy scan. When Meta or Product/BI arrives, two places need updating. Duplication is copied deliberately, not imported, to keep the projects independently changeable.

### D2 — Event-date (activity) grain
Installs are placed on their attribution date; events and revenue on the date the event fired. This matches the AppsFlyer dashboard panels ("actual activity event dates") and keeps past days stable except for late-arriving events.
Consequence, which every output must state: `roas_daily = revenue on day D / spend on day D` mixes users acquired on other days. It is a liquidity reading, not a return on that day's spend.
*Alternative rejected:* cohort-date revenue — analytically correct per euro spent, but it restates history on every run and never reconciles with the AppsFlyer UI, which is the reference everyone else is looking at.

### D3 — Join on `campaign_id`, fallback on normalized name, never fuse on failure
Match native cost rows to AppsFlyer rows with `(date, platform, channel, campaign_id)`. When an ID is absent on either side, fall back to `(date, platform, channel, normalize(campaign_name))` where `normalize` = casefold + strip + collapse whitespace. Unmatched rows are emitted as rows in their own right: a cost row without attribution keeps spend with null attribution metrics and flag `cost_without_attribution`; an attribution row without cost keeps `spend = None` and flag `attribution_without_cost`.
*Alternative rejected:* name-only join (campaign renames rewrite history and fabricate mismatches); dropping unmatched rows (silently loses spend, which is the one number that must always total).

### D4 — `credit_used` from the AppsFlyer event export
`credit_used` fires as an in-app event and is visible in AppsFlyer today, so it carries Media Source and can be attributed to channel/campaign/day. Product/BI remains the eventual authority for `edl_id`, `credit_origin`, and role, but waiting for it means shipping the table without the metric it was built for.
*Accepted limits, stated in every output:* the AppsFlyer count only covers attributed users with an active SDK and consent, so it undercounts versus Product/BI; and `credit_origin` is unknown, so a welcome or referral credit is indistinguishable from a purchased one. `cost_per_credit_used` therefore reads as "spend per credit consumed by acquired users", not as unit economics of sold credits.

### D5 — Closed event set, count and unique users, one cost-per each
Three events only: `af_complete_registration`, `credit_used`, `af_purchase`. Each contributes `<event>_events` (count) and `<event>_users` (distinct users **within the day**), plus `cost_per_<event>` on the count. No generic CPA column: a single CPA hides which action is being bought. Events outside the list are counted in `other_events` so a new event added by Product is visible without changing the schema.
*Note on additivity:* daily unique users do not sum across days. Any period total in the dashboard is computed from the underlying rows, never by summing the daily unique columns.

### D6 — Missing is not zero
`None` means "no data supplied"; `0` means "measured zero". Division by zero yields `None`, never `0` — the same rule the sibling project's tests defend. Non-paid rows carry `spend = None` (there is no cost, not a zero cost), so CPI and ROAS are `None` for them by construction. A channel whose export was not provided appears with `availability = not_available`.

### D7 — `media_source_raw` preserved, folding only in the display column
Every row keeps `media_source_raw` exactly as exported, including empty values. `channel_display` is derived: the three known paid sources map to `Apple Ads`, `Google App Campaigns`, `Meta`; `organic`, `seo`, and empty map to `Organic`; anything else passes through under its raw name with `is_paid = false`. Nothing is dropped, so totals reconcile with the AppsFlyer dashboard, and SEO contribution can be split back out later without re-exporting.
This satisfies ADR 2026-07-10 rev. 2026-07-13: the raw is never falsified, the normalized value is derived.

### D8 — Mandatory `platform` on cost rows, no inference
The canonical cost CSV requires `platform ∈ {ios, android}`. Apple Ads rows are stamped `ios` by the parser. Google Ads exports must be segmented by app/OS. A missing or unrecognised value raises `InputError` at ingest.
*Alternative rejected:* deriving platform from campaign naming conventions — one rename silently moves spend to the wrong OS, and this table exists to expose mismatches, not create them.

### D9 — Mismatch surface: one number plus a closed vocabulary
`install_gap_pct = (installs_native − installs_af) / installs_native` is always computed when both sides exist, and never hidden. Flags come from a fixed vocabulary — `install_gap_high`, `cost_without_attribution`, `attribution_without_cost`, `catalogue_mismatch`, `cost_not_settled`, `platform_ambiguous`, `no_native_export` — with thresholds in config (`install_gap_pct_threshold` default 0.25, `cost_settlement_delay_days` default 3). Native installs and attributed installs differ legitimately: the flag is a prompt to look, not an error.

### D10 — Stateless recomputation plus dated snapshots
Every run rebuilds the whole period from the exports; there is no accumulating store, so double counting is structurally impossible. `outputs/daily_latest.csv|json` are overwritten and `outputs/daily_<run-date>.csv` is kept, making restatements of past days visible by diff. `outputs/` is gitignored — history is local per laptop.

### D11 — Stage layout mirrors the sibling project
`paid_daily.py` holds all logic; `00_ingest.py` … `03_render.py` are thin wrappers; `run_all.py` orchestrates; `.tmp/0N_*.json` are checkpoints; `--config` points at a local manifest with absolute paths outside the repo. Familiar shape, no new conventions to learn, and the checkpoints make a single stage debuggable in isolation.

### D12 — Timezone assumed `Europe/Paris`, unverified
All sources are read as `Europe/Paris` and the assumption is printed in the outputs. This was chosen for simplicity over per-source declaration.
*Open risk, deliberately accepted:* if the AppsFlyer app timezone is UTC, evening events land on the following day while spend does not, producing a systematic one-day skew that no flag will catch. A one-off check of the AppsFlyer app timezone setting closes this; until then the assumption is documented, not proven.

## Risks / Trade-offs

- **Daily ROAS is read as return on that day's spend** → label the column `roas_daily_activity` in the CSV, and repeat the definition in the dashboard next to the number, not only in a footnote.
- **Timezone skew (D12) is invisible** → assumption stated in every output; verify the AppsFlyer app timezone once and record the result in the project README.
- **Single-digit daily volumes make ratios violent** (one purchase moves ROAS by hundreds of percent) → no verdicts in this table; the dashboard shows absolute counts next to every ratio and suppresses ratio display below a configurable minimum denominator.
- **`credit_used` undercount versus Product/BI (D4)** → coverage caveat printed with the metric; when Product/BI lands, add a second column and a delta rather than replacing the AppsFlyer number.
- **Duplicated parsing logic across the two projects (D1)** → accepted; noted in both READMEs so a change to the Apple export format is known to require two edits.
- **Recent days show incomplete spend** (platform settlement) → rows within `cost_settlement_delay_days` are flagged `cost_not_settled` and visually de-emphasised in the dashboard.
- **Manual exports drift** (someone exports without the campaign or platform column) → hard `InputError` at ingest naming the missing column, so failure is loud at the first run rather than silent in the numbers.
- **Campaign IDs missing on one side** → name fallback is casefold-normalized only; if fallback also fails the row survives with a flag, so spend totals stay correct even when the join does not.

## Migration Plan

Greenfield project, nothing to migrate. `paid-profitability/` is untouched and keeps running on its own config. Rollback is deleting `work/growth/paid-daily/`. First run is expected to be sparse — Google Ads campaigns are pending approval and Meta is not yet connected — so the initial acceptance criterion is that missing channels appear as `not_available` rather than as zeros.

## Open Questions

- AppsFlyer app timezone: `Europe/Paris` or UTC? Decides whether D12's assumption holds.
- Does the Google Ads export expose an OS/app segment usable per campaign per day, or does `platform` have to be filled manually at export time?
- Do Google Ads and Apple Ads campaign IDs appear in the AppsFlyer export as `af_c_id`/`Campaign ID` for both channels, or only for one? Decides how often the name fallback is exercised.
- Minimum denominator for displaying ratios — a starting value has to be chosen (proposed: hide CPI/ROAS below 3 installs on the row, show the raw counts regardless).

## Dashboard feedback design — 2026-07-30

- The dashboard payload excludes `user_referral` from presentation only. The
  full-grain CSV/JSON retain it so the analytical source is not silently
  discarded.
- Media-source filters are global multi-select controls. Their selection applies
  before every KPI, chart and summary-table aggregation and composes with date,
  grain and platform filters.
- Source colours are stable by source. Funnel-stage colours use a separate
  palette. Cross-metric ratios use Papernest purple.
- Funnel installs use `installs_af`, not native installs, because registrations,
  inventory users and purchasers are AppsFlyer measures. Week/Month show daily
  averages across measured days rather than claiming cross-day deduplication.
- Install-to-inventory drop is `1 - credit_used unique users / AppsFlyer
  installs`. A grouped-column panel keeps the absolute funnel stages visible
  beside the separate drop line.
- ROI keeps its existing formula but is rendered in units: `3.4` means `340%`.
