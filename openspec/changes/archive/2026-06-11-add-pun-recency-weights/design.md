# Design: add-pun-recency-weights

## Context

v2 trains LightGBM quantile ×3 on a `rolling_3y` window (walk-forward: `train_slice` in `lib/backtest_v2.py`; live: same helper in `03_train_forecast.py`). All rows weigh the same, so the 2022 gas-crisis regime competes with 2026 dynamics. LightGBM `fit` natively accepts `sample_weight`; sklearn GBR fallback too.

## Goals / Non-Goals

**Goals:**
- Exponential recency weights at fit time, identical in backtest and live fit (same evidence rule as `train_slice`).
- Flag-gated (`v2.recency_half_life_days: null` = today's behavior, bit-identical).
- Honest 3-arm comparison (off / 365 / 730) on identical matrix + origins.

**Non-Goals:**
- No change to the rolling window, gate thresholds, features, CQR.
- No per-horizon half-life tuning (one global value).
- No matrix rebuild.

## Decisions

- **Weight formula**: `w = 0.5 ** (age_days / half_life)`, `age_days = (origin - target_date).days`, clipped at ≥ 0. Plain exponential decay, half-life literal and explainable. Alternative (linear decay, hard cutoff shorter than 3y) rejected: hard cutoff already covered by `train_window`, linear has no natural scale parameter.
- **Where weights are computed**: a small helper `recency_weights(target_date, origin, half_life)` in `lib/backtest_v2.py` next to `train_slice` (the two share the age definition). `run_walk_forward` gains a `recency_half_life_days=None` kwarg; `03_train_forecast.py` reads the config key and reuses the helper for the live fit. Alternative (inside `QuantileModel`) rejected: the model has no notion of origin/target_date — keep it a dumb estimator.
- **Model API**: `QuantileModel.fit(X, y, sample_weight=None)` pass-through to each of the 3 boosters (and sklearn fallback). `None` keeps current call sites valid.
- **Comparison**: `scratch/compare_recency.py` clones the `compare_entsoe_a69.py` pattern — same matrix (`.tmp/matrix.csv`), same `weekly_origins`, adopted 30-feature set in every arm; verdict JSON `.tmp/backtest_recency_comparison.json`. Adoption rule: best arm must have mean MAE delta < 0 AND gate PASS 7/7.

## Risks / Trade-offs

- [Down-weighting winters reduces effective sample for seasonal extremes] → 730 arm tests a gentler decay; coverage checked via crossfit like always.
- [Half-life choice overfits the 52-origin window] → only two pre-registered values tested, no grid search; choice documented in config comment.
- [Backtest/live drift if weights computed in two places] → single shared helper, test asserting both paths call it.

## Migration Plan

Flag default `null` → zero production change until adoption. Adoption = set config value + commit with numbers. Rollback = set back to `null`.

## Open Questions

(none)
