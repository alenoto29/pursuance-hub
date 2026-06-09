# feature-engineering

## ADDED Requirements

### Requirement: Training row shape (direct horizon strategy)
The training matrix SHALL contain one row per (origin t, target hour, horizon h) with h ∈ 1..7, including `hour` (local Europe/Rome hour of the target) and `horizon` (h) as model features. All feature values SHALL be computed against the information set of t.

#### Scenario: Row construction
- **WHEN** the matrix is built for origin t and horizon 3
- **THEN** each of that target day's local hours yields one row with `horizon=3` and features using only data available at t

### Requirement: Declared minimum lag per feature
Every feature SHALL have an explicitly declared minimum lag relative to the origin (PUN lags ≥ 1 day; gas ≥ 2 days; meteo = forecast at lead h, lag 0 as forecasts; calendar lag 0 as deterministic). The feature builder MUST enforce these lags structurally (a feature cannot read data newer than origin − its declared lag).

#### Scenario: Leakage attempt
- **WHEN** a feature computation would require data newer than its declared lag allows
- **THEN** the builder raises or NaNs the value — it never silently uses future data

#### Scenario: Information-set unit test
- **WHEN** the leakage test fixture shifts the origin backwards by one day
- **THEN** every lag-based feature value changes consistently or becomes NaN, proving no fixed "today" reference leaks in

### Requirement: Short PUN lags enabled
The feature set SHALL include short PUN lags (1, 2, 7 days, hourly-aligned) and rolling aggregates, which the direct strategy makes legal at every horizon (the lag is measured from the origin, not the target).

#### Scenario: Lag values at long horizon
- **WHEN** a row has origin t and horizon 7
- **THEN** its `lag_1d` feature is the PUN at the same local hour of t−1 (not target−1)

### Requirement: Local-time calendar features
Calendar features (hour, day-of-week, month, day-of-year, is_weekend, is_holiday) SHALL be computed in Europe/Rome local time from the canonical UTC series, in the feature layer only.

#### Scenario: DST boundary feature
- **WHEN** features are built for hours around a DST transition
- **THEN** `hour` reflects the local positional hour and no row is duplicated or lost vs the canonical series

### Requirement: NaN-tolerant matrix
The feature matrix SHALL retain rows with NaN features (meteo gaps, early history); NaN handling is delegated to the model layer. Rows missing the TARGET value SHALL be dropped.

#### Scenario: Pre-2024 wind feature
- **WHEN** a 2023 row is built
- **THEN** wind/radiation features are NaN and the row remains in the matrix
