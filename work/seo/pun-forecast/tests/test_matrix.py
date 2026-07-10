import datetime as dt

import numpy as np
import pandas as pd
import pytest

from lib.matrix import (FEATURE_COLS, FEATURE_MIN_LAG_DAYS, HORIZONS,
                        build_training_matrix, build_origin_matrix)


def make_canon(start="2024-01-01", days=60):
    """Synthetic canonical hourly series: pun encodes its own timestamp,
    so any leakage is detectable by value."""
    start_utc = pd.Timestamp(start, tz="Europe/Rome").tz_convert("UTC")
    ts = pd.date_range(start_utc, periods=days * 24, freq="h")
    pun = np.arange(len(ts), dtype=float)  # strictly increasing, unique
    return pd.DataFrame({"ts_utc": ts, "pun": pun})


def test_row_shape_and_horizon_feature():
    canon = make_canon(days=30)
    m = build_training_matrix(canon)
    assert len(m) == len(canon) * len(HORIZONS)
    assert set(m["horizon"].unique()) == set(HORIZONS)
    assert all(c in m.columns for c in FEATURE_COLS)
    assert m["y"].notna().all()  # targets come from canon itself


def test_lag7_at_horizon7_reads_origin_minus7_not_target_minus7():
    canon = make_canon(days=60)
    m = build_training_matrix(canon)
    row = m[(m["horizon"] == 7)].dropna(subset=["pun_lag_7d"]).iloc[-1]
    ts = row["ts_utc"]
    # origin-7 = target - 14 days; pun encodes hour index so equality is exact
    expected = canon.set_index("ts_utc")["pun"].loc[ts - pd.Timedelta(hours=24 * 14)]
    not_this = canon.set_index("ts_utc")["pun"].loc[ts - pd.Timedelta(hours=24 * 7)]
    assert row["pun_lag_7d"] == expected
    assert row["pun_lag_7d"] != not_this


def test_origin_shift_changes_every_lag_feature():
    """Same target hour at horizons 1 vs 2 = origin shifted one day back:
    every lag-based feature must differ (values encode time, all unique)."""
    canon = make_canon(days=60)
    m = build_training_matrix(canon)
    ts = m[m["horizon"] == 2].dropna(subset=["pun_lag_7d", "pun_droll7"])["ts_utc"].iloc[-1]
    r1 = m[(m["ts_utc"] == ts) & (m["horizon"] == 1)].iloc[0]
    r2 = m[(m["ts_utc"] == ts) & (m["horizon"] == 2)].iloc[0]
    lag_cols = [c for c, lag in FEATURE_MIN_LAG_DAYS.items()
                if lag >= 1 and c in m.columns]
    assert lag_cols  # sanity
    for c in lag_cols:
        assert r1[c] != r2[c] or (pd.isna(r1[c]) and pd.isna(r2[c])), c


def test_early_history_lags_nan_rows_retained():
    canon = make_canon(days=20)
    m = build_training_matrix(canon)
    first_day = m[m["horizon"] == 7].sort_values("ts_utc").head(24)
    assert first_day["pun_lag_7d"].isna().all()  # before history starts
    assert len(m) == len(canon) * 7  # retained, not dropped


def test_dst_boundary_rows_neither_duplicated_nor_lost():
    start_utc = pd.Timestamp("2024-03-20", tz="Europe/Rome").tz_convert("UTC")
    ts = pd.date_range(start_utc, periods=20 * 24, freq="h")  # spans 2024-03-31 DST
    canon = pd.DataFrame({"ts_utc": ts, "pun": np.arange(len(ts), dtype=float)})
    m = build_training_matrix(canon)
    assert len(m) == len(canon) * 7
    assert not m.duplicated(subset=["ts_utc", "horizon"]).any()


def test_holiday_flag_deterministic():
    canon = make_canon(start="2024-01-01", days=10)
    m = build_training_matrix(canon)
    dates = m["ts_utc"].dt.tz_convert("Europe/Rome").dt.date
    jan1 = m[dates == dt.date(2024, 1, 1)]
    jan3 = m[dates == dt.date(2024, 1, 3)]
    assert (jan1["is_holiday"] == 1).all()   # Capodanno
    assert (jan6 := m[dates == dt.date(2024, 1, 6)])["is_holiday"].eq(1).all()  # Epifania
    assert (jan3["is_holiday"] == 0).all()


def test_holiday_ext_features_known_dates():
    """2026-06-02 (Tue) = Festa della Repubblica -> Mon 2026-06-01 is a ponte."""
    canon = make_canon(start="2026-05-25", days=14)
    m = build_training_matrix(canon)
    dates = m["ts_utc"].dt.tz_convert("Europe/Rome").dt.date
    bridge = m[dates == dt.date(2026, 6, 1)]
    holiday = m[dates == dt.date(2026, 6, 2)]
    far = m[dates == dt.date(2026, 5, 27)]  # Wed, >3d from any holiday
    assert (bridge["is_bridge"] == 1).all()
    assert (bridge["days_to_holiday"] == 1).all()
    assert (holiday["is_bridge"] == 0).all()
    assert (holiday["days_to_holiday"] == 0).all()
    assert (holiday["days_from_holiday"] == 0).all()
    assert (far["days_to_holiday"] == 3).all()      # clipped
    assert (far["days_from_holiday"] == 3).all()    # clipped
    assert (m["is_august_weeks"] == 0).all()        # no August in range


def test_holiday_ext_august_weeks():
    canon = make_canon(start="2024-08-05", days=10)
    m = build_training_matrix(canon)
    iso_week = m["ts_utc"].dt.tz_convert("Europe/Rome").dt.isocalendar().week
    assert (m.loc[iso_week.isin([32, 33, 34]).to_numpy(), "is_august_weeks"] == 1).all()


def test_gas_respects_min_lag_2d():
    canon = make_canon(start="2024-02-01", days=30)
    gas = pd.DataFrame({"session": ["2024-02-10", "2024-02-11", "2024-02-12"],
                        "delivery": ["2024-02-11", "2024-02-12", "2024-02-13"],
                        "price": [40.0, 41.0, 42.0]})
    m = build_training_matrix(canon, gas_df=gas)
    m["origin_d"] = m["origin_date"].dt.date
    # origin 2024-02-13: cutoff 02-11 -> price 41, never 42 (session 02-12 too fresh)
    rows = m[m["origin_d"] == dt.date(2024, 2, 13)].dropna(subset=["gas_da"])
    assert (rows["gas_da"] == 41.0).all()


def test_training_meteo_lead_matches_horizon():
    canon = make_canon(start="2024-05-01", days=20)
    idx = pd.date_range(canon["ts_utc"].iloc[0], periods=len(canon), freq="h")
    cols = {}
    for n in range(1, 8):
        cols[f"temperature_2m_prev_day{n}_milano"] = np.full(len(idx), 100.0 + n)
    meteo = pd.DataFrame(cols, index=idx)
    m = build_training_matrix(canon, meteo_train=meteo)
    got = m.dropna(subset=["temperature_2m_fc_milano"])
    for h in HORIZONS:
        vals = got[got["horizon"] == h]["temperature_2m_fc_milano"].unique()
        assert list(vals) == [100.0 + h]  # lead = horizon, honest information set
    # wind/radiation absent from cache -> NaN, rows retained
    assert m["wind_speed_10m_fc_roma"].isna().all()


def test_origin_matrix_shape_and_no_y():
    canon = make_canon(start="2024-01-01", days=40)
    origin = dt.date(2024, 2, 5)
    om = build_origin_matrix(canon, None, None, origin)
    assert "y" not in om.columns
    assert set(om["horizon"].unique()) == set(HORIZONS)
    assert len(om) == 7 * 24  # no DST in window
    # all PUN lags resolvable from history <= origin
    assert om["pun_lag_1d"].notna().all()


# --- live D+1 information set (fix-pun-scheduler-recovery) ---

def test_d1_feature_completeness_flags_missing_day_ahead_sources():
    """The 13:30 production reality: ENTSO-E day-ahead absent, meteo present."""
    from lib.matrix import d1_feature_completeness, ENTSOE_COLS, ENTSOE_RES_COLS
    canon = make_canon(start="2024-01-01", days=40)
    origin = dt.date(2024, 2, 5)
    om = build_origin_matrix(canon, None, None, origin,
                             entsoe_da=make_entsoe_da(canon), entsoe_res=None)
    cols = FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS
    dq = d1_feature_completeness(om, cols)
    assert dq["entsoe_load_da"] == 1.0 and dq["entsoe_gen_da"] == 1.0
    assert dq["entsoe_res"] == 0.0        # A69 never fetched
    assert dq["entsoe_load_wa"] == 0.0    # week-ahead not supplied
    assert dq["pun_lags"] == 1.0
    assert dq["meteo"] == 0.0             # no production forecast passed


def test_d1_feature_completeness_only_reports_enabled_features():
    """Disabled feature groups say nothing about data quality."""
    from lib.matrix import d1_feature_completeness
    canon = make_canon(start="2024-01-01", days=40)
    om = build_origin_matrix(canon, None, None, dt.date(2024, 2, 5))
    dq = d1_feature_completeness(om, FEATURE_COLS)  # ENTSO-E off
    assert "entsoe_gen_da" not in dq and "entsoe_res" not in dq
    assert set(dq) == {"pun_lags", "gas", "meteo"}


# --- ENTSO-E features (add-pun-entsoe-exog): availability honest by construction ---

def make_entsoe_da(canon):
    idx = pd.DatetimeIndex(canon["ts_utc"])
    return pd.DataFrame({"entsoe_load_da": np.arange(len(idx), dtype=float) + 1000.0,
                         "entsoe_gen_da": np.arange(len(idx), dtype=float) + 2000.0},
                        index=idx)


def make_entsoe_wa(start="2024-01-01", days=80):
    idx = pd.date_range(start, periods=days, freq="D")
    return pd.DataFrame({"entsoe_load_wa_min": np.arange(days, dtype=float) + 100.0,
                         "entsoe_load_wa_max": np.arange(days, dtype=float) + 500.0},
                        index=idx)


def test_entsoe_day_ahead_only_at_horizon_1():
    canon = make_canon(days=30)
    m = build_training_matrix(canon, entsoe_da=make_entsoe_da(canon))
    h1 = m[m["horizon"] == 1]
    rest = m[m["horizon"] > 1]
    assert h1["entsoe_load_da"].notna().all()
    assert h1["entsoe_gen_da"].notna().all()
    assert rest["entsoe_load_da"].isna().all()  # no day-ahead doc beyond D+1
    assert rest["entsoe_gen_da"].isna().all()


def test_entsoe_week_ahead_respects_friday_publication():
    canon = make_canon(days=60)
    m = build_training_matrix(canon, entsoe_wa=make_entsoe_wa())
    m["origin_d"] = m["origin_date"].dt.date
    # target Wed 2024-01-17 (ISO week Jan 15-21) published Fri 2024-01-12:
    target = dt.date(2024, 1, 17)
    m["target_d"] = (m["origin_date"] + pd.to_timedelta(m["horizon"], unit="D")).dt.date
    rows = m[m["target_d"] == target]
    before = rows[rows["origin_d"] < dt.date(2024, 1, 12)]
    after = rows[rows["origin_d"] >= dt.date(2024, 1, 12)]
    assert len(before) and len(after)
    assert before["entsoe_load_wa_min"].isna().all()   # origin pre-publication
    assert after["entsoe_load_wa_min"].notna().all()
    assert after["entsoe_load_wa_max"].notna().all()


def test_entsoe_absent_means_nan_columns_present():
    canon = make_canon(days=10)
    m = build_training_matrix(canon)
    from lib.matrix import ENTSOE_COLS
    for c in ENTSOE_COLS:
        assert c in m.columns and m[c].isna().all()


# --- A69 wind/solar (add-pun-entsoe-renewables): same h==1 rule, separate cols ---

def make_entsoe_res(canon):
    idx = pd.DatetimeIndex(canon["ts_utc"])
    return pd.DataFrame({"entsoe_solar_da": np.arange(len(idx), dtype=float) + 3000.0,
                         "entsoe_wind_da": np.arange(len(idx), dtype=float) + 4000.0},
                        index=idx)


def test_entsoe_res_day_ahead_only_at_horizon_1():
    canon = make_canon(days=30)
    m = build_training_matrix(canon, entsoe_res=make_entsoe_res(canon))
    h1 = m[m["horizon"] == 1]
    rest = m[m["horizon"] > 1]
    assert h1["entsoe_solar_da"].notna().all()
    assert h1["entsoe_wind_da"].notna().all()
    assert rest["entsoe_solar_da"].isna().all()
    assert rest["entsoe_wind_da"].isna().all()


def test_entsoe_res_absent_means_nan_columns_present():
    canon = make_canon(days=10)
    m = build_training_matrix(canon)
    from lib.matrix import ENTSOE_RES_COLS
    for c in ENTSOE_RES_COLS:
        assert c in m.columns and m[c].isna().all()
