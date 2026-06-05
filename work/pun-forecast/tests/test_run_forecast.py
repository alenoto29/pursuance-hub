import numpy as np
import pandas as pd
from lib.run_forecast import run_all_models

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 30.0) + np.linspace(0, 8, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_run_all_models_output_structure():
    cfg = {
        "horizon_days": 30, "backtest_holdout_days": 90, "backtest_windows": 2,
        "model_b": {"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1},
    }
    out = run_all_models(_daily(), cfg, features=FEATURES)
    assert len(out["forecast_a"]) == 30
    assert len(out["forecast_b"]) == 30
    assert {"a", "b"} <= set(out["metrics"].keys())
    for model in ("a", "b"):
        assert {"rmse", "mae", "mape"} <= set(out["metrics"][model].keys())
    assert len(out["history"]) == len(_daily())
