# walk-forward-backtest

## ADDED Requirements

### Requirement: Walk-forward as the only backtest
The backtest SHALL be walk-forward only: weekly origins (~52 over the last year); at each origin the model is retrained on data ≤ origin and forecasts horizons 1-7. Random splits and static holdouts SHALL NOT be used anywhere.

#### Scenario: Origin isolation
- **WHEN** the backtest evaluates origin t
- **THEN** the model was trained exclusively on rows whose information set is ≤ t

### Requirement: Expanding default plus rolling-3y comparison run
The default training window SHALL be expanding (all history from 2022). The backtest SHALL also support a rolling-3-year window behind a `config.yaml` flag, and the comparison between the two runs SHALL be reported side by side.

#### Scenario: Window flag
- **WHEN** `train_window: rolling_3y` is set in config
- **THEN** each origin retrains on at most the last 3 years and results are labeled accordingly

### Requirement: Baselines on identical origins
Three baselines SHALL be computed on exactly the same origins and target days as the model: persistence (last known daily value), seasonal-naive-7d (value 7 days before the target), rolling-mean-7d (mean of last 7 known days).

#### Scenario: Baseline alignment
- **WHEN** the backtest reports results
- **THEN** model and baseline metrics cover the identical (origin, horizon) set with no origin evaluated for one but not the others

### Requirement: Metrics per horizon, daily and hourly separately
The backtest SHALL report MAE, RMSE, MAPE per horizon 1-7, separately for the daily product series and the internal hourly series.

#### Scenario: Metric matrix
- **WHEN** the backtest completes
- **THEN** the output contains a 7×3 metric table for daily and one for hourly

### Requirement: Publication gate vs seasonal-naive
The gate SHALL be: model daily MAE beats seasonal-naive-7d daily MAE on ALL horizons 1-7, with improvement ≥15% on D+1-D+2 and ≥5-10% on D+5-D+7 (thresholds in config). The gate verdict (pass/fail per horizon + overall) SHALL be computed by the backtest and written into `dashboard.json`. The gate informs the human publication decision; it SHALL NOT block the pipeline.

#### Scenario: Gate fail on one horizon
- **WHEN** the model beats seasonal-naive on horizons 1-6 but not 7
- **THEN** the overall gate verdict is FAIL, the per-horizon detail shows where, and the pipeline still completes

### Requirement: Day-ahead hourly as diagnostic only
The hourly day-ahead metric (vs the v1-era 15-20% target) SHALL be reported as an engine diagnostic, clearly separated from the gate.

#### Scenario: Diagnostic reporting
- **WHEN** metrics are exported
- **THEN** the hourly day-ahead figures appear under a diagnostics section, not in the gate verdict
