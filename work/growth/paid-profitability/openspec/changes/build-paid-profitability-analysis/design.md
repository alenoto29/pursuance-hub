## Context

The available acquisition evidence is split between an existing Apple Ads weekly workbook, AppsFlyer install/event exports, and product or business data that is not yet available in a stable analytical contract. Apple Ads is the only channel with historical campaign data; Google App Campaigns and Meta are in scope but do not yet have campaign exports. The first implementation must therefore produce useful Apple analysis, expose measurement gaps honestly, and accept later channel inputs without pretending that absent data equals zero performance.

The decision audience is Growth and its manager. The system must answer whether a channel is ready to test, hold, scale, or stop, while preserving the distinction between direct credit economics and strategic agency/landlord/B2C outcomes. Raw AppsFlyer files can contain device identifiers, customer identifiers, and IP addresses, so processing must remain local and committed artifacts must be aggregate-only.

## Goals / Non-Goals

**Goals:**

- Build a deterministic, rerunnable local analysis for iOS acquisition in France.
- Reconcile native-platform cost/delivery data with AppsFlyer attribution and product outcomes.
- Measure a common funnel across Apple Ads, Google App Campaigns, and Meta.
- Calculate gross profitability without unsupported net-margin or downstream-value assumptions.
- Make cohort maturity, missing inputs, attribution differences, and uncertainty visible.
- Generate one aggregate dataset that drives both a static dashboard and a decision report.

**Non-Goals:**

- Launch, edit, pause, bid, or allocate budget to advertising campaigns.
- Modify the existing Apple Ads weekly workbook.
- Implement mobile SDK events or Product/Data pipelines.
- Automate a weekly schedule or deploy a live application.
- Infer user role or assign monetary value to agencies, landlords, or B2C outcomes.
- Calculate net profit, because store fees, refunds, taxes, and variable costs are unavailable.

## Decisions

### 1. Use a four-stage local batch pipeline

Implement `00_ingest`, `01_normalize`, `02_analyze`, and `03_render`, orchestrated by `run_all.py`. Each stage writes an inspectable checkpoint under `.tmp/`, and the final stage writes only aggregate outputs.

This is preferred over a database or service because refreshes are user-triggered, data volume is small, and no live serving requirement exists. Four stages also keep the pipeline below the repository's long-pipeline checkpoint threshold while retaining clear failure boundaries.

### 2. Define explicit source authority and canonical grains

Native ad-platform exports are authoritative for spend, impressions, taps/clicks, and platform delivery. AppsFlyer is authoritative for cross-channel paid attribution and attributed in-app events. Product/BI data is authoritative for credit consumption, role, agency identity, and downstream outcomes when supplied.

Normalize these inputs into two internal grains:

- acquisition delivery by date/channel/campaign/ad group/keyword or placement;
- attributed user event by user/cohort/event timestamp.

Join user-level records only inside local checkpoints. Final datasets aggregate by cohort and channel and contain no raw identifiers.

### 3. Require a manifest instead of hard-coded laptop paths

A project configuration file defines input paths, canonical timezone (`Europe/Paris`), currency (`EUR`), reliable tracking start date, package catalogue, and decision thresholds. Missing optional Google or Meta inputs produce an explicit `not_available` channel state. Missing mandatory fields produce an actionable validation error rather than silent coercion.

The current Apple workbook remains read-only. Future Google and Meta raw schemas will use dedicated adapters once real samples exist; until then, the system accepts a documented canonical cost export and reports the native adapter as pending.

### 4. Model credit activation separately from purchase revenue

`credit_used` is one event per consumed credit/EDL and is the primary D7 activation signal. Its required properties include stable user IDs, `edl_id`, credit origin (`welcome`, `referral`, or `purchased`), event time, role, and purchase/package linkage when applicable.

Purchase revenue is recognized at `af_purchase`. The catalogue maps EUR 4.99 to one purchased credit and EUR 19.99 to five purchased credits, while the recorded `af_revenue` remains the gross-revenue source of truth. Price/catalogue mismatches generate warnings instead of guessed corrections.

### 5. Use cohort maturity and separate value ledgers

Assign paid users to the channel and install-date cohort reported by AppsFlyer, excluding pre-tracking cohorts from profitability calculations. Calculate:

- D7 activation: registration and at least one `credit_used`;
- D30 direct economics: purchasers, purchases, purchased credits, gross revenue, repeat usage, and gross ROAS;
- D90 strategic outcomes: agency validation, clients, landlord/B2C outcomes, and other counts when available.

Direct credit economics and strategic outcomes remain separate. Strategic counts carry no EUR value until an approved ARPU/CM1/CM3 input exists.

### 6. Make scale eligibility conservative and configurable

Gross profitability requires gross ROAS of at least 1.0 plus evidence of real credit usage. A channel cannot receive a `scale` verdict when tracking is incomplete, the relevant cohort is immature, required evidence thresholds are unset, or required funnel events are missing.

The pipeline supports `test`, `hold`, `scale`, `stop`, and `measurement_blocked`, but only applies configured sample/spend thresholds. It does not invent a universal minimum sample. Click-through and view-through attribution are shown separately when available; click-through is the primary decision basis until incrementality is validated.

### 7. Drive all outputs from one aggregate metric layer

The analyzer writes canonical aggregate CSV/JSON with metric definitions, maturity, freshness, and quality flags. The HTML dashboard and Markdown report read only this layer. This prevents the dashboard and report from developing independent calculations.

The dashboard is static and self-contained. The report gives a short verdict per channel, supporting evidence, blockers, and next action. Neither output performs campaign changes.

### 8. Enforce privacy by data minimization

Adapters whitelist required columns and discard IP, advertising/device IDs, and unrelated free text after local joins. Raw exports and user-level checkpoints remain under ignored local paths. A final QA scan blocks publication if a forbidden identifier field or identifier-like value reaches an aggregate output.

## Risks / Trade-offs

- **Missing `credit_used` or role events** → Mark profitability/segmentation as measurement-blocked and show the required external data contract; do not substitute EDL completion or campaign intent.
- **Apple platform installs differ from AppsFlyer first launches** → Preserve both metrics with explicit definitions and never use Apple `Installs (Total)` as the paid cohort denominator.
- **Sparse early cohorts create volatile ROAS** → Show cohort size and maturity, enforce configured evidence gates, and distinguish screening signals from validated scale decisions.
- **Google/Meta native export schemas are not yet known** → Implement and test the canonical contract first, then add thin native adapters only after samples arrive.
- **Late cost allocation in Google placements** → Record source freshness and prevent a final verdict for unsettled periods.
- **Unknown user roles limit segment conclusions** → Retain `unknown` as a first-class role and prohibit behavioral inference.
- **Gross ROAS can overstate net profitability** → Label all economic metrics as gross and list unavailable fees, refunds, taxes, and variable costs in every decision output.
- **Attribution is not incrementality** → Label attributed outcomes accurately and avoid causal claims until an incrementality design is separately approved.

## Migration Plan

1. Add the project configuration, input contracts, and synthetic fixtures without moving existing source files.
2. Implement Apple workbook and AppsFlyer adapters, then validate against the current local snapshot.
3. Implement normalization, cohort analysis, and privacy checks.
4. Generate the aggregate dataset, dashboard, and report for the current snapshot.
5. Add canonical Google and Meta input support; add native adapters only when real exports are supplied.
6. Keep the previous generated output until the new run passes reconciliation and QA; rollback is removal of the new self-contained directory because no existing system is mutated.

## Open Questions

- What exact date will Product/Data certify as the first fully reliable `credit_used` and identity-matching date?
- What native column schemas will the first Google App Campaign and Meta exports contain?
- Which Product/BI export will provide `credit_used`, role, agency validation, and landlord/B2C outcomes?
- Which minimum sample, spend, or uncertainty thresholds will Growth approve before a `scale` verdict is allowed?
