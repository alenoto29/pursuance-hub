# quantile-forecast

## ADDED Requirements

### Requirement: Single LightGBM quantile model ×3
The forecaster SHALL train exactly three LightGBM boosters (objective=quantile, alpha 0.1/0.5/0.9), each a single model covering all hours and horizons via the `hour` and `horizon` features. The system SHALL NOT train per-hour or per-horizon model variants.

#### Scenario: Model count
- **WHEN** training completes
- **THEN** exactly 3 model artifacts exist (p10, p50, p90)

#### Scenario: Native NaN handling
- **WHEN** training rows contain NaN meteo features (pre-2024 wind/radiation, archive gap)
- **THEN** training succeeds without imputation

### Requirement: sklearn fallback as degraded mode
If LightGBM cannot be installed in the project `.venv`, the system SHALL fall back to sklearn `GradientBoostingRegressor(loss="quantile")` ×3 with median-by-(hour, month) imputation plus missing-indicator columns, and SHALL mark the degradation in the model name recorded in forecasts (`model.name`).

#### Scenario: Fallback active
- **WHEN** the fallback path is used to emit a forecast
- **THEN** the archive file's `model.name` identifies the sklearn fallback, not LightGBM

### Requirement: Anti-crossing
Predicted quantiles SHALL be sorted per prediction point so that p10 ≤ p50 ≤ p90 always holds in every output (forecasts, backtest, archive).

#### Scenario: Crossed raw quantiles
- **WHEN** raw model outputs have p10 > p50 for some hour
- **THEN** the published triplet is the sorted one and satisfies p10 ≤ p50 ≤ p90

### Requirement: Per-horizon conformal calibration
The band SHALL be adjusted per horizon with conformal offsets estimated on out-of-sample errors from past walk-forward origins (grouped by origin, never randomly split). Target coverage post-calibration: 75–85%.

#### Scenario: Calibration applied per horizon
- **WHEN** the calibrated forecast for horizons 1 and 7 is produced
- **THEN** each horizon's band width reflects its own conformal offset (D+7 wider than D+1 in the typical case)

#### Scenario: Coverage measurement
- **WHEN** the walk-forward backtest completes
- **THEN** empirical coverage of the calibrated band is computed per horizon and reported; values outside 75–85% are flagged

### Requirement: Daily product from hourly predictions
The weekly product (D+1..D+7 daily triplets) SHALL be derived from the hourly quantile predictions aggregated to local days; the hourly predictions themselves remain internal.

#### Scenario: Daily triplet
- **WHEN** a forecast is emitted at origin t
- **THEN** exactly 7 daily (p10, p50, p90) triplets are produced for t+1..t+7

### Requirement: Prophet retained for 30-day trend only
`model_a` (Prophet) SHALL survive solely to produce the secondary 30-day daily trend output (direction + wide band). It SHALL NOT participate in the weekly product, the gate, or the archive.

#### Scenario: Trend output isolation
- **WHEN** the pipeline runs
- **THEN** the archive contains only quantile-model forecasts, and the trend appears only in `dashboard.json` as a separate section
