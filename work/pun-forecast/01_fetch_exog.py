"""Fetch tier-1 exogenous data: MGP-GAS price + Open-Meteo forecasts.

Per-source warn-skip: one source down means NaN features downstream and a
warning, never a pipeline abort. Holidays need no fetch (offline `holidays`
lib, computed at feature-build time). No ENTSO-E in v2 (tier 2, placeholder).

Outputs:
  data/raw/gas_daily.csv              (session, delivery, price)
  data/raw/meteo/prev_<city>_<year>.json   training meteo cache (per-lead)
  data/raw/meteo/forecast_latest.json      production 16d forecast + fetched_utc
"""
import yaml
from pathlib import Path

from lib.gme_fetch import fetch_history
from lib.fetch_gas import gas_daily_from_zips
from lib.fetch_meteo import CITIES, fetch_previous_runs_year, fetch_production_forecast

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    zips_dir = HERE / cfg["paths"]["raw_zips"]
    meteo_dir = HERE / cfg["paths"]["meteo_dir"]
    gas_out = HERE / cfg["paths"]["gas_daily"]
    start_year = cfg.get("fetch", {}).get("start_year", 2022)
    failures = []

    # --- gas ---
    try:
        fetch_history("MGPGAS", start_year, zips_dir)
    except Exception as e:
        failures.append(f"gas fetch: {e}")
        print(f"WARN: MGPGAS fetch failed ({e}); reusing cached zips")
    gas = gas_daily_from_zips(zips_dir)
    if gas.empty:
        failures.append("gas parse: no sessions")
        print("WARN: no gas sessions parsed — gas features will be NaN")
    else:
        gas_out.parent.mkdir(parents=True, exist_ok=True)
        gas.to_csv(gas_out, index=False)
        print(f"OK: {len(gas)} gas sessions {gas['session'].iloc[0]}..{gas['session'].iloc[-1]} -> {gas_out}")

    # --- meteo training history (per-lead previous runs) ---
    import datetime as dt
    for city in CITIES:
        for year in range(start_year, dt.date.today().year + 1):
            try:
                fetch_previous_runs_year(city, year, meteo_dir)
            except Exception as e:
                failures.append(f"meteo prev {city} {year}: {e}")
                print(f"WARN: previous-runs fetch failed for {city} {year} ({e}) — NaN downstream")
    print(f"OK: meteo training cache in {meteo_dir}")

    # --- meteo production forecast (16d) ---
    try:
        path = fetch_production_forecast(meteo_dir)
        print(f"OK: production forecast -> {path}")
    except Exception as e:
        failures.append(f"meteo forecast: {e}")
        print(f"WARN: production forecast fetch failed ({e}) — live origin will lack meteo")

    if failures:
        print(f"DONE with {len(failures)} warnings (degraded sources, run continues).")
    else:
        print("DONE: all exogenous sources fetched.")


if __name__ == "__main__":
    main()
