"""Export dashboard.json for the weekly product dashboard.

Sections (spec forecast-export):
  weekly      — current D+1..D+7 daily triplets + relative % vs week mean +
                anchor + this origin's `status` and live D+1 `data_quality`
  track_record— all archived forecasts joined with realized PUN (rebuilt every
                run), each row tagged with the status it was produced under
  backtest    — metric tables + drift verdict + calibrated coverage. The drift
                verdict grades the model over the backtest window; it is not a
                publication gate and no forecast is withheld on it.
  trend_30d   — Prophet directional trend (separate, no drift role)
  history     — recent daily PUN for context plotting
"""
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from lib.archive import read_archive, build_track_record

HERE = Path(__file__).parent


def no_nan(obj):
    """NaN/Inf -> None recursively: browsers reject NaN literals in JSON
    (older .tmp metric files may still carry them)."""
    if isinstance(obj, dict):
        return {k: no_nan(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [no_nan(v) for v in obj]
    if isinstance(obj, float) and (obj != obj or obj in (float("inf"), float("-inf"))):
        return None
    return obj


def weekly_view(forecast_payload):
    weekly = forecast_payload["weekly"]
    days = weekly["daily"]
    week_mean = sum(d["p50"] for d in days) / len(days)
    for d in days:
        d["rel_vs_week_pct"] = round((d["p50"] / week_mean - 1) * 100, 1)
    return {"origin": weekly["origin"], "anchor": weekly["anchor"],
            "model": weekly["model"], "calibration": weekly["calibration"],
            "information_set": weekly["information_set"],
            "status": weekly.get("status", "unknown"),
            "data_quality": weekly.get("data_quality", {}),
            "drift": weekly.get("drift", {}),
            "week_mean_p50": round(week_mean, 3), "days": days}


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    tmp = HERE / ".tmp"
    fc_path = tmp / "forecast_v2.json"
    bt_path = tmp / "backtest_v2.json"
    if not fc_path.exists() or not bt_path.exists():
        print("ERROR: run 03_train_forecast.py first (missing .tmp/forecast_v2.json / backtest_v2.json)")
        sys.exit(1)
    forecast = json.loads(fc_path.read_text())
    backtest = json.loads(bt_path.read_text())

    pun_daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"], dtype={"date": str})
    records = read_archive(HERE / cfg["paths"].get("forecasts_dir", "data/forecasts"))
    track = build_track_record(records, pun_daily)

    dashboard = {
        "generated_from_origin": forecast["origin"],
        "weekly": weekly_view(forecast),
        "track_record": track,
        "backtest": backtest,
        "trend_30d": forecast.get("trend_30d", []),
        "history": pun_daily.tail(120).to_dict(orient="records"),
    }

    # optional: ENTSO-E with/without comparison (add-pun-entsoe-exog task 4.3)
    cmp_path = tmp / "backtest_entsoe_comparison.json"
    if cmp_path.exists():
        dashboard["entsoe_comparison"] = json.loads(cmp_path.read_text()).get("verdict")
    # optional: A69 wind/solar comparison (add-pun-entsoe-renewables task 5.1)
    a69_path = tmp / "backtest_a69_comparison.json"
    if a69_path.exists():
        dashboard["entsoe_a69_comparison"] = json.loads(a69_path.read_text()).get("verdict")
    out = HERE / cfg["paths"]["dashboard_json"]
    out.write_text(json.dumps(no_nan(dashboard), indent=1, default=str, allow_nan=False))
    print(f"OK: dashboard.json — weekly origin {forecast['origin']}, "
          f"{track['n_forecasts']} archived forecasts, "
          f"status {dashboard['weekly']['status']}, drift "
          f"{'PASS' if backtest['gate']['pass'] else 'FAIL'} -> {out}")


if __name__ == "__main__":
    main()
