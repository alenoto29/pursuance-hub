# Design: add-pun-naive-blend

## Context

The walk-forward already produces `wf_daily` (origin, date, horizon, p10/p50/p90, y) and `baselines_daily` produces `seasonal_naive_7d` on identical (origin, horizon) sets. CQR calibration already uses the crossfit-by-origin pattern (`crossfit_calibrated_coverage`). The blend reuses both.

## Goals / Non-Goals

**Goals:**
- Per-horizon α on a fixed 0..1 grid (step 0.1), chosen on out-of-sample MAE.
- Honest evaluation: crossfit by origin (2 folds, even/odd — same split as coverage crossfit).
- Production α = grid fit on all walk-forward origins (mirrors conformal offsets: crossfit for honesty, full-fit for product).

**Non-Goals:**
- No blending of p10/p90 (bands stay model-based, CQR recalibrated on blended triplets).
- No continuous α optimization, no other baselines in the blend.

## Decisions

- **Blend level**: daily p50 (the gate's metric), not hourly. The naive is a daily series; hourly blending would need an hourly naive shape with no evidence of benefit.
- **α selection**: argmin over the grid of daily MAE per horizon. Ties → larger α (prefer the model). Grid pre-registered, no refinement, to avoid overfitting 52 origins.
- **Crossfit**: folds = origins[::2] vs rest (identical to `crossfit_calibrated_coverage`). Reported (honest) MAE = concat of fold-out blends. Adoption decision reads ONLY the crossfit numbers.
- **Bands**: blended p50 inserted into the triplet, `anti_cross` re-applied, conformal offsets computed on the blended daily — p50 can exceed p90 on extreme α-naive disagreement; sorting keeps the product invariant valid.
- **Live naive**: `pun_daily` value at `target − 7d`; for h ≤ 7 that date ≤ origin, honest by construction. Missing value (gap) → α falls back to 1.0 for that row (pure model), warn.

## Risks / Trade-offs

- [α overfits 52 origins] → fixed coarse grid + crossfit-only adoption decision.
- [Blend hides model regressions (gate scored on blend)] → backtest JSON keeps both pure and blended metrics; dashboard/archive note records α per horizon.
- [Naive gap at live time] → per-row fallback to pure model with warn.

## Migration Plan

Flag default false. Adoption = flag true + α values from the walk-forward stored in the forecast archive `model_info`. Rollback = flag false.

## Open Questions

(none)
