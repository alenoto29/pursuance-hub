# naive-blend Specification

## Purpose
TBD - created by archiving change add-pun-naive-blend. Update Purpose after archive.
## Requirements
### Requirement: Per-horizon convex blend with seasonal-naive
The system SHALL support `p50_blend = α_h · p50_model + (1−α_h) · seasonal_naive_7d` at daily level, α_h per horizon from the grid {0.0, 0.1, …, 1.0}, behind config flag `v2.blend_with_naive` (default false).

#### Scenario: α = 1 degenerates to pure model
- **WHEN** α_h = 1.0 for every horizon
- **THEN** blended forecasts equal the pure-model forecasts

#### Scenario: Anti-crossing preserved
- **WHEN** a blended p50 falls outside [p10, p90]
- **THEN** the triplet is re-sorted so p10 ≤ p50 ≤ p90 holds

### Requirement: Out-of-sample α selection
α_h SHALL be selected by minimizing daily MAE on walk-forward origins; reported evaluation MAE SHALL come from 2-fold crossfit by origin (α fit on one fold, scored on the other), never in-sample. Production α SHALL be fit on all origins.

#### Scenario: Crossfit honesty
- **WHEN** the comparison evaluates the blend
- **THEN** every scored prediction uses an α estimated without that prediction's origin

### Requirement: Honest live naive
At live forecast time the naive value for horizon h SHALL be the realized daily PUN at target−7 days (≤ origin for h ≤ 7); when missing, the row SHALL fall back to the pure model p50 with a warning.

#### Scenario: Missing naive value
- **WHEN** pun_daily lacks the target−7d date
- **THEN** that horizon's p50 stays pure-model and a warning is printed

### Requirement: Adoption via comparison protocol
The flag SHALL be enabled only if crossfit-blended mean daily MAE improves over the pure model AND the gate (scored on blended p50) passes all 7 horizons with unchanged thresholds.

#### Scenario: Negative result
- **WHEN** the blend does not improve mean MAE with gate PASS
- **THEN** the flag stays false and numbers are documented honestly

