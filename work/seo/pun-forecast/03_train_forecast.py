"""Train quantile model, walk-forward backtest, emit the weekly forecast.

Flow (design D1-D3, D8):
  1. walk-forward (weekly origins, retrain per origin) -> out-of-sample preds
  2. baselines + DRIFT evaluation vs seasonal-naive (monitoring, never blocks)
  3. conformal calibration (crossfit coverage + production offsets)
  4. final fit on all data -> live origin forecast D+1..D+7 (daily triplets)
  5. archive write data/forecasts/<origin>.json (lib/archive) — ALWAYS, with a
     data-quality `status` measured on the live D+1 information set
  6. Prophet 30d trend (model_a) — separate output, no drift/archive role

Three distinct verdicts, deliberately not one (fix-pun-scheduler-recovery):
  drift        historical backtest vs seasonal-naive. Describes the model over a
               52-origin window, says nothing about today's forecast. Reported.
  data quality completeness of THIS origin's D+1 features. Sets `status`.
  release      whether new code/config replaces the champion. A human decision,
               taken against the backtest — it does not live in the daily run.

Outputs to .tmp/: wf_daily.csv, wf_hourly.csv, backtest_v2.json, forecast_v2.json
"""
import datetime as dt
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from lib.matrix import (FEATURE_COLS, ENTSOE_COLS, ENTSOE_RES_COLS,
                        HOLIDAY_EXT_COLS, build_training_matrix,
                        build_origin_matrix, d1_feature_completeness)
import numpy as np

from lib.model_q import (QuantileModel, daily_triplets, apply_offsets,
                         crossfit_calibrated_coverage, anti_cross)
from lib.backtest_v2 import (run_walk_forward, weekly_origins, baselines_daily,
                             evaluate, train_slice, recency_weights,
                             _target_date_col, crossfit_blend)
from lib.fetch_gas import gas_value_for_origin
from lib.fetch_meteo import load_production_forecast
from lib.archive import write_forecast, code_version, config_hash, live_status
from lib.model_a import forecast_model_a

HERE = Path(__file__).parent


def load_inputs(cfg):
    canon = pd.read_csv(HERE / cfg["paths"]["pun_hourly"], parse_dates=["ts_utc"])
    daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"], dtype={"date": str})
    gas_path = HERE / cfg["paths"]["gas_daily"]
    gas = pd.read_csv(gas_path, dtype={"session": str, "delivery": str}) \
        if gas_path.exists() else None
    meteo_dir = HERE / cfg["paths"]["meteo_dir"]
    return canon, daily, gas, meteo_dir


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    v2 = cfg.get("v2", {})
    train_window = v2.get("train_window", "expanding")
    n_origins = int(v2.get("backtest_origins", 52))
    target_cov = float(v2.get("target_coverage", 0.8))
    gate_thr = v2.get("gate_thresholds")
    params = v2.get("lightgbm")
    use_entsoe = bool(v2.get("entsoe_features", False))
    use_entsoe_res = bool(v2.get("entsoe_res_features", False))
    half_life = v2.get("recency_half_life_days")  # null = uniform weights
    use_holiday_ext = bool(v2.get("holiday_ext_features", False))
    use_blend = bool(v2.get("blend_with_naive", False))
    feature_cols = FEATURE_COLS + ENTSOE_COLS if use_entsoe else FEATURE_COLS
    if use_entsoe_res:
        feature_cols = feature_cols + ENTSOE_RES_COLS
    if use_holiday_ext:
        feature_cols = feature_cols + HOLIDAY_EXT_COLS

    canon, pun_daily, gas, meteo_dir = load_inputs(cfg)
    matrix_path = HERE / cfg["paths"]["matrix"]
    if not matrix_path.exists():
        print("ERROR: matrix missing — run 02_build_features.py first")
        sys.exit(1)
    matrix = pd.read_csv(matrix_path, parse_dates=["ts_utc", "origin_date"])
    enabled_extra = (ENTSOE_COLS if use_entsoe else []) \
        + (ENTSOE_RES_COLS if use_entsoe_res else []) \
        + (HOLIDAY_EXT_COLS if use_holiday_ext else [])
    missing = [c for c in enabled_extra if c not in matrix.columns]
    for c in missing:
        matrix[c] = float("nan")
    if missing:
        print(f"WARN: matrix lacks {missing} — rebuilt features needed; NaN for now")

    tmp = HERE / ".tmp"
    tmp.mkdir(exist_ok=True)

    # 1-2. walk-forward + baselines + gate
    origins = weekly_origins(matrix, n_origins=n_origins)
    print(f"walk-forward: {len(origins)} origins, window={train_window} ...")
    hourly, daily_preds = run_walk_forward(matrix, origins=origins,
                                           train_window=train_window, params=params,
                                           feature_cols=feature_cols,
                                           recency_half_life_days=half_life)
    if daily_preds.empty:
        print("ERROR: walk-forward produced no predictions (not enough history?)")
        sys.exit(1)
    hourly.to_csv(tmp / "wf_hourly.csv", index=False)
    daily_preds.to_csv(tmp / "wf_daily.csv", index=False)

    base = baselines_daily(pun_daily, sorted(daily_preds["origin"].unique()))
    blend_a = None
    daily_eval = daily_preds
    if use_blend:
        # honest crossfit blend for gate/coverage; alphas on all origins for live
        daily_eval, blend_a = crossfit_blend(daily_preds, base)
    results = evaluate(daily_eval, hourly, base, gate_thresholds=gate_thr)

    # 3. conformal calibration: honest crossfit coverage + production offsets
    cov_df, offsets = crossfit_calibrated_coverage(daily_eval, target_cov)
    results["coverage_calibrated"] = cov_df.to_dict(orient="records")
    results["conformal_offsets"] = {str(k): v for k, v in offsets.items()}
    results["train_window"] = train_window
    (tmp / "backtest_v2.json").write_text(json.dumps(results, indent=1, default=str))
    print(f"drift: {'PASS' if results['gate']['pass'] else 'FAIL'} | "
          f"coverage: {[round(r['coverage'], 2) for r in results['coverage_calibrated']]}")

    # 4. final fit (same train window as the walk-forward) + live origin forecast
    origin = dt.date.fromisoformat(str(pun_daily["date"].iloc[-1]))
    train = train_slice(matrix, pd.Timestamp(origin), train_window)
    model = QuantileModel(params=params)
    weights = recency_weights(_target_date_col(train), pd.Timestamp(origin), half_life)
    model.fit(train[feature_cols], train["y"], sample_weight=weights)

    meteo_fc, meteo_fetched = None, None
    try:
        meteo_fc, meteo_fetched = load_production_forecast(meteo_dir)
    except FileNotFoundError:
        print("WARN: no production meteo forecast — live forecast degrades to NaN meteo")
    entsoe_da = entsoe_wa = entsoe_res = None
    if use_entsoe or use_entsoe_res:
        from lib.fetch_entsoe import load_da_hourly, load_wa_daily, load_res_hourly
        entsoe_dir = HERE / cfg["paths"].get("entsoe_dir", "data/raw/entsoe")
        if entsoe_dir.exists():
            if use_entsoe:
                entsoe_da, entsoe_wa = load_da_hourly(entsoe_dir), load_wa_daily(entsoe_dir)
                entsoe_da = entsoe_da if not entsoe_da.empty else None
                entsoe_wa = entsoe_wa if not entsoe_wa.empty else None
            if use_entsoe_res:
                entsoe_res = load_res_hourly(entsoe_dir)
                entsoe_res = entsoe_res if not entsoe_res.empty else None
        if use_entsoe and entsoe_da is None and entsoe_wa is None:
            print("WARN: entsoe_features on but no ENTSO-E cache — live entsoe NaN")
        if use_entsoe_res and entsoe_res is None:
            print("WARN: entsoe_res_features on but no A69 cache — live res NaN")
    om = build_origin_matrix(canon, gas, meteo_fc, origin,
                             entsoe_da=entsoe_da, entsoe_wa=entsoe_wa,
                             entsoe_res=entsoe_res)
    preds = model.predict(om[feature_cols])
    live = om[["ts_utc", "horizon"]].copy()
    live[["p10", "p50", "p90"]] = preds
    live_daily = daily_triplets(live)
    if use_blend:
        s = pd.Series(pun_daily["pun"].to_numpy(),
                      index=pd.to_datetime(pun_daily["date"]))
        nv = s.reindex(pd.to_datetime(live_daily["date"]) - pd.Timedelta(days=7)).to_numpy()
        a = live_daily["horizon"].map(lambda h: blend_a.get(int(h), 1.0)).to_numpy()
        if np.isnan(nv).any():
            print("WARN: seasonal-naive missing for some target days — pure-model fallback")
        live_daily["p50"] = np.where(np.isnan(nv), live_daily["p50"],
                                     a * live_daily["p50"] + (1 - a) * nv)
        live_daily[["p10", "p50", "p90"]] = anti_cross(
            live_daily[["p10", "p50", "p90"]].to_numpy())
    live_daily = apply_offsets(live_daily, offsets)
    live_daily = live_daily.sort_values("horizon").drop_duplicates("horizon")

    # anchor: last fully known week
    last7 = pun_daily.tail(7)
    anchor = {"last_known_week_mean": round(float(last7["pun"].mean()), 3),
              "last_known_week": f"{last7['date'].iloc[0]}/{last7['date'].iloc[-1]}"}

    # data quality: what the model actually received for D+1 at this cutoff.
    # Measured on the origin matrix, not on cache filenames — a cache file can
    # exist and still hold no D+1 rows (that gap is exactly what the 13:30
    # schedule produced for A71/A69, silently, for every run since June).
    data_quality = d1_feature_completeness(om, feature_cols)
    status = live_status(data_quality)
    entsoe_sources = {}
    if use_entsoe or use_entsoe_res:
        from lib.fetch_entsoe import d1_completeness
        entsoe_sources = d1_completeness(HERE / cfg["paths"].get("entsoe_dir",
                                                                 "data/raw/entsoe"),
                                         origin + dt.timedelta(days=1))

    # drift: a property of the 52-origin backtest window, recorded next to the
    # forecast for monitoring. It never decides whether this forecast is
    # published — a model that only publishes the weeks it wins has no track
    # record, and the window moves under a frozen model anyway.
    drift = {"gate_pass": bool(results["gate"]["pass"]),
             "improvement_by_horizon": {
                 str(h): (round(v["improvement"], 4)
                          if v["improvement"] is not None else None)
                 for h, v in results["gate"]["per_horizon"].items()},
             "backtest_origins": int(len(origins)),
             "blocking": False}

    gas_price, gas_session, _ = gas_value_for_origin(
        gas if gas is not None else pd.DataFrame(), origin)
    info_set = {"pun_max_date": str(origin),
                "gas_last_session": gas_session,
                "meteo_forecast_fetched_utc": meteo_fetched,
                "entsoe_d1_sources": entsoe_sources}
    model_info = {"name": model.name,
                  "lightgbm_version": getattr(__import__("lightgbm"), "__version__", None)
                  if model.use_lgbm else None,
                  "code_version": code_version(HERE),
                  "config_hash": config_hash(HERE / "config.yaml"),
                  "train_window": train_window, "train_rows": int(len(train)),
                  "entsoe_features": use_entsoe,
                  "entsoe_res_features": use_entsoe_res,
                  "recency_half_life_days": half_life,
                  "holiday_ext_features": use_holiday_ext,
                  "blend_with_naive": use_blend,
                  "blend_alphas": blend_a}
    calibration = {"method": "conformal-per-horizon",
                   "origins_used": int(daily_preds["origin"].nunique()),
                   "target_coverage": target_cov}

    archive_dir = HERE / cfg["paths"].get("forecasts_dir", "data/forecasts")
    path = write_forecast(archive_dir, origin, live_daily, model_info,
                          info_set, calibration, anchor,
                          status=status, data_quality=data_quality, drift=drift)
    missing = [g for g, v in data_quality.items() if v < 1.0]
    if missing:
        print(f"WARN: D+1 information set incomplete for {missing} — status degraded")
    print(f"OK: forecast origin={origin} status={status} "
          f"drift={'PASS' if drift['gate_pass'] else 'FAIL'} -> {path}")

    # 6. Prophet 30d trend — secondary output only (no gate, no archive)
    try:
        trend = forecast_model_a(pun_daily, horizon=int(cfg.get("horizon_days", 30)))
        trend_payload = trend.to_dict(orient="records")
    except Exception as e:
        print(f"WARN: trend model failed ({e}) — trend section empty")
        trend_payload = []

    (tmp / "forecast_v2.json").write_text(json.dumps({
        "origin": str(origin), "weekly": json.loads(path.read_text()),
        "trend_30d": trend_payload}, indent=1, default=str))
    print("OK: .tmp/forecast_v2.json written")


if __name__ == "__main__":
    main()
