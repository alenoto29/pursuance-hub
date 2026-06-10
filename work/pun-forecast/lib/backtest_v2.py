"""Walk-forward backtest, weekly origins, retrain per origin (design D8).

The only admitted backtest: stand at a past origin, train only on targets
<= origin, forecast D+1..D+7, score, advance. Baselines (persistence,
seasonal-naive-7d, rolling-mean-7d) computed on identical (origin, horizon)
sets. Publication gate: beat seasonal-naive daily MAE on ALL horizons with
config thresholds — verdict reported, never blocking.
"""
import numpy as np
import pandas as pd

from lib.matrix import FEATURE_COLS
from lib.model_q import QuantileModel

DEFAULT_GATE = {1: 0.15, 2: 0.15, 3: 0.10, 4: 0.10, 5: 0.05, 6: 0.05, 7: 0.05}
ROLLING_DAYS = 3 * 365


def weekly_origins(matrix, n_origins=52):
    """Last ~n_origins weekly origin dates. An origin is eligible when all its
    7 target days are realized (y present) so the forecast can be scored."""
    last_target = matrix["origin_date"].max()
    last_origin = last_target - pd.Timedelta(days=7)
    origins = pd.date_range(end=last_origin, periods=n_origins, freq="7D")
    first_valid = matrix["origin_date"].min() + pd.Timedelta(days=30)
    return [o for o in origins if o >= first_valid]


def _target_date_col(matrix):
    return matrix["ts_utc"].dt.tz_convert("Europe/Rome").dt.normalize().dt.tz_localize(None)


def train_slice(matrix, origin, train_window="expanding"):
    """Training rows legal at `origin`: realized targets with local date <=
    origin, optionally restricted to the last ROLLING_DAYS. Shared by the
    walk-forward and the live fit in 03_train_forecast (same evidence base)."""
    target_date = (matrix["target_date"] if "target_date" in matrix
                   else _target_date_col(matrix))
    train = matrix[target_date <= origin]
    if train_window == "rolling_3y":
        train = train[target_date.loc[train.index] > origin - pd.Timedelta(days=ROLLING_DAYS)]
    return train.dropna(subset=["y"])


def run_walk_forward(matrix, origins=None, train_window="expanding",
                     params=None, force_fallback=False, feature_cols=None):
    """Returns (hourly_preds, daily_preds) DataFrames with origin, horizon,
    triplets and realized y. Retrains the quantile model at every origin.
    feature_cols defaults to FEATURE_COLS (product set); the ENTSO-E
    comparison run passes FEATURE_COLS + ENTSOE_COLS explicitly."""
    feature_cols = list(feature_cols) if feature_cols is not None else list(FEATURE_COLS)
    matrix = matrix.copy()
    matrix["target_date"] = _target_date_col(matrix)
    if origins is None:
        origins = weekly_origins(matrix)
    hourly_parts = []
    for origin in origins:
        train = train_slice(matrix, origin, train_window)
        test = matrix[matrix["origin_date"] == origin].dropna(subset=["y"])
        if train.empty or test.empty:
            continue
        model = QuantileModel(params=params, force_fallback=force_fallback)
        model.fit(train[feature_cols], train["y"])
        preds = model.predict(test[feature_cols])
        out = test[["ts_utc", "horizon", "y"]].reset_index(drop=True)
        out[["p10", "p50", "p90"]] = preds.reset_index(drop=True)
        out["origin"] = origin
        hourly_parts.append(out)
    if not hourly_parts:
        return pd.DataFrame(), pd.DataFrame()
    hourly = pd.concat(hourly_parts, ignore_index=True)
    local_date = hourly["ts_utc"].dt.tz_convert("Europe/Rome").dt.strftime("%Y-%m-%d")
    daily = (hourly.assign(date=local_date)
             .groupby(["origin", "date", "horizon"], as_index=False)
             [["p10", "p50", "p90", "y"]].mean()
             .sort_values(["origin", "date", "horizon"]).reset_index(drop=True))
    return hourly, daily


def baselines_daily(pun_daily, origins, horizons=range(1, 8)):
    """Daily baselines on identical (origin, horizon) pairs.

    pun_daily: DataFrame[date(str), pun]. Values used are all <= origin
    (persistence = day of origin, known since the day-ahead auction)."""
    s = pd.Series(pun_daily["pun"].to_numpy(),
                  index=pd.to_datetime(pun_daily["date"]))
    rows = []
    for origin in origins:
        roll7 = s.loc[origin - pd.Timedelta(days=6):origin]
        for h in horizons:
            target = origin + pd.Timedelta(days=h)
            if target not in s.index:
                continue
            rows.append({
                "origin": origin, "horizon": h, "date": target.strftime("%Y-%m-%d"),
                "y": float(s.loc[target]),
                "persistence": float(s.get(origin, np.nan)),
                "seasonal_naive_7d": float(s.get(target - pd.Timedelta(days=7), np.nan)),
                "rolling_mean_7d": float(roll7.mean()) if len(roll7) else np.nan,
            })
    return pd.DataFrame(rows)


def _metrics(y, pred):
    err = pred - y
    mask = ~(np.isnan(err))
    y, err = y[mask], err[mask]
    if len(err) == 0:
        return {"mae": None, "rmse": None, "mape": None, "n": 0}
    # zero-price hours would make mape NaN (invalid JSON downstream): nanmean
    mape = np.nanmean(np.abs(err / np.where(y == 0, np.nan, y))) * 100
    return {"mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err ** 2))),
            "mape": float(mape) if np.isfinite(mape) else None,
            "n": int(len(err))}


def metrics_by_horizon(df, pred_col, y_col="y"):
    return {int(h): _metrics(grp[y_col].to_numpy(), grp[pred_col].to_numpy())
            for h, grp in df.groupby("horizon")}


def evaluate(daily_preds, hourly_preds, base_df, gate_thresholds=None):
    """Full backtest evaluation: model metrics (daily + hourly), baseline
    metrics, gate verdict vs seasonal-naive daily. All reported, non-blocking."""
    gate_thresholds = {int(k): float(v) for k, v in (gate_thresholds or DEFAULT_GATE).items()}

    # align: model daily joined with baselines on (origin, date, horizon)
    md = daily_preds.merge(
        base_df.drop(columns=["y"]), on=["origin", "date", "horizon"], how="inner")

    model_daily = metrics_by_horizon(md, "p50")
    model_hourly = metrics_by_horizon(hourly_preds, "p50")
    base_metrics = {b: metrics_by_horizon(md, b)
                    for b in ("persistence", "seasonal_naive_7d", "rolling_mean_7d")}

    gate = {"per_horizon": {}, "pass": True}
    for h in sorted(model_daily):
        m = model_daily[h]["mae"]
        nv = base_metrics["seasonal_naive_7d"].get(h, {}).get("mae")
        thr = gate_thresholds.get(h, 0.05)
        if m is None or nv is None or nv == 0:
            improvement, ok = None, False
        else:
            improvement = 1.0 - m / nv
            ok = improvement >= thr
        gate["per_horizon"][h] = {"mae_model": m, "mae_seasonal_naive": nv,
                                  "improvement": improvement, "threshold": thr, "pass": ok}
        gate["pass"] = gate["pass"] and ok

    # hourly day-ahead = engine diagnostic, separated from the gate
    diagnostics = {"hourly_day_ahead": model_hourly.get(1)}
    return {"model_daily": model_daily, "model_hourly": model_hourly,
            "baselines_daily": base_metrics, "gate": gate, "diagnostics": diagnostics}
