# lgbm-hyperparameter-tuning Specification

## Purpose
TBD - created by archiving change add-pun-lgbm-tuning. Update Purpose after archive.
## Requirements
### Requirement: Walk-forward hyperparameter comparison on the production feature set
The system SHALL support a walk-forward comparison of LightGBM hyperparameter candidates, run on the same matrix, origins, and production feature set (`FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS + HOLIDAY_EXT_COLS`, hl365 recency weighting, crossfit naive blend) as the live pipeline. The comparison SHALL NOT write to the forecast archive.

#### Scenario: Baseline arm reproduces current production params
- **WHEN** the comparison runs the `baseline` arm
- **THEN** its params equal `config.yaml v2.lightgbm` unchanged

#### Scenario: Candidate arms vary one or more hyperparameters
- **WHEN** the comparison runs a non-baseline arm
- **THEN** its params are the baseline dict with one or more of `n_estimators`, `learning_rate`, `num_leaves`, `min_child_samples`, `colsample_bytree`, `subsample`, `subsample_freq`, `reg_lambda` overridden

### Requirement: Adoption via comparison protocol
`v2.lightgbm` SHALL be updated only if a candidate arm shows mean per-horizon daily MAE improvement over the baseline arm AND the publication gate passes on all 7 horizons with unchanged thresholds; when multiple arms qualify, the one with the lowest mean MAE delta SHALL be selected.

#### Scenario: Negative result
- **WHEN** no candidate arm beats the baseline on mean MAE with gate PASS
- **THEN** `v2.lightgbm` stays unchanged and the verdict numbers are documented honestly

#### Scenario: Adoption
- **WHEN** a candidate arm beats the baseline on mean MAE with gate PASS on all 7 horizons
- **THEN** `config.yaml v2.lightgbm` is set to that arm's params with an inline comment recording the adoption date, mean MAE delta, and gate result

