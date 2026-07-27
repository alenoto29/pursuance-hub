## Why

Growth needs a reproducible way to decide whether iOS paid acquisition in France can be gross-profitable and scaled across Apple Ads, Google App Campaigns, and Meta. Current evidence is fragmented across an existing Apple Ads weekly workbook, AppsFlyer exports, product data, and business context, so platform CPI alone cannot support a scale decision.

## What Changes

- Add a privacy-safe analytical dataset that normalizes campaign cost, attribution, user role, credit usage, purchases, and downstream strategic outcomes across the three paid channels.
- Add cohort-based funnel analysis from install through registration, `credit_used`, purchase, and repeat usage, with D7, D30, and D90 maturity states.
- Calculate gross revenue, gross ROAS, cost per purchaser, cost per credit used, and channel-level decision signals without inventing net margin, agency ARPU, landlord CM1, or B2C value.
- Keep direct credit economics separate from unmonetized agency, landlord, and B2C outcomes.
- Generate an auditable aggregate dataset, a self-contained HTML dashboard, and a concise Markdown decision report from the same calculations.
- Define the required external tracking contract for `credit_used` and user role while keeping mobile instrumentation outside this change.
- Consume the existing Apple Ads weekly report without modifying it; accept future Google and Meta exports through explicit input contracts.
- Process raw files locally and exclude user/device-level exports and identifiers from committed outputs.
- Exclude campaign creation, budget changes, creative production, bid management, scheduled refreshes, and live deployment.

## Capabilities

### New Capabilities

- `paid-acquisition-data-model`: Validate and normalize Apple Ads, AppsFlyer, future Google/Meta, and product outcome inputs into a privacy-safe cross-channel dataset with explicit source lineage.
- `gross-profitability-analysis`: Calculate cohort funnel, gross revenue, gross ROAS, credit economics, maturity, and evidence-aware test/hold/scale/stop signals without unsupported value assumptions.
- `paid-decision-outputs`: Produce a shared aggregate dataset, static HTML dashboard, and Markdown decision report with consistent metrics, limitations, and channel recommendations.

### Modified Capabilities

None.

## Impact

- Adds a self-contained analytical project under `work/growth/paid-profitability/`.
- Reads the existing Apple Ads weekly workbook and locally supplied AppsFlyer/product exports; it does not overwrite source files.
- Introduces local parsing, validation, cohort aggregation, and static report generation code plus project-level tests and fixtures.
- Requires Product/Data to eventually expose `credit_used`, stable user/agency identifiers, credit origin, purchase linkage, and user role; that instrumentation remains an external dependency.
- Produces only aggregate, non-PII artifacts suitable for repository storage or stakeholder review.
