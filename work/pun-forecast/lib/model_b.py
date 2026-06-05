import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor


def _future_feature_rows(daily, horizon, features):
    """Build feature rows for the next `horizon` days.

    lag_30/lag_365/roll_30 for a future day d are values that already exist in
    history because they look back >= horizon days, so no recursion is needed.
    """
    df = daily.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").set_index("date")
    pun = df["pun"]
    last = pun.index[-1]
    future = pd.date_range(last + pd.Timedelta(days=1), periods=horizon, freq="D")
    out = []
    for d in future:
        row = {
            "dow": d.dayofweek, "month": d.month, "doy": d.dayofyear,
            "year": d.year, "is_weekend": int(d.dayofweek >= 5),
            "lag_30": pun.get(d - pd.Timedelta(days=30)),
            "lag_365": pun.get(d - pd.Timedelta(days=365)),
            "roll_30": pun.loc[: d - pd.Timedelta(days=horizon)].tail(30).mean(),
        }
        out.append(row)
    fut = pd.DataFrame(out, index=future)[features].dropna()
    return fut


def forecast_model_b(features_df, horizon, features, params):
    """Train GradientBoosting on feature rows, predict next `horizon` days.

    features_df: output of build_features (has 'pun' target + feature cols).
    Returns DataFrame[date(str), pred(float)].
    """
    X = features_df[features]
    y = features_df["pun"]
    model = GradientBoostingRegressor(**params)
    model.fit(X, y)

    daily = features_df[["date", "pun"]]
    fut = _future_feature_rows(daily, horizon, features)
    preds = model.predict(fut)
    return pd.DataFrame({
        "date": fut.index.strftime("%Y-%m-%d"),
        "pred": preds,
    }).reset_index(drop=True)
