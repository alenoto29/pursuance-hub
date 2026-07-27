## ADDED Requirements

### Requirement: Cohort assignment and maturity
The system SHALL assign paid users to AppsFlyer install-date cohorts and SHALL calculate D7, D30, and D90 maturity relative to an explicit analysis date. It MUST distinguish immature cohorts from cohorts with observed zero conversions.

#### Scenario: D30 cohort is immature
- **WHEN** fewer than 30 days have elapsed since a cohort's final install date
- **THEN** D30 profitability metrics are labeled provisional and cannot independently produce a `scale` verdict

### Requirement: Reliable tracking boundary
The system MUST exclude installs before the configured reliable tracking start date from credit-funnel profitability calculations while retaining eligible native-platform history as acquisition context.

#### Scenario: Historical Apple week predates full tracking
- **WHEN** Apple spend and platform installs exist before the reliable tracking start date
- **THEN** those rows contribute to historical CPI trends but not to gross ROAS or downstream conversion rates

### Requirement: Credit activation metrics
The system SHALL calculate registration rate, `credit_used` users, `credit_used` events, `credit_used` per attributed install, cost per activated user, and time to first credit use. Welcome, referral, and purchased credit origins MUST remain separable.

#### Scenario: User consumes multiple credits
- **WHEN** one attributed user consumes three credits within D30
- **THEN** the system counts one activated user, three credit-use events, and the appropriate origin breakdown without inflating attributed installs

### Requirement: Gross purchase economics
The system SHALL calculate purchasers, purchase events, purchased credits, gross revenue, gross revenue per attributed install, cost per purchaser, cost per purchased credit, and gross ROAS. Gross revenue MUST come from the recorded purchase revenue; the catalogue SHALL map EUR 4.99 to one credit and EUR 19.99 to five credits.

#### Scenario: Gross ROAS calculation
- **WHEN** a mature cohort has EUR 100 in attributed spend and EUR 120 in recorded gross purchase revenue
- **THEN** the system reports gross ROAS of 1.20 and does not label the result net profit

#### Scenario: Catalogue mismatch
- **WHEN** a purchase price or reported credit quantity does not match the configured catalogue
- **THEN** the system preserves recorded gross revenue, marks purchased-credit metrics as requiring review, and does not guess a replacement quantity

### Requirement: Separate direct and strategic ledgers
The system MUST keep gross credit economics separate from agency, landlord, and B2C outcomes. It MUST NOT convert strategic outcomes into EUR without an approved input value.

#### Scenario: Attributed agency becomes validated
- **WHEN** an attributed agency meets the supplied validation outcome within D90 but no approved agency value exists
- **THEN** the system reports the validated-agency count and rate without adding revenue to gross ROAS

### Requirement: Comparable downstream channel analysis
The system SHALL compare Apple Ads, Google App Campaigns, and Meta on the same downstream funnel while retaining channel-specific delivery dimensions and data-availability flags.

#### Scenario: Meta has lower CPI but weaker activation
- **WHEN** Meta CPI is lower than Apple CPI but Meta cost per `credit_used` is higher
- **THEN** the analysis presents both metrics and does not identify Meta as the stronger channel based on CPI alone

### Requirement: Attribution transparency
The system SHALL separate click-through and view-through results when supplied and SHALL use click-through as the primary decision basis until an approved incrementality method exists. Attributed performance MUST NOT be described as causal incrementality.

#### Scenario: Source only supplies total installs
- **WHEN** an Apple report supplies total installs without tap-through/view-through or new-download/redownload splits
- **THEN** the system labels the metric as platform total, excludes it from click-only profitability conclusions, and records the missing breakdown

### Requirement: Evidence-aware channel verdicts
The system SHALL produce `test`, `hold`, `scale`, `stop`, or `measurement_blocked` states using configured evidence thresholds, cohort maturity, data quality, gross ROAS, and credit activation. Gross ROAS of at least 1.0 and observed credit usage are necessary but not sufficient for `scale`.

#### Scenario: Profitable but under-sampled cohort
- **WHEN** gross ROAS is above 1.0 but the configured evidence threshold is unmet
- **THEN** the verdict remains `test` or `hold` and the report states which threshold is missing

#### Scenario: Tracking event is unavailable
- **WHEN** paid purchase data exists but `credit_used` tracking is absent
- **THEN** the verdict is `measurement_blocked` for full funnel validation even if provisional gross ROAS can be displayed

#### Scenario: No decision thresholds are configured
- **WHEN** minimum evidence thresholds are unset
- **THEN** the system MUST NOT issue `scale` or `stop` and MUST report the missing governance input

