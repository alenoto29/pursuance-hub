"""Comparison run (add-pun-lgbm-tuning): walk-forward on the SAME matrix and
origins, production feature set (entsoe + res + holiday ext) + hl365 recency
+ crossfit naive blend, arms = LightGBM hyperparameter candidates around the
adopted defaults. NO archive write.

Output: .tmp/backtest_tuning_comparison.json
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
                             evaluate, crossfit_blend)
from lib.model_q import crossfit_calibrated_coverage

HERE = Path(__file__).parent.parent

cfg = yaml.safe_load((HERE / "config.yaml").read_text())
v2 = cfg["v2"]
matrix = pd.read_csv(HERE / ".tmp/matrix.csv", parse_dates=["ts_utc", "origin_date"])
pun_daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"], dtype={"date": str})

origins = weekly_origins(matrix, n_origins=int(v2["backtest_origins"]))
print(f"{len(origins)} origins, window={v2['train_window']}")

COLS = FEATURE_COLS + ENTSOE_COLS + ENTSOE_RES_COLS + HOLIDAY_EXT_COLS
HL = v2["recency_half_life_days"]

BASE = dict(v2["lightgbm"])
ARMS = [
    ("baseline",   BASE),
    ("deep_slow",  {**BASE, "n_estimators": 600, "learning_rate": 0.025}),
    ("leaves_127", {**BASE, "num_leaves": 127, "min_child_samples": 80}),
    ("leaves_31",  {**BASE, "num_leaves": 31, "min_child_samples": 20}),
    ("feat_frac",  {**BASE, "colsample_bytree": 0.8, "subsample": 0.8,
                    "subsample_freq": 1}),
    ("deep_ff",    {**BASE, "n_estimators": 600, "learning_rate": 0.025,
                    "colsample_bytree": 0.8}),
    ("reg_l2",     {**BASE, "reg_lambda": 1.0, "min_child_samples": 60}),
]

out = {}
for label, params in ARMS:
    print(f"--- {label}: {params} ---", flush=True)
    hourly, daily = run_walk_forward(matrix, origins=origins,
                                     train_window=v2["train_window"],
                                     params=params, feature_cols=COLS,
                                     recency_half_life_days=HL)
    base = baselines_daily(pun_daily, sorted(daily["origin"].unique()))
    daily_eval, _ = crossfit_blend(daily, base)   # production eval path
    res = evaluate(daily_eval, hourly, base, gate_thresholds=v2.get("gate_thresholds"))
    cov_df, _ = crossfit_calibrated_coverage(daily_eval, float(v2["target_coverage"]))
    res["coverage_calibrated"] = cov_df.to_dict(orient="records")
    res["params"] = params
    out[label] = res
    g = res["gate"]
    print(f"{label}: gate {'PASS' if g['pass'] else 'FAIL'}")
    for h, d in sorted(g["per_horizon"].items()):
        print(f"  D+{h}: MAE {d['mae_model']:.3f} (impr {d['improvement']*100:.1f}%)")

verdict = {"arms": {}}
for label, _ in ARMS[1:]:
    per_h = {}
    for h in sorted(out["baseline"]["gate"]["per_horizon"]):
        m0 = out["baseline"]["gate"]["per_horizon"][h]["mae_model"]
        m1 = out[label]["gate"]["per_horizon"][h]["mae_model"]
        per_h[h] = {"mae_baseline": m0, "mae_arm": m1,
                    "delta_pct": round((m1 - m0) / m0 * 100, 2)}
    mean_delta = round(sum(v["delta_pct"] for v in per_h.values()) / 7, 2)
    verdict["arms"][label] = {"per_horizon": per_h, "mean_delta_pct": mean_delta,
                              "gate_pass": out[label]["gate"]["pass"]}

adoptable = {k: v for k, v in verdict["arms"].items()
             if v["gate_pass"] and v["mean_delta_pct"] < 0}
best = min(adoptable, key=lambda k: adoptable[k]["mean_delta_pct"]) if adoptable else None
verdict["adopt"] = best is not None
verdict["best_arm"] = best
out["verdict"] = verdict

(HERE / ".tmp/backtest_tuning_comparison.json").write_text(
    json.dumps(out, indent=1, default=str))
print("\nVERDICT:")
for label, v in verdict["arms"].items():
    print(f"  {label}: mean MAE delta {v['mean_delta_pct']:+.2f}% | "
          f"gate {'PASS' if v['gate_pass'] else 'FAIL'}")
print(f"adopt={verdict['adopt']} best_arm={best}")
