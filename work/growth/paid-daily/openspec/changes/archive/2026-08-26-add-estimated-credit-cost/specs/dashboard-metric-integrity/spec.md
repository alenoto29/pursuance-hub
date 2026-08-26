## ADDED Requirements

### Requirement: estimated credit-used attribution remains auditable

The pipeline SHALL preserve AppsFlyer `credit_used` event counts as the observed
component and SHALL expose the allocated residual separately. The estimated component
SHALL equal observed plus allocated and SHALL reconcile to BigQuery signed inventories
over the common measured window when BigQuery is not below AppsFlyer.

#### Scenario: six signed inventories are missing from AppsFlyer

- **GIVEN** BigQuery reports 117 signed inventories and AppsFlyer observes 111 credit-used
  events over the common window
- **WHEN** the pipeline estimates attributed credit use
- **THEN** the allocated component totals 6
- **AND** the estimated component totals 117.

### Requirement: residual allocation follows install share

The pipeline SHALL allocate the positive residual across day × platform × source cells
in proportion to authoritative installs in the same common window. Paid channels SHALL
use native installs where available and Organic SHALL use AppsFlyer installs. Meta and
`user_referral` SHALL receive zero allocated residual.

#### Scenario: Meta has installs

- **GIVEN** Meta has native installs in the common window
- **WHEN** the residual is allocated
- **THEN** Meta receives zero allocated credit used
- **AND** its installs are excluded from the allocation weight total.

### Requirement: estimated credit cost follows acquisition filters

The dashboard SHALL show a separate cost-per-estimated-credit-used series calculated as
active paid spend divided by observed plus allocated credit used in the active date,
platform and source slice. It SHALL expose spend, observed credits, allocated credits and
estimated credits in the tooltip.

#### Scenario: Apple Ads is isolated

- **WHEN** the viewer isolates Apple Ads
- **THEN** the new panel uses Apple spend and Apple estimated credit used
- **AND** the existing BigQuery cost panel keeps its product-wide numerator and
  denominators unchanged.
