import numpy as np
import pandas as pd
from lib.features import build_features
from lib.model_a import forecast_model_a
from lib.model_b import forecast_model_b
from lib.backtest import metrics


def _backtest(daily, cfg, features):
    """Walk-forward: for each window, train on data up to a cutoff, forecast
    `horizon` days, compare to held-out actuals. Returns per-model metric dicts."""
    h = cfg["horizon_days"]
    n_win = cfg["backtest_windows"]
    holdout = cfg["backtest_holdout_days"]
    daily = daily.sort_values("date").reset_index(drop=True)
    a_true, a_pred, b_true, b_pred = [], [], [], []

    # evenly spaced cutoffs inside the holdout tail
    cut_points = np.linspace(len(daily) - holdout, len(daily) - h, n_win).astype(int)
    for cut in cut_points:
        train = daily.iloc[:cut]
        actual = daily.iloc[cut:cut + h]
        if len(actual) < h:
            continue
        fa = forecast_model_a(train, horizon=h)
        feats = build_features(train, horizon=h)
        fb = forecast_model_b(feats, horizon=h, features=features,
                              params=cfg["model_b"])
        a_true.extend(actual["pun"].values); a_pred.extend(fa["pred"].values[:len(actual)])
        b_true.extend(actual["pun"].values[:len(fb)]); b_pred.extend(fb["pred"].values)
    return {
        "a": metrics(a_true, a_pred) if a_true else {"rmse": None, "mae": None, "mape": None},
        "b": metrics(b_true, b_pred) if b_true else {"rmse": None, "mae": None, "mape": None},
    }


def run_all_models(daily, cfg, features):
    """Produce live forecasts (A+B) on full history + backtest metrics."""
    h = cfg["horizon_days"]
    fa = forecast_model_a(daily, horizon=h)
    feats = build_features(daily, horizon=h)
    fb = forecast_model_b(feats, horizon=h, features=features, params=cfg["model_b"])
    return {
        "history": daily.to_dict(orient="records"),
        "forecast_a": fa.to_dict(orient="records"),
        "forecast_b": fb.to_dict(orient="records"),
        "metrics": _backtest(daily, cfg, features),
    }
