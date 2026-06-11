# Design: add-pun-entsoe-renewables

## Context

pun-forecast v2 is live with the adopted 28-feature set (`FEATURE_COLS + ENTSOE_COLS`, flag `v2.entsoe_features: true`). All ENTSO-E plumbing exists in `lib/fetch_entsoe.py`: KINDS registry, GL_MarketDocument parser, quarterly-chunked yearly cache, throttle+retry, token loading from `docs/superpowers/entsoe.env`. The parser currently ignores `psrType` because load/gen documents have a single TimeSeries per period; A69 returns one TimeSeries per production type (B16 solar, B18 wind offshore, B19 wind onshore), so psrType must be captured to split solar from wind.

## Goals / Non-Goals

**Goals:**
- Ingest A69+A01 day-ahead wind & solar forecasts for IT, 2022→today, into the existing cache layout.
- Expose two hourly features — `entsoe_solar_da`, `entsoe_wind_da` — with honest availability (h==1 only).
- Decide adoption with the identical walk-forward comparison protocol used for load/gen (52 origins, rolling_3y, gate thresholds untouched).

**Non-Goals:**
- Intraday or week-ahead renewables (A69 week-ahead does not exist for IT; intraday is a different information set).
- Per-zone granularity (single IT CTA, consistent with existing kinds).
- Gas forward curve, CQR origin density, hyperparameter tuning (separate future changes).

## Decisions

1. **One kind, parser captures psrType** — `da_wind_solar` as a single KINDS entry (one API call per chunk); `parse_gl_xml` gains a `psr_type` field on hourly rows (None for existing kinds → backward-compatible cache JSON; old cached load/gen files stay valid because the loader for them ignores the field).
2. **Two features, not three** — solar (B16) is the dip driver; wind onshore+offshore summed into one column (offshore IT is small; separating it adds a near-constant column). Fewer columns = less noise for LightGBM on 52-origin evaluation.
3. **Separate flag `v2.entsoe_res_features`** — the adopted product set must stay reproducible. The comparison runs 28 vs 30 features; adoption flips the new flag only (and folds `ENTSOE_RES_COLS` into the training set in `03_train_forecast.py` the same way `entsoe_features` does).
4. **Availability rule: h==1 only, NaN otherwise** — same as existing `da_*` columns, enforced in `lib/matrix._entsoe_features` (extended to handle RES cols). Spike must confirm publication is day-ahead; if the spike shows different timing, the rule follows the spike evidence, not the assumption.
5. **Comparison before any live use** — `scratch/compare_entsoe_a69.py` clones `compare_entsoe.py`: same matrix rebuild, same origins, baseline `FEATURE_COLS+ENTSOE_COLS` vs `+ENTSOE_RES_COLS`. Verdict JSON in `.tmp/`, adoption = mean delta < 0 AND gate pass on all horizons.

## Risks / Trade-offs

- **A69 history may not reach 2022 for IT** → spike verifies; if history starts later, features are NaN before that date (LightGBM NaN-native, same as meteo pre-2024) and the comparison still uses identical rows for both arms.
- **D+1-only feature again** → expected gains concentrated on D+1 (as with load/gen, −9.34% on D+1 only); mean delta may be small. Gate protocol handles this honestly — adopt only if mean improves and nothing regresses below threshold.
- **Cache schema drift** — adding `psr_type` to row dicts changes new cache files only; loader for load/gen ignores unknown fields. No migration needed.
- **Correlation with `entsoe_gen_da`** (total gen includes renewables) → LightGBM tolerates correlated features; the comparison measures net effect, which is the only thing that matters for adoption.
