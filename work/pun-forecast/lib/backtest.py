import numpy as np


def metrics(y_true, y_pred):
    """RMSE, MAE, MAPE (%) for two equal-length arrays."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    err = y_pred - y_true
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mae = float(np.mean(np.abs(err)))
    mape = float(np.mean(np.abs(err / y_true)) * 100.0)
    return {"rmse": rmse, "mae": mae, "mape": mape}
