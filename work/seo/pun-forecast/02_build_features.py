"""Build the v2 training matrix (direct horizon strategy, lib/matrix.py).

Inputs (from 00_fetch_pun + 01_fetch_exog):
  data/raw/pun_hourly.csv   canonical hourly UTC series
  data/raw/gas_daily.csv    MGP-GAS day-ahead price per session (optional)
  data/raw/meteo/prev_*.json  per-lead training meteo cache (optional)

Output: .tmp/matrix.csv — one row per (origin, target hour, horizon 1-7).
Missing exog sources degrade to NaN features (warn), never abort.
"""
import sys
import yaml
from pathlib import Path

import pandas as pd

from lib.matrix import build_training_matrix
from lib.fetch_meteo import load_training_meteo
from lib.fetch_entsoe import (load_da_hourly, load_wa_daily, load_res_hourly,
                              load_price_hourly)

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    hourly_path = HERE / cfg["paths"]["pun_hourly"]
    if not hourly_path.exists():
        print(f"ERROR: {hourly_path} missing — run 00_fetch_pun.py first")
        sys.exit(1)
    canon = pd.read_csv(hourly_path, parse_dates=["ts_utc"])

    gas_path = HERE / cfg["paths"]["gas_daily"]
    gas = pd.read_csv(gas_path) if gas_path.exists() else None
    if gas is None:
        print("WARN: gas_daily.csv missing — gas_da will be NaN")

    meteo_dir = HERE / cfg["paths"]["meteo_dir"]
    meteo = load_training_meteo(meteo_dir) if meteo_dir.exists() else None
    if meteo is None or meteo.empty:
        meteo = None
        print("WARN: no meteo cache — meteo features will be NaN")

    entsoe_dir = HERE / cfg["paths"].get("entsoe_dir", "data/raw/entsoe")
    entsoe_da = entsoe_wa = entsoe_res = None
    if entsoe_dir.exists():
        entsoe_da, entsoe_wa = load_da_hourly(entsoe_dir), load_wa_daily(entsoe_dir)
        entsoe_res = load_res_hourly(entsoe_dir)
        entsoe_da = entsoe_da if not entsoe_da.empty else None
        entsoe_wa = entsoe_wa if not entsoe_wa.empty else None
        entsoe_res = entsoe_res if not entsoe_res.empty else None
    if entsoe_da is None and entsoe_wa is None:
        print("WARN: no ENTSO-E cache — entsoe_* columns will be NaN")
    if entsoe_res is None:
        print("WARN: no A69 cache — entsoe_solar_da/entsoe_wind_da will be NaN")

    neighbor_prices = load_price_hourly(entsoe_dir) if entsoe_dir.exists() else None
    if neighbor_prices is not None and neighbor_prices.empty:
        neighbor_prices = None
    if neighbor_prices is None:
        print("WARN: no A44 price cache — price_* columns will be NaN")

    matrix = build_training_matrix(canon, gas_df=gas, meteo_train=meteo,
                                   entsoe_da=entsoe_da, entsoe_wa=entsoe_wa,
                                   entsoe_res=entsoe_res,
                                   neighbor_prices=neighbor_prices)
    out = HERE / cfg["paths"]["matrix"]
    out.parent.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(out, index=False)
    n_nan = int(matrix.isna().any(axis=1).sum())
    print(f"OK: {len(matrix)} rows ({n_nan} with NaN features) -> {out}")


if __name__ == "__main__":
    main()
