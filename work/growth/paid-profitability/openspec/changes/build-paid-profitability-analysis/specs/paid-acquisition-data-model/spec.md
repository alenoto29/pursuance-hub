## ADDED Requirements

### Requirement: Manifest-driven immutable inputs
The system SHALL accept source paths and analytical settings through project configuration and SHALL read source files without modifying or relocating them. The configuration MUST define canonical timezone, currency, reliable tracking start date, package catalogue, and decision-threshold state without relying on laptop-specific absolute paths in committed files.

#### Scenario: Read the existing Apple weekly workbook
- **WHEN** a valid path to the Apple Ads weekly workbook is supplied
- **THEN** the system reads the `Export report - Manual` data as a native-platform delivery source and leaves the workbook byte-for-byte unchanged

#### Scenario: Missing optional channel input
- **WHEN** no Google or Meta export is supplied
- **THEN** the system marks that channel `not_available` rather than recording zero spend or zero conversions

### Requirement: Explicit source authority
The system MUST use native ad-platform data for spend and delivery, AppsFlyer for cross-channel attribution and attributed in-app events, and Product/BI data for credit usage, role, agency identity, and downstream outcomes. The system SHALL preserve source-specific metric names when definitions are not equivalent.

#### Scenario: Apple total installs differ from AppsFlyer installs
- **WHEN** Apple `Installs (Total)` and AppsFlyer attributed first launches differ for the same period
- **THEN** the system stores both values with their source definitions and uses AppsFlyer attributed installs as the paid cohort denominator

### Requirement: Validated canonical schemas
The system SHALL validate required columns, data types, currency, dates, and event names before normalization. A missing mandatory field MUST stop the affected adapter with an actionable message; an unknown optional field MUST NOT silently change a calculated metric.

#### Scenario: Required spend field is absent
- **WHEN** an acquisition cost input lacks its required spend field
- **THEN** the adapter fails validation and names the source, missing field, and expected contract

#### Scenario: Empty valid export
- **WHEN** a structurally valid export contains no records
- **THEN** the system records `no_rows` for that source and continues only where downstream calculations remain valid

### Requirement: Canonical attribution and event model
The system SHALL normalize acquisition delivery by date, channel, campaign, ad group, and available keyword or placement. It SHALL normalize attributed user events by install cohort, event time, channel, campaign, event name, role, credit metadata, and gross revenue.

#### Scenario: Cross-channel event normalization
- **WHEN** Apple, Google, or Meta paid events arrive through AppsFlyer with different source labels
- **THEN** the system maps them to canonical channel names while retaining original source and campaign identifiers for audit

### Requirement: Credit usage data contract
The system SHALL define `credit_used` as one event for one consumed credit and one EDL. The event contract MUST include stable join identifiers, `edl_id`, event time, credit origin, user role, and purchase/package linkage when the credit was purchased.

#### Scenario: Five-credit package usage
- **WHEN** a user purchases a five-credit package and later consumes three credits
- **THEN** the normalized event dataset contains one purchase with five purchased credits and three distinct `credit_used` events linked to that package when linkage is available

#### Scenario: Welcome credit usage
- **WHEN** a user consumes a welcome credit without a purchase
- **THEN** the event counts toward activation and carries zero attributed purchase revenue

### Requirement: Role handling without inference
The system MUST support `agency`, `landlord`, `b2c`, and `unknown` roles and MUST NOT infer role from campaign, keyword, creative, or behavior.

#### Scenario: Role is unavailable
- **WHEN** an event or user record has no approved role value
- **THEN** the system assigns `unknown` and excludes that record from role-specific conclusions while retaining it in overall totals

### Requirement: Idempotent deduplication
The system SHALL use stable source keys to prevent duplicate imports and duplicate events from inflating spend, credit usage, purchases, or revenue. Ambiguous duplicates MUST be quarantined and reported.

#### Scenario: Same AppsFlyer event appears twice
- **WHEN** two input rows share the same source event identifier and payload
- **THEN** the normalized dataset contains one event and the quality report records one duplicate

### Requirement: Privacy-safe outputs
The system MUST restrict user/device-level joins to ignored local checkpoints and MUST exclude IP addresses, advertising IDs, device IDs, raw customer IDs, and raw user-level rows from final outputs.

#### Scenario: Forbidden identifier reaches output layer
- **WHEN** a final aggregate artifact contains a forbidden identifier column or identifier-like raw value
- **THEN** publication fails and identifies the offending artifact and field

