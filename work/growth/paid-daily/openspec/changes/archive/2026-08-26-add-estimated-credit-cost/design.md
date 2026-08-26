## Decisions

### D1 — Observed stays separate from estimated

Every estimated row carries `credit_used_observed`, `credit_used_allocated` and
`credit_used_estimated`. The final value is their sum; the estimate never overwrites the
AppsFlyer observation.

### D2 — One stable allocation over the common measured window

The residual is calculated once over the intersection of widget coverage, BigQuery
coverage and `date_end`. It is distributed across every eligible day × platform × source
cell by that cell's share of installs over the same window. This preserves the BigQuery
period total and makes estimates stable when a viewer changes dashboard filters.

Paid install weights use the dashboard's authoritative `installs` field (native where
available); Organic uses AppsFlyer installs. Cells with zero or unavailable installs get
no allocation.

### D3 — Meta and referral are excluded

Meta receives no part of the residual, as explicitly decided by Alessandro on
2026-08-26. `user_referral` remains excluded from the shared dashboard and also receives
no allocation. The denominator may include observed Organic credits, but Organic spend
remains unavailable.

### D4 — Positive residual only

If AppsFlyer observations equal or exceed BigQuery signed inventories, the allocated
component is zero and a quality flag explains that no missing inventory was estimated.
Observed AppsFlyer events are never reduced.

### D5 — Fractional estimates are intentional

Proportional allocation may create fractional credit estimates. The dashboard formats
the observed and allocated components with decimals and uses the unrounded values in the
cost ratio. Rounding allocations to integers would make the result order-dependent.

## Data grain and formula

For the common window `W` and eligible cells `E`:

`gap = max(0, sum(BigQuery signed in W) - sum(AppsFlyer credit_used observed in W))`

`allocated_cell = gap * installs_cell / sum(installs for E in W)`

`estimated_cell = observed_cell + allocated_cell`

For the active dashboard slice:

`cost_per_estimated_credit = active paid spend / active estimated credit_used`
