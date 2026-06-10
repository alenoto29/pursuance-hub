# Design: add-pun-entsoe-exog

## Context

pun-forecast v2 is merged on `main` (64179a4): weekly product, LightGBM quantile + CQR, rolling_3y, gate PASS 7/7, archive committed. ENTSO-E was a tier-2 placeholder by design (add-pun-forecast-v2 D-non-goal + Open Questions); the API token is now active in `docs/superpowers/entsoe.env` (key `Entsoen_APIKEY`, gitignored, never logged). v2 carries a guard test `test_no_entsoe_anywhere` that asserts no ENTSO-E code exists — invalidating it is a deliberate act of this change.

Facts from v2 backtest (rolling_3y, 52 origins): gate PASS on all horizons, thinnest margin D+4 (11.6% vs 10% threshold). Any ENTSO-E benefit will most plausibly show on D+1..D+4 where load/generation forecasts have real lead-time coverage.

## Goals / Non-Goals

**Goals:**
- Spike-validated fetch of IT load forecast (A65) and generation forecast (A71) from ENTSO-E Transparency RESTful API.
- Empirically verified availability lag vs origin (day-ahead forecasts published D-1: verify, don't assume).
- Incremental cached backfill 2022→today with throttle/retry.
- Warn-skip integration in `01_fetch_exog` (one source down = NaN downstream, never abort).
- Honest leakage-tested features in `lib/matrix.py`.
- MAE-gated adoption: full walk-forward with/without ENTSO-E, features ship only on improvement.

**Non-Goals:**
- Lowering any gate threshold (forbidden).
- Touching the committed archive (`data/forecasts/2026-06-10.json` immutable).
- Terna direct integration (excluded by ADR 2026-06-10).
- Intraday/real-time ENTSO-E data (only day-ahead forecasts).

## Decisions

### E1. Isolation: all ENTSO-E code in `lib/fetch_entsoe.py`
Same pattern as `lib/fetch_meteo.py`: module owns URL, params, parsing, cache layout (`data/raw/entsoe/<doctype>_<year>.json` or csv), throttle + single retry. `01_fetch_exog.py` only orchestrates with try/except warn-skip. Token loaded from `docs/superpowers/entsoe.env` at runtime via a tiny parser (no python-dotenv dep); missing token = warn-skip, not crash.

### E2. Documents: A65 (total load forecast, day-ahead) + A71 (generation forecast, day-ahead), bidding zone IT (`10Y1001A1001A73I` = IT_NORD? NO — country-wide CTA/BZN aggregate to verify in spike; candidate EICs: `10YIT-GRTN-----B` Italy CTA)
EIC code and exact query params are spike-determined facts, not design assumptions. Spike validates: HTTP 200, XML schema, hourly resolution (or PT15M needing aggregation), values plausible (IT load ~20-45 GW), and publication timing.

### E3. Feature lag: declared from empirical availability
Day-ahead load/generation forecasts are published at D-1 for D, so at origin O the forecast for O+1 exists. For targets O+2..O+7 there is NO day-ahead forecast available at O — features beyond the available lead are NaN by construction (LightGBM handles NaN natively, same as meteo pre-2024). If the spike finds week-ahead forecasts (A65 with processType week-ahead), lag is re-derived from evidence. `FEATURE_MIN_LAG_DAYS` declares whatever the evidence supports; matrix construction reindexes only on data timestamped ≤ availability.

### E4. Test replacement (deliberate)
`test_no_entsoe_anywhere` is replaced in the same commit as the integration with: (a) test that ENTSO-E references exist ONLY in `lib/fetch_entsoe.py` (+ its tests + 01 orchestrator import), (b) warn-skip test (01 completes with ENTSO-E down), (c) leakage tests for new features. Commit message states the supersession.

### E5. Adoption gate: MAE comparison on identical origins
Before regenerating the matrix, copy `.tmp/backtest_v2.json` → `.tmp/backtest_v2_pre_entsoe.json`. Re-run walk-forward (52 origins, rolling_3y, same config) on the ENTSO-E-augmented matrix. Adopt features ONLY if per-horizon daily MAE improves where it matters (net improvement, no horizon pushed below its gate threshold). Worse-or-neutral → report honestly, keep `lib/fetch_entsoe.py` as dormant tier-2 (fetch code stays, features excluded from `FEATURE_COLS` via config flag `v2.entsoe_features: false`).

### E6. Archive untouched for origin 2026-06-10
If adoption happens on the same calendar day as the committed forecast, NO new archive write (immutable). New live forecast + archive only when run on a new origin date.

## Risks / Trade-offs

- [ENTSO-E rate limit (400 req/min, but practical limits lower)] → chunk yearly, throttle ≥1s, single retry on 429/5xx; backfill is ~5 years × 2 doctypes × few chunks = tens of requests.
- [XML format quirks (Acknowledgement_MarketDocument on no-data)] → spike catalogs them; parser treats no-data as empty, not error.
- [Lead-time mismatch: day-ahead only covers D+1] → most rows get NaN ENTSO-E features; benefit concentrated on D+1; honest — if that yields no measurable MAE gain, adoption fails and that's the answer.
- [Token leakage] → token only read at runtime, never in logs/commits; `.env` already gitignored.
- [15-min resolution data] → aggregate to hourly mean in the parser, tested.

## Migration Plan

1. Spike script `scratch/spike_entsoe.py` (throwaway) — validates E2/E3 empirically.
2. Only if spike passes: implement E1, E3, E4 in one commit.
3. Backfill + matrix rebuild + walk-forward comparison (E5).
4. Adopt or shelve per E5 verdict; document outcome in tasks.md + dashboard note if adopted.

Rollback: revert the integration commit(s); pre-ENTSO-E baseline preserved in `.tmp/backtest_v2_pre_entsoe.json` for the session.
