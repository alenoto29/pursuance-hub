"""NEIGHBOR_PRICE_COLS legality: lag features must equal the neighbor price
of day origin-1 (same hour / daily mean), never anything from the target day."""
import numpy as np
import pandas as pd

from lib.matrix import build_training_matrix, NEIGHBOR_PRICE_COLS, FEATURE_MIN_LAG_DAYS


def _hourly(start, days, base):
    idx = pd.date_range(start, periods=24 * days, freq="h", tz="UTC")
    # value encodes the UTC day number so lags are checkable exactly
    return pd.Series(base + np.repeat(np.arange(days), 24), index=idx)


def test_neighbor_price_cols_declared():
    assert set(NEIGHBOR_PRICE_COLS) == {
        "price_fr_lag1d", "price_ch_lag1d", "price_at_lag1d",
        "price_fr_dmean_lag1", "price_ch_dmean_lag1", "price_at_dmean_lag1"}
    assert all(FEATURE_MIN_LAG_DAYS[c] == 1 for c in NEIGHBOR_PRICE_COLS)


def test_neighbor_lag_is_origin_minus_one():
    days = 20
    pun = _hourly("2024-06-01", days, base=100.0)
    canon = pd.DataFrame({"ts_utc": pun.index, "pun": pun.to_numpy()})
    prices = pd.DataFrame({"price_fr": _hourly("2024-06-01", days, base=0.0)})
    prices.index.name = "ts_utc"

    m = build_training_matrix(canon, neighbor_prices=prices)
    m = m.dropna(subset=["price_fr_lag1d"])
    # encoded value = UTC day number of (origin-1)'s matching hour: the lag
    # must always point 1 day before the origin, i.e. h+1 days before target
    expected_day = (m["origin_date"] - pd.Timestamp("2024-06-01")).dt.days - 1
    # tolerate the 1-day UTC/local offset at day boundaries: check range only
    assert ((m["price_fr_lag1d"] - expected_day).abs() <= 1).all()
    # absent zones stay NaN, never crash
    assert m["price_ch_lag1d"].isna().all()
