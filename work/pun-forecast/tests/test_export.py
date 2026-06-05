import json
from pathlib import Path
import pandas as pd
from lib.export import write_outputs


def _forecast_obj():
    return {
        "history": [{"date": "2024-01-01", "pun": 100.0}],
        "forecast_a": [{"date": "2024-01-31", "pred": 110.0, "lo": 100.0, "hi": 120.0}],
        "forecast_b": [{"date": "2024-01-31", "pred": 108.0}],
        "metrics": {"a": {"rmse": 1, "mae": 1, "mape": 1},
                    "b": {"rmse": 2, "mae": 2, "mape": 2}},
    }


def test_write_outputs_creates_xlsx_and_json(tmp_path):
    feats = pd.DataFrame({"date": ["2024-01-01"], "pun": [100.0], "lag_30": [99.0]})
    xlsx = tmp_path / "out.xlsx"
    djson = tmp_path / "dashboard.json"
    write_outputs(_forecast_obj(), feats, xlsx, djson)
    assert xlsx.exists()
    data = json.loads(djson.read_text())
    assert "forecast_a" in data and "metrics" in data
    sheets = pd.read_excel(xlsx, sheet_name=None)
    assert set(sheets) == {"raw_daily", "features", "forecast_A", "forecast_B", "metrics"}
