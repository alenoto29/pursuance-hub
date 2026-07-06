"""End-to-end v2 contract on synthetic fixture: canonical hourly series ->
training matrix -> quantile fit -> live origin forecast -> archive write."""
import datetime as dt
import json

import numpy as np
import pandas as pd

from lib.matrix import FEATURE_COLS, build_training_matrix, build_origin_matrix
from lib.model_q import QuantileModel, daily_triplets
from lib.archive import write_forecast


def _canon(start="2024-01-01", days=120):
    start_utc = pd.Timestamp(start, tz="Europe/Rome").tz_convert("UTC")
    ts = pd.date_range(start_utc, periods=days * 24, freq="h")
    rng = np.random.default_rng(0)
    pun = 100 + 15 * np.sin(np.arange(len(ts)) * 2 * np.pi / 24) + rng.normal(0, 3, len(ts))
    return pd.DataFrame({"ts_utc": ts, "pun": pun})


def test_end_to_end_v2_contract(tmp_path):
    canon = _canon()
    matrix = build_training_matrix(canon)  # no exog: NaN features allowed
    train = matrix.dropna(subset=["y"])

    model = QuantileModel(params={"n_estimators": 30})
    model.fit(train[FEATURE_COLS], train["y"])

    origin = canon["ts_utc"].iloc[-1].tz_convert("Europe/Rome").date()
    om = build_origin_matrix(canon, None, None, origin)
    preds = model.predict(om[FEATURE_COLS])

    live = om[["ts_utc", "horizon"]].copy()
    live[["p10", "p50", "p90"]] = preds
    daily = daily_triplets(live).sort_values("horizon").drop_duplicates("horizon")

    assert len(daily) == 7
    assert ((daily["p10"] <= daily["p50"]) & (daily["p50"] <= daily["p90"])).all()

    path = write_forecast(
        tmp_path, origin, daily,
        model_info={"name": model.name},
        information_set={"pun_max_date": str(origin)},
        calibration={"method": "none"},
        anchor={"last_known_week_mean": 100.0, "last_known_week": "x/y"})
    data = json.loads(path.read_text())
    assert data["schema_version"] == 1
    assert len(data["daily"]) == 7
    assert [r["horizon"] for r in data["daily"]] == list(range(1, 8))
    first = dt.date.fromisoformat(data["daily"][0]["date"])
    assert first == origin + dt.timedelta(days=1)
