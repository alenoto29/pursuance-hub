# Paid profitability analysis

Manual, local-only analysis of iOS paid acquisition in France. It uses native platform delivery for spend, AppsFlyer for attributed cohorts/events, and Product/BI for credit usage, role, and strategic outcomes.

Run `python3 run_all.py --config .tmp/manifest.local.json`. Source exports stay outside the repository; `.tmp/` contains transient user-level checkpoints. Versioned files in `outputs/` are aggregate-only and pass a PII scan.

Stages: `00_ingest` validates and fingerprints immutable inputs; `01_normalize` maps delivery and attributed events; `02_analyze` creates cohort metrics/verdicts; `03_render` writes CSV, JSON, dashboard, and report. There is no scheduler, backend, campaign action, or mobile instrumentation.

Current data caveat: `credit_used` and Product/BI role/outcomes are not supplied, therefore full-funnel profitability is `measurement_blocked`. Apple `Installs (Total)` is a native delivery metric; AppsFlyer paid installs are the cohort denominator and may differ.
