# Proposal: add-pun-lgbm-tuning

## Why

The current `v2.lightgbm` hyperparameters (`n_estimators: 300, learning_rate: 0.05, num_leaves: 63, min_child_samples: 40`) were set early in the v2 rebuild and never systematically tuned against the production feature set (entsoe + res + holiday ext + hl365 recency + crossfit naive blend). A walk-forward comparison of LightGBM hyperparameter candidates on that same production feature set can surface a better-generalizing arm; adopt the best arm if mean per-horizon daily MAE improves and the publication gate passes on all 7 horizons.

## What Changes

- Comparison run `scratch/compare_tuning.py` (clone of the existing `compare_*.py` pattern): walk-forward on the SAME matrix/origins, production feature set (`FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS + HOLIDAY_EXT_COLS`) + hl365 recency + crossfit naive blend, 7 arms (baseline + `deep_slow`, `leaves_127`, `leaves_31`, `feat_frac`, `deep_ff`, `reg_l2`) around the adopted defaults. **Adoption only if mean per-horizon daily MAE improves AND gate passes all 7 horizons; thresholds never lowered.** No archive write.
- `config.yaml`: `v2.lightgbm` updated to the winning arm's params — only if adopted (Step 5 of the task; not part of this scaffold's initial commit).

## Capabilities

### New Capabilities

- `lgbm-hyperparameter-tuning`: walk-forward comparison protocol for LightGBM quantile-model hyperparameters on the production feature set, adopted only via the MAE+gate comparison protocol (mirrors `recency-weighted-training` / `naive-blend` adoption gates).

## Impact

- Code: `work/pun-forecast/scratch/compare_tuning.py` (new), `work/pun-forecast/config.yaml` (only if adopted).
- Data: none (no matrix rebuild — comparison run reads the already-rebuilt `.tmp/matrix.csv`).
- Archive: committed forecasts under `data/forecasts/` immutable; no archive rewrite from the comparison run.
- Budget: compute only (7 walk-forward runs x 52 origins x 3 quantile fits, ~30-90 min total).
