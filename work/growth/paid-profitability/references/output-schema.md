# Aggregate output schema

`outputs/aggregate_metrics.csv` and `.json` share one channel/cohort metric layer. Key fields: availability, cohort dates, AppsFlyer paid installs, Apple native spend/installs, matched native spend, registration/activation/purchase counts, gross revenue and gross ROAS, D7/D30/D90 maturity, click/view-through installs, verdict, and blockers.

`not_available` means no export was supplied; it is never zero performance. `measurement_blocked` means a required measurement contract (currently `credit_used`) is absent. All revenue and ROAS values are gross-only.
