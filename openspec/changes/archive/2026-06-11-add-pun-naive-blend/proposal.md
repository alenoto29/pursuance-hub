# Proposal: add-pun-naive-blend

## Why

On D+5-7 the model's edge over seasonal-naive-7d shrinks to 8-21%: combining stat + ML almost always beats either alone (Uber forecasting lesson). A per-horizon convex blend `p50_blend = α_h·p50_model + (1−α_h)·seasonal_naive_7d` can win exactly where the model is weak, at near-zero compute cost.

## What Changes

- `lib/backtest_v2.py` (or small helpers next to it): `blend_alphas(wf_daily, base_df)` — per-horizon α on grid 0..1 step 0.1 minimizing daily MAE; honest evaluation via 2-fold crossfit by origin (α fit on one fold, scored on the other — NEVER in-sample); production α fit on all origins (same pattern as conformal offsets).
- Blend applies to p50 only; triplets re-pass `anti_cross` so p10 ≤ p50 ≤ p90; CQR offsets recomputed on blended triplets.
- `03_train_forecast.py`: when flag on, blend live daily p50 with seasonal-naive (PUN at target−7d, always ≤ origin for h ≤ 7); α values recorded in `model_info`.
- `config.yaml`: `v2.blend_with_naive: false`.
- Comparison `scratch/compare_blend.py`: 52 origins, adopted config; arm A = pure model, arm B = crossfit-blended. **Adoption only if mean daily MAE improves AND gate PASS 7/7 (gate scored on blended p50), thresholds untouched.**
- Tests: α grid bounds, crossfit honesty (α from fold A applied to fold B), anti-crossing after blend, α=1 ≡ pure model.

## Capabilities

### New Capabilities

- `naive-blend`: per-horizon convex combination of model p50 with seasonal-naive-7d, α estimated out-of-sample on walk-forward origins, flag-gated, adopted only via the MAE+gate comparison protocol.

### Modified Capabilities

(none)

## Impact

- Code: `lib/backtest_v2.py`, `03_train_forecast.py`, `config.yaml`, `tests/test_backtest_v2.py`, `scratch/compare_blend.py`.
- Data: none (no matrix change).
- Archive: immutable, untouched.
- Budget: compute only (reuses one walk-forward run + cheap grid).
