# Tasks: add-pun-entsoe-exog

## 1. Spike (throwaway, gate for everything else)

- [x] 1.1 `scratch/spike_entsoe.py`: load token from `docs/superpowers/entsoe.env`, fetch A65 (load forecast, day-ahead) for IT bidding zone, 1 sample week → verify HTTP 200, parse XML, hourly values plausible (IT load ~20-45 GW)
- [x] 1.2 Same for A71 (generation forecast, day-ahead)
- [x] 1.3 Verify empirically: resolution (PT60M vs PT15M), publication timing / availability vs origin, no-data acknowledgement format
- [x] 1.4 Spike verdict: **GO** — A65/A71 day-ahead IT OK (PT15M 2026, PT60M 2022), D+1 available at origin, D+2 = ack no-data (day-ahead covers h=1 only); A65 week-ahead (A31) exists 2022→today, P1D min/max (businessType A60/A61), published Friday for next ISO week

## 2. Fetch module (only if spike GO)

- [x] 2.1 `lib/fetch_entsoe.py`: token loader (env file parser, warn-skip on missing), A65+A71 fetch with chunking, throttle, single retry on 429/5xx
- [x] 2.2 Incremental cache `data/raw/entsoe/` (per doctype/year, current-year partial self-describing like meteo)
- [x] 2.3 Loader → DataFrame indexed ts_utc with load/generation forecast columns
- [x] 2.4 Tests: parser on fixture XML, no-data ack handling, cache idempotence (no HTTP when cached)

## 3. Pipeline integration

- [x] 3.1 Extend `01_fetch_exog.py` with ENTSO-E warn-skip block
- [x] 3.2 Extend `lib/matrix.py`: ENTSO-E feature columns with empirically-derived `FEATURE_MIN_LAG_DAYS`, NaN beyond available lead; behind config flag `v2.entsoe_features`
- [x] 3.3 Replace `test_no_entsoe_anywhere` with isolation + warn-skip + leakage tests (same commit, message states supersession)
- [x] 3.4 Full suite green

## 4. Backfill + honest comparison

- [x] 4.1 Copy `.tmp/backtest_v2.json` → `.tmp/backtest_v2_pre_entsoe.json` BEFORE touching the matrix
- [x] 4.2 Backfill 2022→today, rebuild `.tmp/matrix.csv`
- [x] 4.3 Walk-forward 52 origins rolling_3y with ENTSO-E features; compare per-horizon MAE vs baseline (without-run reproduces baseline exactly; .tmp/backtest_entsoe_comparison.json)
- [x] 4.4 Verdict: **ADOPTED** — mean MAE delta -1.32%, D+1 -9.34%, D+4 -2.69% (thinnest gate margin 11.6%→14.0%), gate PASS all horizons; D+2/D+5/D+6 slightly worse (+0.5..+1.9%, noise). `v2.entsoe_features: true`
- [x] 4.5 No new archive: adoption day = committed origin 2026-06-10 (immutable). ENTSO-E enters the product from the next origin run; dashboard shows the comparison card meanwhile
