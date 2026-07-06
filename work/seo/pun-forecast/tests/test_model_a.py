import numpy as np
import pandas as pd
from lib.model_a import forecast_model_a


def _daily(n=500):
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 7.0) + np.linspace(0, 5, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_forecast_a_shape_and_band_order():
    fc = forecast_model_a(_daily(), horizon=30)
    assert list(fc.columns) == ["date", "pred", "lo", "hi"]
    assert len(fc) == 30
    assert (fc["lo"] <= fc["pred"]).all()
    assert (fc["pred"] <= fc["hi"]).all()
    assert fc["date"].iloc[0] > _daily()["date"].iloc[-1]
