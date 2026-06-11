# holiday-extended-features Specification

## Purpose
TBD - created by archiving change add-pun-holiday-features. Update Purpose after archive.
## Requirements
### Requirement: Deterministic extended calendar columns
The feature matrix SHALL include deterministic columns `is_bridge`, `days_to_holiday`, `days_from_holiday`, `is_august_weeks` computed from the target's local (Europe/Rome) date with Italian national holidays, identical in training and live origin matrices, with declared minimum lag 0.

#### Scenario: Italian bridge day
- **WHEN** the target date is Monday 2026-06-01 (Tuesday 2026-06-02 is Festa della Repubblica)
- **THEN** `is_bridge` is 1, and on the holiday itself `is_bridge` is 0

#### Scenario: Holiday distance clipping
- **WHEN** the target date is more than 3 days from any holiday
- **THEN** `days_to_holiday` and `days_from_holiday` are clipped at 3

#### Scenario: August shutdown weeks
- **WHEN** the target date falls in ISO weeks 32-34
- **THEN** `is_august_weeks` is 1, otherwise 0

### Requirement: Flag-gated training use
The columns SHALL enter model training only when `v2.holiday_ext_features` is true (default false); the matrix SHALL always contain them.

#### Scenario: Flag off
- **WHEN** `v2.holiday_ext_features` is false
- **THEN** the trained feature set equals the previously adopted set

### Requirement: Adoption via comparison protocol
The flag SHALL be enabled only if a walk-forward comparison on identical matrix and origins shows mean per-horizon daily MAE improvement AND the publication gate passes all 7 horizons with unchanged thresholds.

#### Scenario: Negative result
- **WHEN** the with-features arm does not improve mean MAE with gate PASS
- **THEN** the flag stays false and numbers are documented honestly

