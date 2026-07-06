"""Open-Meteo fetch: Previous Runs (training, honest lead time) + Forecast (production).

Verified in the 2026-06-10 data spike. Training features come ONLY from
previous-runs-api (`<var>_previous_dayN`, N=1..7 = forecast emitted N days
before); observations (Archive API) are never features. Known gaps land as
NaN: 2023-12-30 -> 2024-01-24 (all vars), wind/radiation before 2024-01-25.
"""
import datetime as dt
import json
import time
from pathlib import Path

import pandas as pd
import requests

THROTTLE_S = 3        # pause between heavy yearly calls (free-tier weighting)
RETRY_429_WAIT_S = 65  # one retry after the per-minute window resets

PREVIOUS_RUNS_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "milano": (45.4642, 9.19),
    "roma": (41.8919, 12.5113),
    "napoli": (40.8518, 14.2681),
}
VARIABLES = ["temperature_2m", "wind_speed_10m", "shortwave_radiation"]
MAX_LEAD = 7


def _prev_run_columns():
    return [f"{v}_previous_day{n}" for v in VARIABLES for n in range(1, MAX_LEAD + 1)]


def fetch_previous_runs_year(city, year, meteo_dir, today=None, fetch=requests.get):
    """Cache one JSON per (city, year) in meteo_dir, incremental like GME zips.

    Past years cached forever as prev_<city>_<year>.json; current year partial
    self-describing prev_<city>_<year>.upto-YYYYMMDD.json, stale ones replaced.
    Returns the cached Path.
    """
    meteo_dir = Path(meteo_dir)
    meteo_dir.mkdir(parents=True, exist_ok=True)
    today = today or dt.date.today()
    lat, lon = CITIES[city]
    if year < today.year:
        path = meteo_dir / f"prev_{city}_{year}.json"
        if path.exists():
            return path
        end = f"{year}-12-31"
    else:
        end_d = min(dt.date(year, 12, 31), today)
        path = meteo_dir / f"prev_{city}_{year}.upto-{end_d.strftime('%Y%m%d')}.json"
        if path.exists():
            return path
        end = end_d.strftime("%Y-%m-%d")
    params = {"latitude": lat, "longitude": lon,
              "start_date": f"{year}-01-01", "end_date": end,
              "hourly": ",".join(_prev_run_columns()), "timezone": "UTC"}
    time.sleep(THROTTLE_S)
    r = fetch(PREVIOUS_RUNS_URL, params=params, timeout=120)
    if r.status_code == 429:  # yearly 21-var calls weigh >1 in the rate limit
        time.sleep(RETRY_429_WAIT_S)
        r = fetch(PREVIOUS_RUNS_URL, params=params, timeout=120)
    r.raise_for_status()
    if year >= today.year:
        for old in meteo_dir.glob(f"prev_{city}_{year}.upto-*.json"):
            old.unlink()
    path.write_text(json.dumps(r.json()))
    return path


def fetch_production_forecast(meteo_dir, fetch=requests.get, now_utc=None):
    """Current 16-day forecast for all cities -> meteo_dir/forecast_latest.json.

    Stores fetched_utc for the archive's information_set. Returns the Path.
    """
    meteo_dir = Path(meteo_dir)
    meteo_dir.mkdir(parents=True, exist_ok=True)
    payload = {"fetched_utc": (now_utc or dt.datetime.now(dt.timezone.utc))
               .strftime("%Y-%m-%dT%H:%M:%SZ"), "cities": {}}
    for city, (lat, lon) in CITIES.items():
        r = fetch(FORECAST_URL, params={
            "latitude": lat, "longitude": lon, "forecast_days": 16,
            "hourly": ",".join(VARIABLES), "timezone": "UTC",
        }, timeout=120)
        r.raise_for_status()
        payload["cities"][city] = r.json()
    path = meteo_dir / "forecast_latest.json"
    path.write_text(json.dumps(payload))
    return path


def load_training_meteo(meteo_dir):
    """All cached prev_* JSONs -> DataFrame indexed by ts_utc.

    Columns: <var>_prev_day<N>_<city>. Missing values (archive gaps,
    wind/radiation pre-2024-01-25) stay NaN — never imputed here.
    """
    frames = []
    for path in sorted(Path(meteo_dir).glob("prev_*.json")):
        city = path.name.split("_")[1]
        data = json.loads(path.read_text())
        hourly = data.get("hourly") or {}
        times = hourly.get("time")
        if not times:
            continue
        df = pd.DataFrame({
            f"{v}_prev_day{n}_{city}": hourly.get(f"{v}_previous_day{n}")
            for v in VARIABLES for n in range(1, MAX_LEAD + 1)
        }, index=pd.to_datetime(times, utc=True))
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames).groupby(level=0).first()
    out.index.name = "ts_utc"
    return out.sort_index()


def load_production_forecast(meteo_dir):
    """forecast_latest.json -> (DataFrame indexed ts_utc with <var>_<city>, fetched_utc str)."""
    path = Path(meteo_dir) / "forecast_latest.json"
    payload = json.loads(path.read_text())
    frames = []
    for city, data in payload["cities"].items():
        hourly = data.get("hourly") or {}
        times = hourly.get("time")
        if not times:
            continue
        df = pd.DataFrame({f"{v}_{city}": hourly.get(v) for v in VARIABLES},
                          index=pd.to_datetime(times, utc=True))
        frames.append(df)
    out = pd.concat(frames, axis=1).sort_index() if frames else pd.DataFrame()
    out.index.name = "ts_utc"
    return out, payload["fetched_utc"]
