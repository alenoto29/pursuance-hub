## 1. Project Foundation and Contracts

- [x] 1.1 Add the project README, four-stage script layout, test layout, references, ignored local-input paths, aggregate output paths, and `run_all.py` entry point.
- [x] 1.2 Add a committed example configuration for timezone, EUR currency, analysis date, reliable tracking start, package catalogue, source paths, cost-settlement delay, and unset decision thresholds.
- [x] 1.3 Document canonical input contracts for Apple delivery, AppsFlyer installs/events, canonical Google/Meta costs, Product/BI outcomes, `credit_used`, and user role.
- [x] 1.4 Create privacy-safe synthetic fixtures covering valid inputs, missing optional channels, empty files, missing columns, duplicates, unknown roles, immature cohorts, and catalogue mismatches.

## 2. Input Ingestion and Validation

- [x] 2.1 Implement shared source-manifest, schema-validation, freshness, encoding, type, currency, and actionable error reporting utilities with tests.
- [x] 2.2 Implement a read-only adapter for the existing Apple workbook's `Export report - Manual` sheet and reconcile fixture totals, weekly CPI, and reporting period.
- [x] 2.3 Implement AppsFlyer paid-install and non-organic in-app-event adapters with event-name, attribution, event-revenue, and stable-key validation.
- [x] 2.4 Implement canonical Google App Campaign and Meta cost adapters that mark absent inputs `not_available`; defer native-schema adapters until real samples are supplied.
- [x] 2.5 Implement the Product/BI outcome adapter for credit usage, role, agency identity, validation, clients, and landlord/B2C outcomes, including explicit missing-contract states.

## 3. Canonical Data and Privacy Layer

- [x] 3.1 Implement canonical acquisition-delivery and attributed-event models with original source lineage, channel mapping, Europe/Paris time normalization, and EUR enforcement.
- [x] 3.2 Implement idempotent deduplication and quarantine ambiguous duplicate spend, install, event, and outcome records with quality counters.
- [x] 3.3 Implement reliable-tracking-boundary handling so historical Apple rows remain acquisition context but cannot enter profitability cohorts.
- [x] 3.4 Implement `credit_used` normalization as one event per credit/EDL, origin handling, package/purchase linkage, and the approved EUR 4.99/one-credit and EUR 19.99/five-credit catalogue.
- [x] 3.5 Implement approved role normalization with `unknown` fallback and tests proving that campaign, keyword, and behavior never infer role.
- [x] 3.6 Implement column whitelisting, local-only user joins, identifier removal, and a blocking privacy scan for final aggregate artifacts.

## 4. Cohort and Gross-Profitability Analysis

- [x] 4.1 Implement AppsFlyer install-cohort assignment and D7/D30/D90 maturity, distinguishing immature observations from mature zero conversions.
- [x] 4.2 Implement registration, activated users, credit-use events, credit-origin, time-to-first-credit, cost-per-activated-user, and credit-per-install metrics.
- [x] 4.3 Implement purchaser, purchase-event, purchased-credit, gross-revenue, revenue-per-install, cost-per-purchaser, cost-per-purchased-credit, and gross-ROAS metrics.
- [x] 4.4 Implement catalogue-mismatch warnings that preserve recorded gross revenue while blocking unsupported purchased-credit conclusions.
- [x] 4.5 Implement separate strategic outcome counts/rates for agency, landlord, B2C, and unknown roles without EUR valuation or contribution to gross ROAS.
- [x] 4.6 Implement channel comparison with native delivery context, AppsFlyer cohort denominators, and separate click-through/view-through fields when available.
- [x] 4.7 Implement configurable `test`, `hold`, `scale`, `stop`, and `measurement_blocked` logic that prohibits `scale` without mature cohorts, gross ROAS at least 1.0, observed credit usage, complete tracking, and configured evidence thresholds.

## 5. Shared Outputs

- [x] 5.1 Generate documented aggregate CSV and JSON datasets with cohorts, funnel metrics, gross economics, verdicts, maturity, freshness, quality flags, and source lineage.
- [x] 5.2 Generate a self-contained responsive HTML dashboard from the aggregate layer with executive KPIs, funnel, cohort, channel, gross-economics, strategic-outcome, and data-quality views.
- [x] 5.3 Generate a concise Markdown decision report from the aggregate layer with per-channel verdict, evidence, blockers, caveats, and next reversible action.
- [x] 5.4 Enforce gross-only labels and disclose unavailable fees, refunds, taxes, variable costs, and the difference between attribution and incrementality in dashboard and report.
- [x] 5.5 Implement cross-output reconciliation tests proving that shared metrics and verdicts match across CSV/JSON, dashboard, and report.

## 6. Orchestration and QA

- [x] 6.1 Implement `00_ingest`, `01_normalize`, `02_analyze`, and `03_render` checkpoints plus deterministic user-triggered orchestration with no scheduler or background service.
- [x] 6.2 Add unit and integration tests for malformed/empty inputs, missing channels, duplicate events, timezone boundaries, immature cohorts, zero denominators, price mismatches, missing decision thresholds, and privacy leakage.
- [x] 6.3 Run the current Apple/AppsFlyer snapshot through the pipeline, reconcile platform totals and AppsFlyer cohort counts, and verify that missing `credit_used` produces `measurement_blocked` rather than a false profitability verdict.
- [x] 6.4 Validate output schemas, required HTML sections, closed tags, responsive rendering, identifier absence, source freshness, and deterministic reruns.
- [x] 6.5 Record deviations from this design in throwaway implementation notes and produce the required pre-commit change explanation and quiz for Alessandro.
