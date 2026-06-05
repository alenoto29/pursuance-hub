import numpy as np
import pandas as pd
from lib.features import build_features


def _series(n=800):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 7.0)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_build_features_columns_present():
    df = build_features(_series(), horizon=30)
    for col in ["dow", "month", "doy", "year", "is_weekend",
                "lag_30", "lag_365", "roll_30"]:
        assert col in df.columns


def test_lag_30_equals_value_30_rows_earlier():
    src = _series()
    df = build_features(src, horizon=30)
    # lag_30 at row i == pun at row i-30 (after NaN rows dropped, align via date)
    merged = df.set_index("date")
    some_date = df["date"].iloc[100]
    prior = pd.Timestamp(some_date) - pd.Timedelta(days=30)
    assert round(merged.loc[some_date, "lag_30"], 6) == round(
        merged.loc[prior.strftime("%Y-%m-%d"), "pun"], 6)


def test_no_nan_rows_returned():
    df = build_features(_series(), horizon=30)
    assert not df.isna().any().any()
