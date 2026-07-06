import pandas as pd


def _forecast_prophet(daily, horizon):
    from prophet import Prophet  # heavy optional dep
    df = daily.rename(columns={"date": "ds", "pun": "y"}).copy()
    df["ds"] = pd.to_datetime(df["ds"])
    m = Prophet(weekly_seasonality=True, yearly_seasonality=True, daily_seasonality=False)
    m.fit(df)
    future = m.make_future_dataframe(periods=horizon, freq="D")
    fc = m.predict(future).tail(horizon)
    return pd.DataFrame({
        "date": fc["ds"].dt.strftime("%Y-%m-%d").values,
        "pred": fc["yhat"].values,
        "lo": fc["yhat_lower"].values,
        "hi": fc["yhat_upper"].values,
    }).reset_index(drop=True)


def _forecast_sarimax(daily, horizon):
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    s = daily.copy()
    s["date"] = pd.to_datetime(s["date"])
    y = s.set_index("date")["pun"].asfreq("D").interpolate()
    # weekly seasonality; orders kept light for robustness/speed
    model = SARIMAX(y, order=(2, 1, 1), seasonal_order=(1, 0, 1, 7),
                    enforce_stationarity=False, enforce_invertibility=False)
    res = model.fit(disp=False)
    pred = res.get_forecast(steps=horizon)
    mean = pred.predicted_mean
    ci = pred.conf_int(alpha=0.20)  # 80% band
    return pd.DataFrame({
        "date": mean.index.strftime("%Y-%m-%d"),
        "pred": mean.values,
        "lo": ci.iloc[:, 0].values,
        "hi": ci.iloc[:, 1].values,
    }).reset_index(drop=True)


def forecast_model_a(daily, horizon=30):
    """Primary forecaster with uncertainty band.

    Tries Prophet; falls back to SARIMAX if Prophet is not installed.
    Returns DataFrame[date(str), pred, lo, hi].
    """
    try:
        return _forecast_prophet(daily, horizon)
    except ImportError:
        return _forecast_sarimax(daily, horizon)
