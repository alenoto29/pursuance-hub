import json
import numpy as np
import pandas as pd
from lib.run_forecast import run_all_models
from lib.export import write_outputs

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 110 + 15 * np.sin(np.arange(n) / 30.0) + np.linspace(0, 10, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_end_to_end_modeling_contract(tmp_path):
    cfg = {
        "horizon_days": 30, "backtest_holdout_days": 90, "backtest_windows": 2,
        "model_b": {"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1},
    }
    out = run_all_models(_daily(), cfg, features=FEATURES)
    assert len(out["forecast_a"]) == 30
    # band ordering holds
    for r in out["forecast_a"]:
        assert r["lo"] <= r["pred"] <= r["hi"]

    feats = pd.DataFrame(out["history"])  # minimal stand-in for features sheet
    xlsx = tmp_path / "out.xlsx"
    djson = tmp_path / "dashboard.json"
    write_outputs(out, feats, xlsx, djson)
    data = json.loads(djson.read_text())
    assert len(data["forecast_b"]) == 30
    assert {"a", "b"} <= set(data["metrics"].keys())
