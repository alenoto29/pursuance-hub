# per-horizon-models Specification

## Purpose
TBD - created by archiving change add-pun-per-horizon-models. Update Purpose after archive.
## Requirements
### Requirement: PerHorizonModel shares the QuantileModel contract
The system SHALL provide `PerHorizonModel(params=None, force_fallback=False)` in `lib/model_q.py` implementing the same `fit(X, y, sample_weight=None)` / `predict(X) -> DataFrame[p10,p50,p90]` (anti-crossed, index preserved) contract as `QuantileModel`, dispatching to one independent `QuantileModel` per distinct value of `X["horizon"]`.

#### Scenario: Fit routes rows by horizon and fits one model per horizon
- **WHEN** `PerHorizonModel.fit(X, y)` is called on `X` containing multiple `horizon` values
- **THEN** `self.models` contains one fitted `QuantileModel` per distinct horizon value seen at fit time

#### Scenario: Predict routes each row to its horizon's model
- **WHEN** `PerHorizonModel.predict(X)` is called
- **THEN** each row is scored by the `QuantileModel` fitted for that row's `horizon`, the returned DataFrame has columns `[p10, p50, p90]` in that order, the original index is preserved, and `p10 <= p50 <= p90` holds for every row

#### Scenario: Unseen horizon at predict time falls back to nearest trained horizon
- **WHEN** `predict(X)` is called with a `horizon` value not present among the models fitted at training time
- **THEN** the row is routed to the model whose trained horizon is numerically closest, and a finite prediction is returned

#### Scenario: sample_weight is sliced per-horizon, not passed as a single array
- **WHEN** `fit(X, y, sample_weight=w)` is called with a full-length weight array
- **THEN** each per-horizon `QuantileModel.fit` receives only the weight sub-slice matching its horizon's row mask, without raising

### Requirement: Walk-forward toggle between pooled and per-horizon models
`run_walk_forward` in `lib/backtest_v2.py` SHALL accept `per_horizon=False`; when `True`, it SHALL construct a `PerHorizonModel` instead of the pooled `QuantileModel` at every origin, using the identical `params` / `force_fallback` / `feature_cols` / `recency_half_life_days` arguments.

#### Scenario: per_horizon=False preserves pre-change behavior
- **WHEN** `run_walk_forward` is called without `per_horizon` (or `per_horizon=False`)
- **THEN** the walk-forward trains the pooled `QuantileModel`, identical to pre-change behavior

#### Scenario: per_horizon=True trains the router
- **WHEN** `run_walk_forward(..., per_horizon=True)` is called
- **THEN** the walk-forward trains a `PerHorizonModel` at each origin instead

### Requirement: Adoption via comparison protocol
`v2.per_horizon_models` SHALL be set to `true` in `config.yaml` only if the `per_horizon` arm shows mean per-horizon daily MAE improvement over the `pooled` arm AND the publication gate passes on all 7 horizons with unchanged thresholds, evaluated by `scratch/compare_per_horizon.py` (walk-forward comparison, `pooled` vs `per_horizon`, NO archive write).

#### Scenario: Negative result
- **WHEN** the `per_horizon` arm does not beat `pooled` on mean MAE with gate PASS
- **THEN** `config.yaml` and `03_train_forecast.py` stay unchanged and the verdict numbers are documented honestly

#### Scenario: Adoption
- **WHEN** the `per_horizon` arm beats `pooled` on mean MAE with gate PASS on all 7 horizons
- **THEN** `config.yaml v2.per_horizon_models` is set to `true` with an inline comment recording the adoption date, mean MAE delta, and gate result, and `03_train_forecast.py` is wired to build `PerHorizonModel` for the live fit

