# Tasks: add-pun-naive-blend

## 1. Blend helpers

- [ ] 1.1 `lib/backtest_v2.py`: `blend_alphas(wf_daily, base_df, grid)` per-horizon argmin MAE (tie → larger α); `apply_blend(daily, base_df, alphas)` returning blended triplets with anti-crossing
- [ ] 1.2 Crossfit evaluation helper (folds = origins[::2] vs rest), returning honest blended daily

## 2. Production wiring + config

- [ ] 2.1 `03_train_forecast.py`: flag `v2.blend_with_naive` — α from walk-forward, blend live daily p50 with pun_daily[target−7d], fallback pure model on missing, α in `model_info`; CQR offsets on blended wf_daily
- [ ] 2.2 `config.yaml`: `v2.blend_with_naive: false`

## 3. Tests

- [ ] 3.1 α=1 ≡ pure model; grid bounds; tie-break
- [ ] 3.2 Crossfit honesty (α from fold A applied to fold B); anti-crossing after blend
- [ ] 3.3 Full suite green

## 4. Comparison + verdict

- [ ] 4.1 `scratch/compare_blend.py`: one walk-forward (adopted config), pure vs crossfit-blend, gate on blended p50, verdict JSON `.tmp/backtest_blend_comparison.json`
- [ ] 4.2 Apply verdict: flip flag only if mean MAE delta < 0 AND gate PASS 7/7
- [ ] 4.3 Commit with numbers; archive change
