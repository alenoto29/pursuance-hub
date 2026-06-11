import numpy as np
import pandas as pd
import pytest

from lib.model_q import (HAS_LGBM, QUANTILES, QuantileModel, anti_cross,
                         daily_triplets, conformal_offsets, apply_offsets,
                         coverage_by_horizon)

FAST = {"n_estimators": 10, "num_leaves": 7, "min_child_samples": 5}


def make_xy(n=600, with_nan=True):
    rng = np.random.default_rng(7)
    X = pd.DataFrame({
        "hour": rng.integers(0, 24, n), "month": rng.integers(1, 13, n),
        "horizon": rng.integers(1, 8, n), "feat": rng.normal(size=n),
    })
    if with_nan:
        X.loc[X.sample(frac=0.3, random_state=1).index, "feat"] = np.nan
    y = 50 + 2 * X["hour"] + rng.normal(scale=5, size=n)
    return X, y


@pytest.mark.skipif(not HAS_LGBM, reason="lightgbm unavailable")
def test_lgbm_three_artifacts_nan_training_and_name():
    X, y = make_xy()
    m = QuantileModel(params=FAST).fit(X, y)  # NaN features: must not raise
    assert m.name == "lightgbm-quantile"
    assert set(m.models) == set(QUANTILES) and len(m.models) == 3
    pred = m.predict(X)
    assert list(pred.columns) == ["p10", "p50", "p90"]
    assert (pred["p10"] <= pred["p50"]).all() and (pred["p50"] <= pred["p90"]).all()


@pytest.mark.skipif(not HAS_LGBM, reason="lightgbm unavailable")
def test_sample_weight_changes_fit_none_keeps_it():
    X, y = make_xy()
    base = QuantileModel(params=FAST).fit(X, y).predict(X)
    unweighted = QuantileModel(params=FAST).fit(X, y, sample_weight=None).predict(X)
    pd.testing.assert_frame_equal(base, unweighted)  # None == pre-change behavior
    w = np.where(np.arange(len(y)) < len(y) // 4, 1.0, 1e-3)
    weighted = QuantileModel(params=FAST).fit(X, y, sample_weight=w).predict(X)
    assert not weighted["p50"].equals(base["p50"])


def test_fallback_marks_degraded_name_and_imputes():
    X, y = make_xy()
    m = QuantileModel(params=FAST, force_fallback=True).fit(X, y)
    assert "DEGRADED" in m.name
    pred = m.predict(X)
    assert pred.notna().all().all()
    assert (pred["p10"] <= pred["p90"]).all()


def test_anti_cross_sorts_crossed_rows():
    raw = np.array([[5.0, 3.0, 4.0], [1.0, 2.0, 3.0]])
    out = anti_cross(raw)
    assert out[0].tolist() == [3.0, 4.0, 5.0]
    assert out[1].tolist() == [1.0, 2.0, 3.0]


def test_daily_triplets_seven_per_origin():
    ts = pd.date_range("2026-06-16 00:00", periods=7 * 24, freq="h", tz="UTC")
    df = pd.DataFrame({
        "ts_utc": ts,
        "horizon": np.repeat(range(1, 8), 24),
        "p10": 10.0, "p50": 20.0, "p90": 30.0,
    })
    daily = daily_triplets(df)
    assert daily["horizon"].tolist() == list(range(1, 8)) or len(daily) >= 7
    assert (daily.groupby("horizon").size() <= 2).all()  # UTC days straddle local ones
    assert ((daily["p10"] <= daily["p50"]) & (daily["p50"] <= daily["p90"])).all()


def cal_frame():
    rng = np.random.default_rng(3)
    rows = []
    for h in range(1, 8):
        for i in range(50):
            p50 = 100.0
            spread = 2.0  # deliberately too narrow
            y = 100 + rng.normal(scale=2 * h)  # error grows with horizon
            rows.append({"origin": f"o{i}", "horizon": h, "date": f"d{i}",
                         "p10": p50 - spread, "p50": p50, "p90": p50 + spread, "y": y})
    return pd.DataFrame(rows)


def test_conformal_offsets_differ_per_horizon_and_fix_coverage():
    df = cal_frame()
    off = conformal_offsets(df, target_coverage=0.8)
    assert set(off) == set(range(1, 8))
    assert off[7] > off[1]  # wider correction where errors are larger
    cal = apply_offsets(df, off)
    cov = coverage_by_horizon(cal)
    assert (cov["coverage"] >= 0.70).all()  # band no longer absurdly narrow
    assert ((cal["p10"] <= cal["p50"]) & (cal["p50"] <= cal["p90"])).all()
