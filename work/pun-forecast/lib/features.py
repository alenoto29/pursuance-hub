import pandas as pd


def build_features(daily, horizon=30):
    """Add calendar + lag(>=horizon) + rolling features to daily PUN.

    daily: DataFrame[date(str), pun(float)] sorted ascending.
    Returns feature frame with NaN rows (warm-up) dropped.
    """
    df = daily.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    dt = df["date"].dt
    df["dow"] = dt.dayofweek
    df["month"] = dt.month
    df["doy"] = dt.dayofyear
    df["year"] = dt.year
    df["is_weekend"] = (df["dow"] >= 5).astype(int)

    df["lag_30"] = df["pun"].shift(30)
    df["lag_365"] = df["pun"].shift(365)
    # rolling mean of the 30 days ending one horizon ago (known at forecast time)
    df["roll_30"] = df["pun"].shift(horizon).rolling(30).mean()

    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return df.dropna().reset_index(drop=True)
