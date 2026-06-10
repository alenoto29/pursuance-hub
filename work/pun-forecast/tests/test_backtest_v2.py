import numpy as np
import pandas as pd
import pytest

import lib.backtest_v2 as bt
from lib.matrix import build_training_matrix
from tests.test_matrix import make_canon

FAST = {"n_estimators": 5, "num_leaves": 7, "min_child_samples": 5}


class SpyModel:
    """Records y of each training set; predicts constants."""
    calls = []

    def __init__(self, params=None, force_fallback=False):
        pass

    def fit(self, X, y):
        SpyModel.calls.append({"n": len(y), "y_max": float(np.max(y))})
        return self

    def predict(self, X):
        return pd.DataFrame({"p10": 1.0, "p50": 2.0, "p90": 3.0}, index=X.index)


def test_origin_isolation_no_training_rows_beyond_origin(monkeypatch):
    canon = make_canon(days=80)  # pun encodes hour index
    matrix = build_training_matrix(canon)
    matrix["target_date"] = bt._target_date_col(matrix)
    origin = matrix["origin_date"].max() - pd.Timedelta(days=10)

    SpyModel.calls = []
    monkeypatch.setattr(bt, "QuantileModel", SpyModel)
    bt.run_walk_forward(matrix, origins=[origin])
    assert len(SpyModel.calls) == 1
    # max trainable y = value of the last hour whose LOCAL day <= origin
    legal = matrix[matrix["target_date"] <= origin]["y"].max()
    illegal_exists = (matrix["y"] > legal).any()
    assert illegal_exists  # sanity: future data did exist to leak
    assert SpyModel.calls[0]["y_max"] == legal


def test_window_flag_changes_training_span(monkeypatch):
    canon = make_canon(days=90)
    matrix = build_training_matrix(canon)
    origin = matrix["origin_date"].max() - pd.Timedelta(days=10)

    monkeypatch.setattr(bt, "ROLLING_DAYS", 30)
    SpyModel.calls = []
    monkeypatch.setattr(bt, "QuantileModel", SpyModel)
    bt.run_walk_forward(matrix, origins=[origin], train_window="expanding")
    bt.run_walk_forward(matrix, origins=[origin], train_window="rolling_3y")
    n_exp, n_roll = SpyModel.calls[0]["n"], SpyModel.calls[1]["n"]
    assert n_roll < n_exp


def test_train_slice_honors_window_for_live_fit(monkeypatch):
    """03_train_forecast's final fit must use the same windowing as the
    walk-forward, else the product model contradicts the backtest evidence."""
    canon = make_canon(days=90)
    matrix = build_training_matrix(canon)
    origin = matrix["origin_date"].max()

    monkeypatch.setattr(bt, "ROLLING_DAYS", 30)
    full = bt.train_slice(matrix, origin, "expanding")
    rolled = bt.train_slice(matrix, origin, "rolling_3y")
    assert len(rolled) < len(full)
    cutoff = origin - pd.Timedelta(days=30)
    assert (bt._target_date_col(rolled) > cutoff).all()
    assert full["y"].notna().all() and rolled["y"].notna().all()


def test_baseline_alignment_identical_origin_horizon_sets():
    canon = make_canon(days=80)
    daily = (pd.DataFrame({
        "date": canon["ts_utc"].dt.tz_convert("Europe/Rome").dt.strftime("%Y-%m-%d"),
        "pun": canon["pun"]}).groupby("date", as_index=False)["pun"].mean())
    origins = [pd.Timestamp("2024-02-20"), pd.Timestamp("2024-02-27")]
    base = bt.baselines_daily(daily, origins)
    assert set(base["origin"].unique()) == set(origins)
    for o in origins:
        assert sorted(base[base["origin"] == o]["horizon"]) == list(range(1, 8))
    assert base[["persistence", "seasonal_naive_7d", "rolling_mean_7d"]].notna().all().all()


def synth_eval_inputs(fail_horizon=None):
    """Model clearly beats naive everywhere except fail_horizon."""
    rows_m, rows_b = [], []
    origins = [pd.Timestamp("2026-01-05") + pd.Timedelta(days=7 * i) for i in range(10)]
    rng = np.random.default_rng(5)
    for o in origins:
        for h in range(1, 8):
            date = (o + pd.Timedelta(days=h)).strftime("%Y-%m-%d")
            y = 100.0
            model_err = 20.0 if h == fail_horizon else 1.0
            rows_m.append({"origin": o, "horizon": h, "date": date,
                           "p10": y - 5, "p50": y + rng.normal(scale=model_err),
                           "p90": y + 5, "y": y})
            rows_b.append({"origin": o, "horizon": h, "date": date, "y": y,
                           "persistence": y + rng.normal(scale=8),
                           "seasonal_naive_7d": y + rng.normal(scale=8),
                           "rolling_mean_7d": y + rng.normal(scale=8)})
    return pd.DataFrame(rows_m), pd.DataFrame(rows_b)


def test_gate_pass_when_beating_naive_everywhere():
    daily, base = synth_eval_inputs()
    hourly = daily.rename(columns={"date": "ts_utc"}).assign(
        ts_utc=pd.to_datetime(daily["date"]).dt.tz_localize("UTC"))
    res = bt.evaluate(daily, hourly, base)
    assert res["gate"]["pass"] is True
    assert set(res["gate"]["per_horizon"]) == set(range(1, 8))


def test_gate_fail_on_one_horizon_overall_fail_but_completes():
    daily, base = synth_eval_inputs(fail_horizon=7)
    hourly = daily.rename(columns={"date": "ts_utc"}).assign(
        ts_utc=pd.to_datetime(daily["date"]).dt.tz_localize("UTC"))
    res = bt.evaluate(daily, hourly, base)
    assert res["gate"]["per_horizon"][7]["pass"] is False
    assert res["gate"]["per_horizon"][1]["pass"] is True
    assert res["gate"]["pass"] is False
    assert res["diagnostics"]["hourly_day_ahead"] is not None  # still reported


def test_end_to_end_walk_forward_tiny():
    canon = make_canon(days=70)
    matrix = build_training_matrix(canon)
    origins = [matrix["origin_date"].max() - pd.Timedelta(days=d) for d in (14, 8)]
    hourly, daily = bt.run_walk_forward(matrix, origins=origins, params=FAST)
    assert not hourly.empty and not daily.empty
    assert set(hourly["origin"].unique()) == set(origins)
    assert ((hourly["p10"] <= hourly["p50"]) & (hourly["p50"] <= hourly["p90"])).all()
    assert {"origin", "date", "horizon", "p10", "p50", "p90", "y"} <= set(daily.columns)
