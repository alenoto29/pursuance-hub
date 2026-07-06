"""Comparison run (add-pun-holiday-features task 4.1): walk-forward with vs
without HOLIDAY_EXT_COLS on the SAME rebuilt matrix, identical origins/config.
Baseline = adopted feature set (30 cols) + adopted recency setting from config.
NO archive write.

Output: .tmp/backtest_holiday_comparison.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import yaml

from lib.matrix import (FEATURE_COLS, ENTSOE_COLS, ENTSOE_RES_COLS,
                        HOLIDAY_EXT_COLS)
from lib.backtest_v2 import (run_walk_forward, weekly_origins, baselines_daily,
                             evaluate)
from lib.model_q import crossfit_calibrated_coverage

HERE = Path(__file__).parent.parent

cfg = yaml.safe_load((HERE / "config.yaml").read_text())
v2 = cfg["v2"]
half_life = v2.get("recency_half_life_days")
matrix = pd.read_csv(HERE / ".tmp/matrix.csv", parse_dates=["ts_utc", "origin_date"])
pun_daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"], dtype={"date": str})

origins = weekly_origins(matrix, n_origins=int(v2["backtest_origins"]))
print(f"{len(origins)} origins, window={v2['train_window']}, half_life={half_life}")

BASE = FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS
out = {}
for label, cols in (("without_holiday_ext", BASE),
                    ("with_holiday_ext", BASE + HOLIDAY_EXT_COLS)):
    print(f"--- {label} ({len(cols)} features) ---", flush=True)
    hourly, daily = run_walk_forward(matrix, origins=origins,
                                     train_window=v2["train_window"],
                                     params=v2.get("lightgbm"), feature_cols=cols,
                                     recency_half_life_days=half_life)
    base = baselines_daily(pun_daily, sorted(daily["origin"].unique()))
    res = evaluate(daily, hourly, base, gate_thresholds=v2.get("gate_thresholds"))
    cov_df, _ = crossfit_calibrated_coverage(daily, float(v2["target_coverage"]))
    res["coverage_calibrated"] = cov_df.to_dict(orient="records")
    out[label] = res
    g = res["gate"]
    print(f"{label}: gate {'PASS' if g['pass'] else 'FAIL'}")
    for h, d in sorted(g["per_horizon"].items()):
        print(f"  D+{h}: MAE {d['mae_model']:.3f} (impr {d['improvement']*100:.1f}%)")

verdict = {"per_horizon": {}}
for h in sorted(out["without_holiday_ext"]["gate"]["per_horizon"]):
    m0 = out["without_holiday_ext"]["gate"]["per_horizon"][h]["mae_model"]
    m1 = out["with_holiday_ext"]["gate"]["per_horizon"][h]["mae_model"]
    verdict["per_horizon"][h] = {"mae_without": m0, "mae_with": m1,
                                 "delta_pct": round((m1 - m0) / m0 * 100, 2)}
verdict["gate_with_pass"] = out["with_holiday_ext"]["gate"]["pass"]
mean_delta = sum(v["delta_pct"] for v in verdict["per_horizon"].values()) / 7
verdict["mean_delta_pct"] = round(mean_delta, 2)
verdict["adopt"] = bool(verdict["gate_with_pass"] and mean_delta < 0)
out["verdict"] = verdict

(HERE / ".tmp/backtest_holiday_comparison.json").write_text(
    json.dumps(out, indent=1, default=str))
print(f"\nVERDICT: mean MAE delta {mean_delta:+.2f}% | gate with: "
      f"{'PASS' if verdict['gate_with_pass'] else 'FAIL'} | adopt={verdict['adopt']}")
for h, v in verdict["per_horizon"].items():
    print(f"  D+{h}: {v['mae_without']:.3f} -> {v['mae_with']:.3f} ({v['delta_pct']:+.2f}%)")
