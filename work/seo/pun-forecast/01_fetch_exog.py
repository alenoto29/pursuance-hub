"""Fetch exogenous data: MGP-GAS price + Open-Meteo forecasts + ENTSO-E (tier 2).

Per-source warn-skip: one source down means NaN features downstream and a
warning, never a pipeline abort. Holidays need no fetch (offline `holidays`
lib, computed at feature-build time). ENTSO-E (add-pun-entsoe-exog) is fetched
when its token exists; missing token = warn-skip.

Outputs:
  data/raw/gas_daily.csv              (session, delivery, price)
  data/raw/meteo/prev_<city>_<year>.json   training meteo cache (per-lead)
  data/raw/meteo/forecast_latest.json      production 16d forecast + fetched_utc
  data/raw/entsoe/<kind>_<year>.json       IT load/generation forecast cache
"""
import yaml
from pathlib import Path

from lib.gme_fetch import fetch_history
from lib.fetch_gas import gas_daily_from_zips
from lib.fetch_meteo import CITIES, fetch_previous_runs_year, fetch_production_forecast
from lib.fetch_entsoe import KINDS as ENTSOE_KINDS, fetch_year_cached, load_token, scrub_token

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

    # --- ENTSO-E (tier 2: load/generation forecasts IT) ---
    entsoe_dir = HERE / cfg["paths"].get("entsoe_dir", "data/raw/entsoe")
    token = load_token(HERE / "docs/superpowers/entsoe.env")
    if token is None:
        failures.append("entsoe: token missing")
        print("WARN: ENTSO-E token missing — entsoe features will be NaN")
    else:
        for kind in ENTSOE_KINDS:
            for year in range(start_year, dt.date.today().year + 1):
                try:
                    fetch_year_cached(kind, year, entsoe_dir, token)
                except Exception as e:
                    failures.append(f"entsoe {kind} {year}: {scrub_token(e)}")
                    print(f"WARN: ENTSO-E fetch failed for {kind} {year} ({scrub_token(e)}) — NaN downstream")
        print(f"OK: ENTSO-E cache in {entsoe_dir}")
        from lib.fetch_entsoe import PRICE_ZONES, fetch_price_year_cached
        for zone in PRICE_ZONES:
            for year in range(start_year, dt.date.today().year + 1):
                try:
                    fetch_price_year_cached(zone, year, entsoe_dir, token)
                except Exception as e:
                    failures.append(f"entsoe price_{zone} {year}: {scrub_token(e)}")
                    print(f"WARN: ENTSO-E price fetch failed for {zone} {year} ({scrub_token(e)}) — NaN downstream")
        print(f"OK: neighbor price cache in {entsoe_dir}")

    if failures:
        print(f"DONE with {len(failures)} warnings (degraded sources, run continues).")
    else:
        print("DONE: all exogenous sources fetched.")


if __name__ == "__main__":
    main()
