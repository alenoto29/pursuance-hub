## ADDED Requirements

### Requirement: Canonical aggregate output layer
The system SHALL generate documented aggregate CSV and JSON outputs containing channel, cohort, funnel, economic, maturity, freshness, and quality fields. The dashboard and report MUST use this aggregate layer rather than recalculate metrics independently.

#### Scenario: Output metrics are regenerated
- **WHEN** a valid analysis run completes
- **THEN** the aggregate CSV/JSON, HTML dashboard, and Markdown report expose identical values for shared metrics

### Requirement: Self-contained decision dashboard
The system SHALL generate a static self-contained HTML dashboard that can be opened locally without a server or network dependency. It MUST provide executive KPIs, funnel progression, cohort maturity, channel comparisons, gross economics, and data-quality status.

#### Scenario: Google and Meta data are unavailable
- **WHEN** the current run contains only Apple and AppsFlyer inputs
- **THEN** the dashboard shows Apple evidence and visibly marks Google and Meta as `not_available` rather than rendering misleading zero-performance charts

### Requirement: Concise decision report
The system SHALL generate a Markdown report with a verdict for each channel, the evidence supporting it, blockers, maturity, source freshness, and the next reversible action. It MUST distinguish observed facts, configured assumptions, and unavailable inputs.

#### Scenario: Apple has acquisition data but no reliable credit event
- **WHEN** Apple spend and attributed installs are available but `credit_used` is missing
- **THEN** the report describes acquisition performance, assigns `measurement_blocked` to full profitability, and names the missing event contract

### Requirement: Gross-only economic labeling
Every output that displays revenue, ROAS, or profitability SHALL label the metric as gross and SHALL disclose that store fees, refunds, taxes, and variable costs are unavailable.

#### Scenario: Gross ROAS exceeds one
- **WHEN** a channel reports gross ROAS above 1.0
- **THEN** no output describes the channel as net-profitable

### Requirement: Source lineage and freshness
The system SHALL record source file identity, reporting period, extraction or modification timestamp, row counts, adapter status, and analysis timestamp without exposing private row content.

#### Scenario: Google costs are unsettled
- **WHEN** the supplied Google export is inside its configured cost-settlement delay
- **THEN** the output marks the period unsettled and prevents a final scale/stop verdict for that period

### Requirement: Output privacy and validation gates
The system MUST validate output schemas, metric reconciliation, HTML structure, missing-data behavior, and absence of forbidden identifiers before publishing final artifacts.

#### Scenario: Degenerate empty input set
- **WHEN** all configured sources are empty or unavailable
- **THEN** the run produces an actionable validation result and MUST NOT publish an apparently valid performance dashboard

#### Scenario: HTML render validation
- **WHEN** the dashboard is generated
- **THEN** automated checks confirm required sections exist, tags are closed, and no source data or identifier is embedded outside approved aggregate fields

### Requirement: User-triggered reproducible refresh
The system SHALL run only when explicitly invoked and SHALL generate deterministic outputs for the same inputs, configuration, and analysis date. It MUST NOT create a scheduler or background service.

#### Scenario: Identical snapshot is rerun
- **WHEN** the same snapshot, configuration, and analysis date are processed twice
- **THEN** analytical values and verdicts are identical, excluding explicitly documented generation metadata

