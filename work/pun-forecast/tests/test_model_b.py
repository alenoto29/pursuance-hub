import numpy as np
import pandas as pd
from lib.features import build_features
from lib.model_b import forecast_model_b

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 30.0)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_forecast_b_returns_horizon_rows():
    feats = build_features(_daily(), horizon=30)
    fc = forecast_model_b(feats, horizon=30, features=FEATURES,
                          params={"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1})
    assert list(fc.columns) == ["date", "pred"]
    assert len(fc) == 30
    # forecast dates strictly after last feature date
    assert fc["date"].iloc[0] > feats["date"].iloc[-1]
