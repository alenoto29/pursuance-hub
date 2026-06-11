"""Comparison run (add-pun-naive-blend task 4.1): ONE walk-forward with the
adopted config (feature flags + recency from config.yaml), then pure model vs
crossfit-blended p50 on identical origins. Gate scored on each arm's p50.
NO archive write.

Output: .tmp/backtest_blend_comparison.json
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

cols = list(FEATURE_COLS)
if v2.get("entsoe_features"):
    cols += ENTSOE_COLS
if v2.get("entsoe_res_features"):
    cols += ENTSOE_RES_COLS
if v2.get("holiday_ext_features"):
    cols += HOLIDAY_EXT_COLS
half_life = v2.get("recency_half_life_days")

origins = weekly_origins(matrix, n_origins=int(v2["backtest_origins"]))
print(f"{len(origins)} origins, {len(cols)} features, half_life={half_life}")

hourly, daily = run_walk_forward(matrix, origins=origins,
                                 train_window=v2["train_window"],
                                 params=v2.get("lightgbm"), feature_cols=cols,
                                 recency_half_life_days=half_life)
base = baselines_daily(pun_daily, sorted(daily["origin"].unique()))

blended, alphas_all = crossfit_blend(daily, base)
out = {}
for label, d in (("pure_model", daily), ("crossfit_blend", blended)):
    res = evaluate(d, hourly, base, gate_thresholds=v2.get("gate_thresholds"))
    cov_df, _ = crossfit_calibrated_coverage(d, float(v2["target_coverage"]))
    res["coverage_calibrated"] = cov_df.to_dict(orient="records")
    out[label] = res
    g = res["gate"]
    print(f"{label}: gate {'PASS' if g['pass'] else 'FAIL'}")
    for h, dd in sorted(g["per_horizon"].items()):
        print(f"  D+{h}: MAE {dd['mae_model']:.3f} (impr {dd['improvement']*100:.1f}%)")

verdict = {"per_horizon": {}, "alphas_production": alphas_all}
for h in sorted(out["pure_model"]["gate"]["per_horizon"]):
    m0 = out["pure_model"]["gate"]["per_horizon"][h]["mae_model"]
    m1 = out["crossfit_blend"]["gate"]["per_horizon"][h]["mae_model"]
    verdict["per_horizon"][h] = {"mae_pure": m0, "mae_blend": m1,
                                 "delta_pct": round((m1 - m0) / m0 * 100, 2)}
verdict["gate_blend_pass"] = out["crossfit_blend"]["gate"]["pass"]
mean_delta = sum(v["delta_pct"] for v in verdict["per_horizon"].values()) / 7
verdict["mean_delta_pct"] = round(mean_delta, 2)
verdict["adopt"] = bool(verdict["gate_blend_pass"] and mean_delta < 0)
out["verdict"] = verdict

(HERE / ".tmp/backtest_blend_comparison.json").write_text(
    json.dumps(out, indent=1, default=str))
print(f"\nVERDICT: mean MAE delta {mean_delta:+.2f}% | gate blend: "
      f"{'PASS' if verdict['gate_blend_pass'] else 'FAIL'} | adopt={verdict['adopt']}")
print(f"alphas (production): {alphas_all}")
for h, v in verdict["per_horizon"].items():
    print(f"  D+{h}: {v['mae_pure']:.3f} -> {v['mae_blend']:.3f} ({v['delta_pct']:+.2f}%)")
