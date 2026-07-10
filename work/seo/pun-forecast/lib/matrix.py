"""Feature matrix, direct horizon strategy (design add-pun-forecast-v2 D2).

One row per (origin, target hour, horizon 1-7). Every feature is computed
against the information set of the origin BY CONSTRUCTION, with declared
minimum lags in FEATURE_MIN_LAG_DAYS:
  - PUN lags: target_ts - (h+k)*24h  ==  ~same hour of origin-k  (k = 1,2,7)
  - daily-mean lags / rolling: daily means of days <= origin-1
  - gas: latest MGP-GAS session <= origin-2 (forward-filled series)
  - meteo: forecast EMITTED on the origin day (previous_day{h} columns for
    training, current 16d forecast for production) — never observations
  - calendar: deterministic on the target (lag 0)
"""
import datetime as dt
from zoneinfo import ZoneInfo

import holidays as holidays_lib
import numpy as np
import pandas as pd

ROME = ZoneInfo("Europe/Rome")
HORIZONS = tuple(range(1, 8))
METEO_VARS = ["temperature_2m", "wind_speed_10m", "shortwave_radiation"]
CITIES = ["milano", "roma", "napoli"]
PUN_LAGS = (1, 2, 7)
DMEAN_LAGS = (1, 2, 7)
GAS_MIN_LAG_DAYS = 2

CALENDAR_COLS = ["horizon", "hour", "dow", "month", "doy", "is_weekend", "is_holiday"]
METEO_COLS = [f"{v}_fc_{c}" for v in METEO_VARS for c in CITIES]
PUN_COLS = ([f"pun_lag_{k}d" for k in PUN_LAGS]
            + [f"pun_dmean_lag{k}" for k in DMEAN_LAGS] + ["pun_droll7"])
FEATURE_COLS = CALENDAR_COLS + PUN_COLS + ["gas_da"] + METEO_COLS

# ENTSO-E (tier 2, add-pun-entsoe-exog): kept OUT of FEATURE_COLS — they enter
# training only via the config flag v2.entsoe_features after the MAE comparison.
# da_* = day-ahead forecast, published at origin for origin+1 ONLY (h>=2 NaN);
# wa_* = week-ahead daily min/max, available from the Friday of the target's
# previous ISO week (lib/fetch_entsoe.wa_available_from).
ENTSOE_DA_COLS = ["entsoe_load_da", "entsoe_gen_da"]
ENTSOE_WA_COLS = ["entsoe_load_wa_min", "entsoe_load_wa_max"]
ENTSOE_COLS = ENTSOE_DA_COLS + ENTSOE_WA_COLS
# A69 wind & solar day-ahead (add-pun-entsoe-renewables): separate gate, separate
# flag v2.entsoe_res_features — same honest availability rule as da_* (h==1 only).
ENTSOE_RES_COLS = ["entsoe_solar_da", "entsoe_wind_da"]
# Extended calendar events (add-pun-holiday-features): deterministic on the
# target date (lag 0), always built, training use behind v2.holiday_ext_features.
HOLIDAY_EXT_COLS = ["is_bridge", "days_to_holiday", "days_from_holiday",
                    "is_august_weeks"]
HOLIDAY_DIST_CLIP = 3

# Neighbor day-ahead prices (add-pun-neighbor-prices): SDAC-coupled zones,
# any delivery day <= origin is known at origin. Kept OUT of FEATURE_COLS —
# training use behind v2.entsoe_price_features after the MAE comparison.
NEIGHBOR_ZONES = ("fr", "ch", "at")
NEIGHBOR_PRICE_COLS = ([f"price_{z}_lag1d" for z in NEIGHBOR_ZONES]
                       + [f"price_{z}_dmean_lag1" for z in NEIGHBOR_ZONES])

# Live data-quality groups: which sources the D+1 row of a production origin
# matrix actually received. Deterministic columns (calendar, holiday) are
# excluded — they cannot be missing, so they carry no information about the
# state of the feeds at the cutoff.
FEATURE_GROUPS = {
    "pun_lags": PUN_COLS,
    "gas": ["gas_da"],
    "meteo": METEO_COLS,
    "entsoe_load_da": ["entsoe_load_da"],
    "entsoe_gen_da": ["entsoe_gen_da"],
    "entsoe_load_wa": ENTSOE_WA_COLS,
    "entsoe_res": ENTSOE_RES_COLS,
}

FEATURE_MIN_LAG_DAYS = {
    **{c: 0 for c in CALENDAR_COLS},          # deterministic
    **{f"pun_lag_{k}d": k for k in PUN_LAGS},
    **{f"pun_dmean_lag{k}": k for k in DMEAN_LAGS},
    "pun_droll7": 1,
    "gas_da": GAS_MIN_LAG_DAYS,
    **{c: 0 for c in METEO_COLS},             # forecast emitted at origin, lead = horizon
    **{c: 0 for c in ENTSOE_COLS},            # availability enforced per-row (h==1 / Friday rule)
    **{c: 0 for c in ENTSOE_RES_COLS},        # day-ahead only: h==1, NaN otherwise
    **{c: 0 for c in HOLIDAY_EXT_COLS},       # deterministic
    **{c: 1 for c in NEIGHBOR_PRICE_COLS},
}


def _holidays_for(years):
    return holidays_lib.country_holidays("IT", years=sorted(set(years)))


def _holiday_ext(dates, hol):
    """Extended calendar-event features for a sequence of datetime.date.

    Daily lookup table over the span ±1 step margin, then mapped per date:
      is_bridge          weekday, not holiday, between holiday and weekend/holiday
      days_to_holiday    days until next holiday, clipped at HOLIDAY_DIST_CLIP
      days_from_holiday  days since previous holiday, clipped likewise
      is_august_weeks    ISO weeks 32-34 (industrial shutdown)
    """
    idx = pd.date_range(min(dates) - pd.Timedelta(days=HOLIDAY_DIST_CLIP + 2),
                        max(dates) + pd.Timedelta(days=HOLIDAY_DIST_CLIP + 2), freq="D")
    is_hol = pd.Series([d.date() in hol for d in idx], index=idx)
    is_off = is_hol | (idx.dayofweek >= 5)  # holiday or weekend

    prev_h = pd.Series(pd.NaT, index=idx)
    prev_h[is_hol] = idx[is_hol]
    prev_h = prev_h.ffill()
    next_h = pd.Series(pd.NaT, index=idx)
    next_h[is_hol] = idx[is_hol]
    next_h = next_h.bfill()
    days_from = (idx - prev_h).dt.days.fillna(HOLIDAY_DIST_CLIP).clip(upper=HOLIDAY_DIST_CLIP)
    days_to = (next_h - idx).dt.days.fillna(HOLIDAY_DIST_CLIP).clip(upper=HOLIDAY_DIST_CLIP)

    weekday = idx.dayofweek < 5
    nb_off_before = is_off.shift(1, fill_value=False).to_numpy()
    nb_off_after = is_off.shift(-1, fill_value=False).to_numpy()
    nb_hol_before = is_hol.shift(1, fill_value=False).to_numpy()
    nb_hol_after = is_hol.shift(-1, fill_value=False).to_numpy()
    bridge = (weekday & ~is_hol.to_numpy()
              & ((nb_hol_before & nb_off_after) | (nb_hol_after & nb_off_before)))

    table = pd.DataFrame({
        "is_bridge": bridge.astype(int),
        "days_to_holiday": days_to.to_numpy(),
        "days_from_holiday": days_from.to_numpy(),
        "is_august_weeks": idx.isocalendar().week.isin((32, 33, 34)).astype(int).to_numpy(),
    }, index=idx)
    return table.reindex(pd.DatetimeIndex(pd.to_datetime(list(dates))))


def _gas_series(gas_df):
    """Forward-filled daily series: value at date D = latest session <= D."""
    if gas_df is None or gas_df.empty:
        return None
    s = pd.Series(gas_df["price"].to_numpy(),
                  index=pd.to_datetime(gas_df["session"])).sort_index()
    full = pd.date_range(s.index.min(), s.index.max() + pd.Timedelta(days=30), freq="D")
    return s.groupby(level=0).last().reindex(full).ffill()


def _entsoe_features(f, ts_index, h, entsoe_da, entsoe_wa, entsoe_res=None):
    """ENTSO-E columns with availability enforced per row (honest by
    construction): day-ahead only at h==1, week-ahead only when the origin
    is on/after the Friday-of-previous-ISO-week publication of the target."""
    from lib.fetch_entsoe import wa_available_from
    for source, cols in ((entsoe_da, ENTSOE_DA_COLS), (entsoe_res, ENTSOE_RES_COLS)):
        for col in cols:
            if source is not None and h == 1 and col in source.columns:
                f[col] = source[col].reindex(ts_index).to_numpy()
            else:
                f[col] = np.nan
    target_days = f["origin_date"] + pd.Timedelta(days=h)
    if entsoe_wa is not None and not entsoe_wa.empty:
        avail = (f["origin_date"] >= wa_available_from(target_days).to_numpy()).to_numpy()
        for col in ENTSOE_WA_COLS:
            if col in entsoe_wa.columns:
                vals = entsoe_wa[col].reindex(pd.DatetimeIndex(target_days)).to_numpy()
                f[col] = np.where(avail, vals, np.nan)
            else:
                f[col] = np.nan
    else:
        for col in ENTSOE_WA_COLS:
            f[col] = np.nan


def _neighbor_price_features(f, ts_index, h, neighbor_prices):
    """price_<z>_lag1d: same hour of day origin-1 (target_ts - (h+1)*24h,
    mirrors pun_lag_1d). price_<z>_dmean_lag1: daily mean of origin-1
    (mirrors pun_dmean_lag1). Zones missing from the cache stay NaN."""
    for z in NEIGHBOR_ZONES:
        col = f"price_{z}"
        if neighbor_prices is None or col not in getattr(neighbor_prices, "columns", []):
            f[f"{col}_lag1d"] = np.nan
            f[f"{col}_dmean_lag1"] = np.nan
            continue
        s = neighbor_prices[col]
        f[f"{col}_lag1d"] = s.reindex(ts_index - pd.Timedelta(hours=24 * (h + 1))).to_numpy()
        loc_dates = pd.to_datetime([t.date() for t in s.index.tz_convert(ROME)])
        dmean = s.groupby(loc_dates).mean()
        f[f"{col}_dmean_lag1"] = dmean.reindex(f["origin_date"] - pd.Timedelta(days=1)).to_numpy()


def _frame_for_horizon(ts_index, h, s, daily, droll7, gas_s, hol, meteo_getter,
                       entsoe_da=None, entsoe_wa=None, entsoe_res=None,
                       neighbor_prices=None):
    """Features for all target hours in ts_index at horizon h. No y column."""
    loc = ts_index.tz_convert(ROME)
    f = pd.DataFrame({"ts_utc": ts_index})
    f["horizon"] = h
    f["hour"] = loc.hour
    f["dow"] = loc.dayofweek
    f["month"] = loc.month
    f["doy"] = loc.dayofyear
    f["is_weekend"] = (loc.dayofweek >= 5).astype(int)
    dates = [t.date() for t in loc]
    f["is_holiday"] = [int(d in hol) for d in dates]
    f["origin_date"] = pd.to_datetime(dates) - pd.Timedelta(days=h)
    ext = _holiday_ext(dates, hol)
    for col in HOLIDAY_EXT_COLS:
        f[col] = ext[col].to_numpy()

    for k in PUN_LAGS:
        f[f"pun_lag_{k}d"] = s.reindex(ts_index - pd.Timedelta(hours=24 * (h + k))).to_numpy()
    for k in DMEAN_LAGS:
        f[f"pun_dmean_lag{k}"] = daily.reindex(f["origin_date"] - pd.Timedelta(days=k)).to_numpy()
    f["pun_droll7"] = droll7.reindex(f["origin_date"] - pd.Timedelta(days=1)).to_numpy()

    if gas_s is not None:
        f["gas_da"] = gas_s.reindex(f["origin_date"] - pd.Timedelta(days=GAS_MIN_LAG_DAYS)).to_numpy()
    else:
        f["gas_da"] = np.nan

    meteo = meteo_getter(ts_index, h)
    for col in METEO_COLS:
        f[col] = meteo[col].to_numpy() if (meteo is not None and col in meteo) else np.nan
    _entsoe_features(f, ts_index, h, entsoe_da, entsoe_wa, entsoe_res=entsoe_res)
    _neighbor_price_features(f, ts_index, h, neighbor_prices)
    return f


def _pun_context(canon):
    s = canon.sort_values("ts_utc").set_index("ts_utc")["pun"]
    loc_dates = [t.date() for t in s.index.tz_convert(ROME)]
    daily = s.groupby(pd.to_datetime(loc_dates)).mean()
    droll7 = daily.rolling(7, min_periods=7).mean()
    return s, daily, droll7


def _training_meteo_getter(meteo_train):
    def getter(ts_index, h):
        if meteo_train is None or meteo_train.empty:
            return None
        rename = {f"{v}_prev_day{h}_{c}": f"{v}_fc_{c}" for v in METEO_VARS for c in CITIES}
        avail = [c for c in rename if c in meteo_train.columns]
        return meteo_train.reindex(ts_index)[avail].rename(columns=rename)
    return getter


def _production_meteo_getter(meteo_forecast):
    def getter(ts_index, h):
        if meteo_forecast is None or meteo_forecast.empty:
            return None
        rename = {f"{v}_{c}": f"{v}_fc_{c}" for v in METEO_VARS for c in CITIES}
        avail = [c for c in rename if c in meteo_forecast.columns]
        return meteo_forecast.reindex(ts_index)[avail].rename(columns=rename)
    return getter


def build_training_matrix(canon, gas_df=None, meteo_train=None, horizons=HORIZONS,
                          entsoe_da=None, entsoe_wa=None, entsoe_res=None,
                          neighbor_prices=None):
    """canon[ts_utc, pun] (+ exog) -> matrix with origin_date, ts_utc, y, FEATURE_COLS.

    Rows with NaN features are retained (LightGBM handles them); rows without
    a target y do not exist by construction (targets come from canon itself).
    """
    s, daily, droll7 = _pun_context(canon)
    gas_s = _gas_series(gas_df)
    hol = _holidays_for([d.year for d in daily.index] + [daily.index[-1].year + 1])
    getter = _training_meteo_getter(meteo_train)
    frames = []
    for h in horizons:
        f = _frame_for_horizon(s.index, h, s, daily, droll7, gas_s, hol, getter,
                               entsoe_da=entsoe_da, entsoe_wa=entsoe_wa,
                               entsoe_res=entsoe_res, neighbor_prices=neighbor_prices)
        f["y"] = s.to_numpy()
        frames.append(f)
    return pd.concat(frames, ignore_index=True)


def d1_feature_completeness(origin_matrix, feature_cols):
    """{group: fraction of non-NaN cells} on the D+1 rows of a live origin.

    This is the information set the model actually received at the cutoff — the
    backtest replays historical rows where these are always present, so a gap
    here is training-serving skew, not a normal missing value."""
    d1 = origin_matrix[origin_matrix["horizon"] == 1]
    out = {}
    for group, cols in FEATURE_GROUPS.items():
        used = [c for c in cols if c in feature_cols and c in origin_matrix.columns]
        if not used:
            continue
        out[group] = (round(float(d1[used].notna().to_numpy().mean()), 4)
                      if len(d1) else 0.0)
    return out


def build_origin_matrix(canon, gas_df, meteo_forecast, origin_date, horizons=HORIZONS,
                        entsoe_da=None, entsoe_wa=None, entsoe_res=None,
                        neighbor_prices=None):
    """Feature matrix for a live origin: targets = all local hours of
    origin+1 .. origin+7 (DST-aware row counts). No y column."""
    s, daily, droll7 = _pun_context(canon)
    gas_s = _gas_series(gas_df)
    hol = _holidays_for([origin_date.year, origin_date.year + 1])
    getter = _production_meteo_getter(meteo_forecast)
    frames = []
    for h in horizons:
        d = origin_date + dt.timedelta(days=h)
        start = dt.datetime(d.year, d.month, d.day, tzinfo=ROME).astimezone(dt.timezone.utc)
        d2 = d + dt.timedelta(days=1)
        end = dt.datetime(d2.year, d2.month, d2.day, tzinfo=ROME).astimezone(dt.timezone.utc)
        ts = pd.date_range(start, end - pd.Timedelta(hours=1), freq="h", tz="UTC")
        frames.append(_frame_for_horizon(ts, h, s, daily, droll7, gas_s, hol, getter,
                                         entsoe_da=entsoe_da, entsoe_wa=entsoe_wa,
                                         entsoe_res=entsoe_res,
                                         neighbor_prices=neighbor_prices))
    return pd.concat(frames, ignore_index=True)
