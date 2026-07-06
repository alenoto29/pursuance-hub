# Design: add-pun-forecast-v2

## Context

v1 (`work/seo/pun-forecast/`) is a working daily pipeline: `00_fetch_pun` → `01_build_features` → `02_train_forecast` (Prophet + sklearn GBR) → `03_export` → `dashboard.html`, 16 tests green on `main`. The product definition changed (ADR 2026-06-10): weekly D+1..D+7 daily forecast with calibrated p10–p90 band, publication gated on beating seasonal-naive, committed forecast archive. The data spike (note 2026-06-10) verified all sources programmatically; its facts (endpoints, headers, formats, gotchas, gaps) are authoritative and not re-derived here.

Hard decisions live in the ADR and CONTEXT.md § "Lingua — PUN forecast" and are **not re-opened**: product shape, gate, explicit information set, committed archive, source tiers. Implementation decisions locked in the grill (LightGBM quantile single model, direct horizon strategy, conformal calibration, walk-forward shape, raw→UTC→local schema, migration plan) are restated below as constraints with their rationale; alternatives for those are recorded as "considered and rejected at grill", not re-litigated.

Constraints: zero budget, project `.venv`, no v1 code touched on `main`, GME terms (internal analysis ok, no raw-data republication), Open-Meteo free tier non-commercial (fine for internal v2; landing is out of scope).

## Goals / Non-Goals

**Goals:**
- Hourly canonical PUN series (UTC, continuous) feeding both hourly engine metrics and the daily product.
- Honest information set: every feature has a declared minimum lag vs origin; meteo always from forecasts at matching lead time.
- Calibrated p10–p90 band, coverage 75–85% measured on walk-forward.
- Walk-forward backtest with baselines on identical origins and an explicit publication gate.
- Versioned append-only forecast archive committed to git; track record rebuilt by export.
- v1 stays green on `main` until `feature/pun-v2` merges; 16 v1 tests migrated explicitly.

**Non-Goals:**
- Public landing page (future; triggers Open-Meteo licensing review then).
- Monday textual report (human-written).
- 15-minute prices (`MGPPrezzi15.xml` filtered out at zip-member level).
- ENTSO-E integration (tier 2; config placeholder only, no fetch code).
- Terna (excluded by ADR).
- Scheduler/automation (manual `run_all.py`, as v1).

## Decisions

### D1. Model: LightGBM quantile ×3, single model, `hour` + `horizon` as features — LOCKED (grill)

Three boosters (objective=quantile, alpha 0.1/0.5/0.9), one model per quantile covering all 24 hours × 7 horizons via `hour` (local) and `horizon` (1-7) features. Rejected at grill: 24 per-hour models (×3 quantiles = 72 artifacts, no shared learning), multi-output wrappers. Fallback: sklearn `GradientBoostingRegressor(loss="quantile")` only if LightGBM install fails in the `.venv` — same interface, no NaN handling (would force imputation; see D5).

### D2. Horizon strategy: direct, horizon-as-feature — LOCKED (grill)

Training row = (origin t, target hour at t+h, hour-of-day H, horizon h); features computed against the information set of t. No recursion → no error accumulation, and short lags (1/2/7 days) become legal — v1 banned them because its 30-day direct setup only allowed lags ≥ horizon.

### D3. Band: anti-crossing sort + per-horizon conformal calibration — LOCKED (grill)

Raw quantile outputs sorted (p10≤p50≤p90) then widened/narrowed per horizon by conformal offsets estimated on out-of-sample errors from past walk-forward origins. Calibration set = origin-grouped (never random) to avoid leakage. Coverage target 75–85% post-calibration; measured coverage is the publishable number.

### D4. Data schema: raw as-is → canonical UTC → features in local time — LOCKED (grill + spike)

Three layers, never mixed:
1. **Raw**: GME XML parsed verbatim (`Data`, `Ora` 1-25, comma decimals). `Ora` is positional, never "fixed".
2. **Canonical UTC**: `UTC = (local midnight Europe/Rome → UTC) + (k-1)h`, k = row position ordered by `Ora`. Invariants tested: no gaps, no dups; DST days 2024-03-31 = 23 rows, 2024-10-27 = 25 (plus current-year equivalents).
3. **Features**: local-time Europe/Rome calendar/hour, derived from the UTC series at the last step.

Gas parser is separate (`negoziazione_continua`, dot decimals, `.get()` + skip for tradeless products) — never reuse the electric `_to_float`.

### D5. Meteo NaN pre-2024: native NaN, train from 2022 — RESOLVED HERE

Wind/radiation per-lead data starts 2024-01-25; temperature from 2022 with one gap (2023-12-30→2024-01-24). Options were (a) native NaN with LightGBM's built-in handling, training from 2022; (b) rolling-3-year window that de facto excludes the NaN era. **Chosen: (a)** — keeps 2022-2023 PUN/calendar/gas/temperature signal (the gas-crisis regimes are informative), LightGBM splits handle missing natively with zero code, and the backtest already includes a rolling-3y comparison run (locked) that empirically answers whether dropping the NaN era helps. If rolling-3y wins the comparison, flipping is a one-line `config.yaml` change (`train_window: rolling_3y`), not a redesign. Consequence for the fallback (D1): sklearn GBR can't take NaN → fallback path imputes with per-(hour, month) medians + missing-indicator columns; documented as degraded mode.

### D6. Forecast archive schema — RESOLVED HERE

`data/forecasts/<origin>.json`, origin = ISO date of emission day. Append-only: a file, once committed, is never modified; re-running on the same origin overwrites only the *uncommitted* file (idempotent re-run before commit, immutable after). Committed to git (ADR — gitignore exception scoped to `data/forecasts/`).

```json
{
  "schema_version": 1,
  "origin": "2026-06-15",
  "created_utc": "2026-06-15T05:30:00Z",
  "model": {
    "name": "lightgbm-quantile",
    "lightgbm_version": "4.x.x",
    "code_version": "<git short sha of work/seo/pun-forecast at run time>",
    "config_hash": "<sha256 of config.yaml, first 12 hex>",
    "train_window": "expanding",
    "train_rows": 0
  },
  "information_set": {
    "pun_max_date": "2026-06-15",
    "gas_last_session": "2026-06-13",
    "meteo_forecast_fetched_utc": "2026-06-15T05:28:00Z"
  },
  "calibration": {
    "method": "conformal-per-horizon",
    "origins_used": 52,
    "target_coverage": 0.8
  },
  "daily": [
    {"date": "2026-06-16", "horizon": 1, "p10": 0.0, "p50": 0.0, "p90": 0.0},
    {"date": "2026-06-22", "horizon": 7, "p10": 0.0, "p50": 0.0, "p90": 0.0}
  ],
  "anchor": {"last_known_week_mean": 0.0, "last_known_week": "2026-06-08/2026-06-14"}
}
```

Rationale: daily-only (hourly is internal metric — archiving 168 hourly triplets per origin bloats committed files for no product value); `information_set` block makes honesty auditable per emission; `code_version` + `config_hash` reproduce any past forecast's provenance; `anchor` stores the level reference the relative claims hang on. Actuals are NOT stored in the archive (they live in the PUN series; export joins them) — keeps append-only semantics trivial. Schema bump rule: any key change → `schema_version+1`, export must read all versions ever committed.

### D7. `01_fetch_exog` structure — RESOLVED HERE

One orchestrator script, source logic in `lib/`:

```
01_fetch_exog.py            # orchestrates, per-source warn-skip (one source down ≠ pipeline dead)
lib/fetch_gas.py            # GME MGP-GAS zips → data/raw/zips/ (shared downloader with fetch electric), parser → gas daily csv
lib/fetch_meteo.py          # Open-Meteo Previous Runs (training) + Forecast 16d (production) → data/raw/meteo/<city>_<year>.json
```

GME downloader is one shared function (endpoint identical; `Mercato`/`Settore`/ModuleId/TabId parametrized per market, hardcoded + page re-scrape fallback per spike). Holidays are NOT fetched — `holidays` lib is deterministic/offline, computed in `02_build_features`. Rejected: separate `01a/01b` scripts (numbering churn for no isolation gain), holidays-as-fetch (no network involved). Outputs: `data/raw/gas_daily.csv`, meteo JSON cache per city/year; incremental — only missing ranges fetched, respecting Open-Meteo rate limits (irrelevant in practice: tens of calls).

### D8. Backtest engine: reuse-and-extend `lib/backtest.py` shape — walk-forward weekly origins

~52 weekly origins over the last year; at each origin: retrain (expanding default), forecast 1-7d, score vs actuals; baselines (persistence, seasonal-naive-7d, rolling-mean-7d) computed on the same origins. Comparison run with rolling-3y window behind a config flag. Gate evaluation = part of backtest output: per-horizon MAE improvement vs seasonal-naive daily, pass/fail against thresholds (≥15% D+1-2, ≥5-10% D+5-7) — `dashboard.json` carries the verdict; nothing auto-blocks (publication is a human act on a weekly cadence).

### D9. Migration: branch `feature/pun-v2`, v1 green until merge — LOCKED (grill)

Final pipeline: `00_fetch_pun` (extended hourly+daily) / `01_fetch_exog` (new) / `02_build_features` / `03_train_forecast` / `04_export`. `model_b.py` deleted at cutover; `model_a.py` (Prophet) survives only for the 30-day daily trend output. The 16 v1 tests are migrated one-by-one (each either ported, adapted with reason, or retired with reason — recorded in tasks); new v2 tests added alongside. No code on `main` until merge.

## Risks / Trade-offs

- [GME re-skins the download page → ModuleId/TabId invalid, 401] → hardcoded values + automatic re-scrape of the page (regex per spike) + clear error naming this design note.
- [Gas publication lag exceeds 2 days some week] → feature declares min lag 2d; fetch takes last session ≤ origin−2; if older, feature degrades to staler value with a warning, never crashes.
- [Open-Meteo Previous Runs archive gap recurs] → per spike pattern: NaN the feature, never skip the origin; LightGBM handles it (D5).
- [Coverage lands outside 75–85% despite calibration] → conformal offsets recomputed each run from latest origins; persistent miss is surfaced in `dashboard.json` as a red metric — gate is MAE-based, coverage is honesty-reporting, so product can still ship with the measured number stated.
- [LightGBM install fails on this machine] → sklearn GBR quantile fallback with imputation (D5), explicitly marked degraded in `model.name` of the archive.
- [Walk-forward with retrain ×52 origins is slow] → LightGBM on ~35k hourly rows/year is seconds per fit; if it creeps, cap expanding window in config — accepted trade-off, no premature optimization.
- [Committed archive grows] → ~50 files/year, few KB each, daily-only (D6) — accepted, it is the product.
- [Idempotent re-run same origin] → overwrite allowed only while uncommitted (D6); a committed origin file is never regenerated — enforced by convention + test that export tolerates duplicates-by-origin gracefully (last committed wins, warn).

## Migration Plan

1. Branch `feature/pun-v2` from `main` (first code commit, not before).
2. Build new fetch layer (00 extended + 01 new) with tests; v1 scripts untouched.
3. Build features/model/backtest/export on the new layer; renumber scripts at the end of the branch (one commit), so intermediate states keep v1 paths valid.
4. Migrate 16 v1 tests + add v2 tests; full suite green on branch.
5. Run full backtest; record gate verdict in `dashboard.json`.
6. Merge to `main` (delete `model_b.py` in the merge-prep commit); v1 daily product retired same commit.
Rollback: revert merge commit — v1 fully restored (no v1 file modified on `main` during the branch's life).

## Open Questions

- ENTSO-E token activation (pending since 2026-06-10): when it lands, a separate spike validates load/generation-forecast fetch before any `01_fetch_exog` extension — out of this change.
- Open-Meteo non-commercial tier vs future public landing: decision deferred to landing scope (not v2).
