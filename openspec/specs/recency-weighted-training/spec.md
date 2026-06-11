# recency-weighted-training Specification

## Purpose
TBD - created by archiving change add-pun-recency-weights. Update Purpose after archive.
## Requirements
### Requirement: Exponential recency sample weights, flag-gated
Model training SHALL support per-row exponential recency weights `w = 0.5 ** (age_days / half_life)` where `age_days = (origin − target_date).days`, controlled by config `v2.recency_half_life_days`. When the key is null or absent, training SHALL be bit-identical to unweighted behavior.

#### Scenario: Flag off (default)
- **WHEN** `v2.recency_half_life_days` is null
- **THEN** `QuantileModel.fit` receives no sample weights and predictions match the pre-change pipeline

#### Scenario: Flag set
- **WHEN** `v2.recency_half_life_days: 365` and a training row's target date is 365 days before the origin
- **THEN** that row's weight is 0.5, a row dated at the origin has weight 1.0, and weights decay monotonically with age

### Requirement: Identical weighting in backtest and live fit
The walk-forward backtest and the live final fit SHALL compute weights through the same shared helper, against each fit's own origin.

#### Scenario: Walk-forward origin
- **WHEN** the walk-forward retrains at origin O
- **THEN** weights are computed with ages relative to O (not to the latest data date)

### Requirement: Adoption via comparison protocol
The flag SHALL be enabled in config only if a walk-forward comparison on identical matrix and origins shows mean per-horizon daily MAE improvement AND the publication gate passes on all 7 horizons with unchanged thresholds.

#### Scenario: Negative result
- **WHEN** no weighted arm beats the unweighted arm on mean MAE with gate PASS
- **THEN** `v2.recency_half_life_days` stays null and the numbers are documented honestly

