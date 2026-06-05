import numpy as np
from lib.backtest import metrics


def test_metrics_perfect_prediction_zero_error():
    y = np.array([10.0, 20.0, 30.0])
    m = metrics(y, y)
    assert m["rmse"] == 0.0
    assert m["mae"] == 0.0
    assert m["mape"] == 0.0


def test_metrics_known_values():
    y_true = np.array([100.0, 200.0])
    y_pred = np.array([110.0, 180.0])
    m = metrics(y_true, y_pred)
    assert round(m["mae"], 4) == 15.0          # mean(|10|,|20|)
    assert round(m["rmse"], 4) == round((250.0) ** 0.5, 4)  # sqrt(mean(100,400))
    assert round(m["mape"], 4) == 10.0         # mean(10%,10%)
