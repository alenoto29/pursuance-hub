"""ENTSO-E Transparency fetch: IT load/generation forecasts (tier 2).

Facts verified in the 2026-06-10 spike (scratch/spike_entsoe.py):
  - A65+A01 (day-ahead total load forecast) and A71+A01 (day-ahead generation
    forecast) for IT CTA `10YIT-GRTN-----B`: PT15M resolution in 2026, PT60M
    in 2022 — both handled, aggregated to hourly.
  - Day-ahead covers ONLY origin+1; later horizons have no document (ack).
  - A65+A31 (week-ahead load forecast): P1D daily min/max (businessType
    A60/A61), published Friday for the next ISO week.
  - No-data ranges return Acknowledgement_MarketDocument — empty, not error.

All ENTSO-E API code lives here. Token from docs/superpowers/entsoe.env
(key Entsoen_APIKEY, gitignored) — never committed, logged or printed.
"""
import datetime as dt
import json
import time
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

ROME = ZoneInfo("Europe/Rome")
BASE_URL = "https://web-api.tp.entsoe.eu/api"
EIC_IT = "10YIT-GRTN-----B"
ENV_KEY = "Entsoen_APIKEY"
THROTTLE_S = 1
RETRY_WAIT_S = 65

KINDS = {
    "da_load": {"documentType": "A65", "processType": "A01",
                "domain_param": "outBiddingZone_Domain", "ahead_days": 2},
    "da_gen": {"documentType": "A71", "processType": "A01",
               "domain_param": "in_Domain", "ahead_days": 2},
    "wa_load": {"documentType": "A65", "processType": "A31",
                "domain_param": "outBiddingZone_Domain", "ahead_days": 8},
}

RESOLUTION_HOURS = {"PT15M": 0.25, "PT30M": 0.5, "PT60M": 1.0}


def load_token(env_path):
    """Token from the env file, or None (caller warn-skips). Never printed."""
    env_path = Path(env_path)
    if not env_path.exists():
        return None
    for line in env_path.read_text().splitlines():
        if line.strip().startswith(ENV_KEY):
            value = line.split("=", 1)[1].strip().strip('"').strip("'")
            return value or None
    return None


def _localname(tag):
    return tag.rsplit("}", 1)[-1]


def parse_gl_xml(xml_bytes):
    """GL_MarketDocument -> row dicts; Acknowledgement -> [] (no data, no error).

    Hourly/sub-hourly rows: {"ts_utc": iso, "value": MW, "business_type": bt}.
    P1D rows (week-ahead):  {"date": local YYYY-MM-DD, "value": MW,
                             "business_type": "A60"(min)|"A61"(max)}.
    Positions are explicit (curveType A03 may omit points).
    """
    root = ET.fromstring(xml_bytes)
    if _localname(root.tag) == "Acknowledgement_MarketDocument":
        return []
    rows = []
    for ts_el in root.iter():
        if _localname(ts_el.tag) != "TimeSeries":
            continue
        bt = None
        for el in ts_el.iter():
            if _localname(el.tag) == "businessType":
                bt = el.text
                break
        for period in ts_el.iter():
            if _localname(period.tag) != "Period":
                continue
            start = resolution = None
            for el in period:
                ln = _localname(el.tag)
                if ln == "timeInterval":
                    for sub in el:
                        if _localname(sub.tag) == "start":
                            start = sub.text
                elif ln == "resolution":
                    resolution = el.text
            if start is None or resolution is None:
                continue
            start_utc = pd.Timestamp(start)
            for point in period:
                if _localname(point.tag) != "Point":
                    continue
                pos = qty = None
                for el in point:
                    ln = _localname(el.tag)
                    if ln == "position":
                        pos = int(el.text)
                    elif ln == "quantity":
                        qty = float(el.text)
                if pos is None or qty is None:
                    continue
                if resolution == "P1D":
                    # calendar-day arithmetic (absolute timedeltas would slip
                    # one local hour across DST and mislabel the day)
                    day = start_utc.tz_convert(ROME).date() + dt.timedelta(days=pos - 1)
                    rows.append({"date": day.strftime("%Y-%m-%d"),
                                 "value": qty, "business_type": bt})
                elif resolution in RESOLUTION_HOURS:
                    ts = start_utc + pd.Timedelta(hours=RESOLUTION_HOURS[resolution] * (pos - 1))
                    rows.append({"ts_utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "value": qty, "business_type": bt})
    return rows


def _fetch_chunk(token, kind, start, end, fetch=requests.get):
    """One API call (throttle + single retry on 429/5xx) -> parsed rows."""
    spec = KINDS[kind]
    params = {"securityToken": token,
              "documentType": spec["documentType"],
              "processType": spec["processType"],
              spec["domain_param"]: EIC_IT,
              "periodStart": start.strftime("%Y%m%d%H%M"),
              "periodEnd": end.strftime("%Y%m%d%H%M")}
    time.sleep(THROTTLE_S)
    r = fetch(BASE_URL, params=params, timeout=120)
    if r.status_code == 429 or r.status_code >= 500:
        time.sleep(RETRY_WAIT_S)
        r = fetch(BASE_URL, params=params, timeout=120)
    r.raise_for_status()
    return parse_gl_xml(r.content)


def fetch_year_cached(kind, year, cache_dir, token, today=None, fetch=requests.get):
    """Cache one JSON per (kind, year), incremental like the meteo cache.

    Past years immutable as <kind>_<year>.json; current year partial
    self-describing <kind>_<year>.upto-YYYYMMDD.json (covers today+ahead_days,
    so the live origin sees the already-published forecasts). Quarterly chunks.
    Returns the cached Path.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    today = today or dt.date.today()
    ahead = KINDS[kind]["ahead_days"]
    if year < today.year:
        path = cache_dir / f"{kind}_{year}.json"
        if path.exists():
            return path
        end = dt.datetime(year + 1, 1, 1)
    else:
        end_d = today + dt.timedelta(days=ahead)
        path = cache_dir / f"{kind}_{year}.upto-{end_d.strftime('%Y%m%d')}.json"
        if path.exists():
            return path
        end = dt.datetime(end_d.year, end_d.month, end_d.day)
    rows = []
    chunk_start = dt.datetime(year, 1, 1)
    while chunk_start < end:
        chunk_end = min(chunk_start + dt.timedelta(days=92), end)
        rows.extend(_fetch_chunk(token, kind, chunk_start, chunk_end, fetch=fetch))
        chunk_start = chunk_end
    if year >= today.year:
        for old in cache_dir.glob(f"{kind}_{year}.upto-*.json"):
            old.unlink()
    path.write_text(json.dumps({
        "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "kind": kind, "year": year, "rows": rows}))
    return path


def _cached_rows(cache_dir, kind):
    rows = []
    for path in sorted(Path(cache_dir).glob(f"{kind}_*.json")):
        rows.extend(json.loads(path.read_text()).get("rows", []))
    return rows


def load_da_hourly(cache_dir):
    """Cached day-ahead rows -> DataFrame indexed hourly ts_utc with
    [entsoe_load_da, entsoe_gen_da] (PT15M aggregated to hourly mean)."""
    parts = {}
    for kind, col in (("da_load", "entsoe_load_da"), ("da_gen", "entsoe_gen_da")):
        rows = [r for r in _cached_rows(cache_dir, kind) if "ts_utc" in r]
        if not rows:
            continue
        s = pd.Series([r["value"] for r in rows],
                      index=pd.to_datetime([r["ts_utc"] for r in rows], utc=True))
        s = s.groupby(level=0).mean()
        parts[col] = s.groupby(s.index.floor("h")).mean()
    if not parts:
        return pd.DataFrame()
    out = pd.DataFrame(parts).sort_index()
    out.index.name = "ts_utc"
    return out


def load_wa_daily(cache_dir):
    """Cached week-ahead rows -> DataFrame indexed by local date (Timestamp)
    with [entsoe_load_wa_min, entsoe_load_wa_max]."""
    rows = [r for r in _cached_rows(cache_dir, "wa_load") if "date" in r]
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    bt_col = {"A60": "entsoe_load_wa_min", "A61": "entsoe_load_wa_max"}
    df["col"] = df["business_type"].map(bt_col)
    df = df.dropna(subset=["col"])
    out = (df.pivot_table(index="date", columns="col", values="value", aggfunc="mean")
           .rename_axis(None, axis=1))
    out.index = pd.to_datetime(out.index)
    out.index.name = "date"
    return out.sort_index()


def wa_available_from(target_dates):
    """Publication rule (spike-verified): the week-ahead forecast covering
    target date T is published on the Friday of T's previous ISO week.
    Vectorized: DatetimeIndex/Series -> Series of availability dates."""
    t = pd.to_datetime(pd.Series(np.asarray(target_dates)))
    monday = t - pd.to_timedelta(t.dt.dayofweek, unit="D")
    return monday - pd.Timedelta(days=3)
