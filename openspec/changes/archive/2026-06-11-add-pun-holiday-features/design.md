# Design: add-pun-holiday-features

## Context

`lib/matrix.py` builds calendar features in `_frame_for_horizon` from the target's local (Europe/Rome) date using the `holidays` package. ENTSO-E established the pattern for flag-gated feature groups kept out of `FEATURE_COLS` (`ENTSOE_COLS`, `ENTSOE_RES_COLS`); this change reuses it for a deterministic group.

## Goals / Non-Goals

**Goals:**
- Four deterministic columns computed per target date, identical in training and live origin matrices (single code path: `_frame_for_horizon`).
- Always built (cheap), training use controlled by `v2.holiday_ext_features`.

**Non-Goals:**
- No regional holidays, no changepoint detection, no meteo interaction terms.
- No per-holiday one-hot (n=52 origins can't estimate per-event effects).

## Decisions

- **Bridge definition**: weekday d (Mon-Fri), not a holiday, with (d−1 holiday AND d+1 weekend-or-holiday) OR (d+1 holiday AND d−1 weekend-or-holiday). Covers Tue-holiday→Mon-bridge and Thu-holiday→Fri-bridge. Alternative (only adjacent-to-weekend strict) rejected: misses Thu/Fri ponte.
- **Holiday distance**: `days_to_holiday` = days until next holiday, `days_from_holiday` = days since previous, both clipped to 3 (Grubhub: effect fades fast); holiday itself = 0/0. Computed via a daily helper table spanning the data range ±1 year, then mapped — avoids per-row scans.
- **August**: ISO weeks 32-34 boolean. Alternative (calendar Aug 5-25) equivalent in practice; ISO weeks match how shutdowns are scheduled.
- **Placement**: helper `_holiday_ext(dates, hol)` in `lib/matrix.py`, called inside `_frame_for_horizon`; columns appended after calendar block. `FEATURE_MIN_LAG_DAYS` = 0 for all four.
- **Comparison baseline includes Exp-1 outcome**: `compare_holiday.py` reads `v2.recency_half_life_days` from config so both arms carry whatever was adopted before.

## Risks / Trade-offs

- [4 extra features on 52-origin evaluation → noise] → single pre-registered group, no per-column ablation.
- [Bridge/AUgust collinear with dow/month] → LightGBM handles redundancy; verdict decided on MAE only.

## Migration Plan

Flag default false → no production change until adoption. Rollback = flag back to false (columns stay in matrix, dormant).

## Open Questions

(none)
