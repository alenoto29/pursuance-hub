# Proposal: add-pun-entsoe-exog

## Why

pun-forecast v2 shipped with tier-1 exogenous sources only (calendar, Open-Meteo, MGP-GAS); ENTSO-E was deferred as tier 2 pending token activation (design add-pun-forecast-v2, Open Questions). The token is now available (`docs/superpowers/entsoe.env`). Load and generation forecasts for the IT bidding zone are the strongest known day-ahead PUN drivers not yet in the model — worth a spike-gated, MAE-gated integration attempt, especially on D+4 where the gate margin is thinnest (11.6%).

## What Changes

- Spike (throwaway, `scratch/`): validate ENTSO-E Transparency RESTful API fetch of load forecast (documentType A65) and generation forecast (A71) for bidding zone IT on a 1-week sample, including empirical availability timing vs origin.
- New `lib/fetch_entsoe.py`: incremental cached fetch (chunk + throttle + retry, same pattern as `lib/fetch_meteo.py`), historical backfill 2022→today.
- Extend `01_fetch_exog.py` with ENTSO-E as a warn-skip source (source down = NaN downstream, never abort).
- Extend `lib/matrix.py` with ENTSO-E features carrying an honestly declared minimum lag (verified empirically in the spike, not assumed).
- Replace `tests/test_fetch_exog.py::test_no_entsoe_anywhere` (which asserts v2 has NO ENTSO-E code) with tests asserting ENTSO-E is correctly isolated in `lib/fetch_entsoe.py` + warn-skip behavior — same commit as the integration, deliberate.
- Leakage tests for the new features, analogous to gas/meteo.
- Full walk-forward re-run (52 origins) compared against the saved pre-ENTSO-E baseline. **Adoption gate: features enter the product ONLY if MAE improves; if neutral or worse, fetch stays as dormant tier-2 and features stay out.** Gate thresholds never lowered.

## Capabilities

### New Capabilities
- `entsoe-exog-ingestion`: fetch, cache, backfill and feature-integration of ENTSO-E load/generation forecasts with declared honest lag, warn-skip resilience, and MAE-gated adoption into the product.

### Modified Capabilities

(none — v2 specs not yet archived to `openspec/specs/`; the v2 requirement "no ENTSO-E code" is superseded by this change's explicit test replacement)

## Impact

- Code: `lib/fetch_entsoe.py` (new), `01_fetch_exog.py`, `lib/matrix.py`, `tests/test_fetch_exog.py`, possibly `02_build_features.py`, `config.yaml` (entsoe block).
- Data: new cache `data/raw/entsoe/`, regenerated `.tmp/matrix.csv`.
- Secrets: token read from `docs/superpowers/entsoe.env` (gitignored), never committed/logged.
- Archive: committed forecast `data/forecasts/2026-06-10.json` is immutable; a new archive file is written only for a new origin date.
- Budget: zero (ENTSO-E Transparency API is free; rate limits respected via throttle).
