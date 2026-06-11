# Proposal: add-pun-entsoe-renewables

## Why

The hourly PUN shape is dominated by renewable infeed: the midday solar dip (observed down to ~0 €/MWh in May 2026) and the evening ramps are direct functions of wind+solar generation. The adopted ENTSO-E integration (add-pun-entsoe-exog, 2026-06-10) carries only total load (A65) and total generation (A71) day-ahead forecasts; the wind & solar forecast (documentType A69) — the strongest remaining day-ahead driver — is not in the model. The live D+1 of 2026-06-11 missed by 8.5 €/MWh (vs 5.54 backtest MAE) on a renewables-driven price drop. Same infrastructure, same protocol, free API: worth a gated attempt.

## What Changes

- Spike (throwaway, `scratch/`): validate A69+A01 (day-ahead wind & solar forecast) for IT (`10YIT-GRTN-----B`): per-psrType TimeSeries (B16 solar, B18 wind offshore, B19 wind onshore), resolution, history depth to 2022, publication timing (expected: day-ahead, covers origin+1 only, like A71).
- Extend `lib/fetch_entsoe.py`: new kind `da_wind_solar` (A69+A01), parser extended to capture `psrType` per TimeSeries, loader emits hourly `entsoe_solar_da` and `entsoe_wind_da` (onshore+offshore summed).
- Extend `lib/matrix.py`: new `ENTSOE_RES_COLS = ["entsoe_solar_da", "entsoe_wind_da"]`, availability enforced per-row (h==1 only, like existing da_* columns), kept OUT of the adopted feature set behind a separate config flag `v2.entsoe_res_features` (default false).
- `01_fetch_exog.py` picks the new kind up automatically (iterates `ENTSOE_KINDS`); warn-skip semantics unchanged.
- Comparison run (`scratch/compare_entsoe_a69.py`, same pattern as `compare_entsoe.py`): walk-forward 52 origins, identical config, baseline = adopted 28-feature set (with load/gen) vs 30-feature set (+solar/wind). **Adoption gate: features enter the product ONLY if mean per-horizon daily MAE improves and the gate still passes on all 7 horizons; thresholds never lowered.**
- Tests: parser psrType extraction, loader column mapping, leakage (h>=2 NaN), isolation grep still green.

## Capabilities

### New Capabilities

(none — this extends the existing ENTSO-E ingestion capability)

### Modified Capabilities

- `entsoe-exog-ingestion`: adds the requirement that wind & solar day-ahead forecasts (A69, per-psrType) are ingested as separate solar/wind features with the same honest-availability, warn-skip, and MAE-gated adoption rules as the existing load/gen features.

## Impact

- Code: `lib/fetch_entsoe.py` (parser + new kind + loader), `lib/matrix.py` (RES cols + flag wiring), `03_train_forecast.py` (flag), `02_build_features.py` (no change expected — loader already shared), `config.yaml` (`v2.entsoe_res_features`), `tests/test_fetch_entsoe.py`, `scratch/compare_entsoe_a69.py`.
- Data: cache files `data/raw/entsoe/da_wind_solar_<year>.json`, regenerated `.tmp/matrix.csv`.
- Secrets: token from `docs/superpowers/entsoe.env` (gitignored), never committed/logged/echoed.
- Archive: committed forecasts under `data/forecasts/` immutable; new archive written only for a new origin date.
- Budget: zero (free API, throttled).
