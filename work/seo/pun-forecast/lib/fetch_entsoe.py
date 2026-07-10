"""ENTSO-E Transparency fetch: IT load/generation forecasts (tier 2).

Facts verified in the 2026-06-10 spike (scratch/spike_entsoe.py):
  - A65+A01 (day-ahead total load forecast) and A71+A01 (day-ahead generation
    forecast) for IT CTA `10YIT-GRTN-----B`: PT15M resolution in 2026, PT60M
    in 2022 — both handled, aggregated to hourly.
  - Day-ahead covers ONLY origin+1; later horizons have no document (ack).
  - A65+A31 (week-ahead load forecast): P1D daily min/max (businessType
    A60/A61), published Friday for the next ISO week.
  - No-data ranges return Acknowledgement_MarketDocument — empty, not error.

Facts verified in the 2026-06-11 spike (scratch/spike_entsoe_a69.py):
  - A69+A01 (day-ahead wind & solar forecast) for IT: psrTypes B16 (solar)
    and B19 (wind onshore) only — no offshore (B18) TimeSeries for IT.
    History reaches 2022 (PT60M), PT15M in 2026. Day-ahead only (ack beyond).
  - Publication timing: afternoon of D-1 (like A71; A65 is morning) — same
    operational window as the adopted load/gen features (evening weekly run).

All ENTSO-E API code lives here. Token from docs/superpowers/entsoe.env
(key Entsoen_APIKEY, gitignored) — never committed, logged or printed.
"""
import datetime as dt
import json
import re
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
    "da_wind_solar": {"documentType": "A69", "processType": "A01",
                      "domain_param": "in_Domain", "ahead_days": 2},
}

# Day-ahead kinds: the only ones that must carry the D+1 delivery day at the
# forecast cutoff. A65 publishes in the morning, A71/A69 in the afternoon
# (MoP ref2: guaranteed by 18:00 Brussels) — hence the 18:30 cutoff. Their
# current-year cache is validated on content, never on filename.
DA_KINDS = ("da_load", "da_gen", "da_wind_solar")

# A44 day-ahead prices for coupled neighbor zones (add-pun-neighbor-prices).
# SDAC coupling: published together with the Italian price -> any delivery
# day <= origin is in the origin's information set.
PRICE_ZONES = {"fr": "10YFR-RTE------C", "ch": "10YCH-SWISSGRIDZ",
               "at": "10YAT-APG------L"}
PRICE_AHEAD_DAYS = 2

# psrType -> renewables feature column (B18 offshore absent for IT but kept
# in the wind sum for safety should it ever appear)
PSR_COL = {"B16": "entsoe_solar_da", "B18": "entsoe_wind_da", "B19": "entsoe_wind_da"}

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


def scrub_token(e):
    """Exception text safe for logs: ENTSO-E HTTPError messages embed the
    request URL, which carries securityToken=<secret>."""
    return re.sub(r"securityToken=[^&\s]+", "securityToken=***", str(e))


def _localname(tag):
    return tag.rsplit("}", 1)[-1]


def _parse_market_xml(xml_bytes, value_tag):
    """Shared TimeSeries/Period/Point walk; the point value lives in
    <value_tag> (GL: quantity, Publication: price.amount)."""
    root = ET.fromstring(xml_bytes)
    if _localname(root.tag) == "Acknowledgement_MarketDocument":
        return []
    rows = []
    for ts_el in root.iter():
        if _localname(ts_el.tag) != "TimeSeries":
            continue
        bt = psr = None
        for el in ts_el.iter():
            ln = _localname(el.tag)
            if ln == "businessType" and bt is None:
                bt = el.text
            elif ln == "psrType" and psr is None:
                psr = el.text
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
                    elif ln == value_tag:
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
                                 "value": qty, "business_type": bt,
                                 "psr_type": psr})
    return rows


def parse_gl_xml(xml_bytes):
    """GL_MarketDocument -> row dicts; Acknowledgement -> [] (no data, no error).

    Hourly/sub-hourly rows: {"ts_utc": iso, "value": MW, "business_type": bt,
                             "psr_type": psr-or-None (A69 splits by TimeSeries)}.
    P1D rows (week-ahead):  {"date": local YYYY-MM-DD, "value": MW,
                             "business_type": "A60"(min)|"A61"(max)}.
    Positions are explicit (curveType A03 may omit points).
    """
    return _parse_market_xml(xml_bytes, "quantity")


def parse_publication_xml(xml_bytes):
    """Publication_MarketDocument (A44 day-ahead prices) -> hourly/sub-hourly
    rows {"ts_utc", "value", ...}; Acknowledgement -> []. Same walk as
    parse_gl_xml but the point value lives in <price.amount>."""
    return _parse_market_xml(xml_bytes, "price.amount")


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


def covered_local_dates(rows):
    """Set of Europe/Rome calendar days the cached rows actually carry.

    Hourly rows are stamped in UTC (22:00Z in summer is already the next local
    day); P1D week-ahead rows carry the local date directly."""
    days = {r["date"] for r in rows if "date" in r}
    hourly = [r["ts_utc"] for r in rows if "ts_utc" in r]
    if hourly:
        idx = pd.to_datetime(hourly, utc=True, format="mixed").tz_convert(ROME)
        days |= set(idx.strftime("%Y-%m-%d"))
    return days


def _cache_complete(path, kind, today):
    """A current-year partial cache counts as complete only when it carries the
    D+1 delivery day of a day-ahead kind. Before ~18:00 the A71/A69 documents
    for D+1 do not exist yet: the file is written, exists, and is useless for
    the live origin. Trusting the filename is what produced the training-serving
    skew (backtest saw generation forecasts the 13:30 run never had)."""
    if kind not in DA_KINDS:
        return True
    rows = json.loads(path.read_text()).get("rows", [])
    d1 = (today + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    return d1 in covered_local_dates(rows)


def fetch_year_cached(kind, year, cache_dir, token, today=None, fetch=requests.get):
    """Cache one JSON per (kind, year), incremental like the meteo cache.

    Past years immutable as <kind>_<year>.json; current year partial
    self-describing <kind>_<year>.upto-YYYYMMDD.json (covers today+ahead_days,
    so the live origin sees the already-published forecasts). Quarterly chunks.
    A day-ahead partial missing D+1 is refetched, so a run before publication
    retries later the same day instead of freezing an empty cache.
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
        if path.exists() and _cache_complete(path, kind, today):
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


def _fetch_price_chunk(token, eic, start, end, fetch=requests.get):
    """One A44 call (throttle + single retry on 429/5xx) -> parsed rows."""
    params = {"securityToken": token, "documentType": "A44",
              "in_Domain": eic, "out_Domain": eic,
              "periodStart": start.strftime("%Y%m%d%H%M"),
              "periodEnd": end.strftime("%Y%m%d%H%M")}
    time.sleep(THROTTLE_S)
    r = fetch(BASE_URL, params=params, timeout=120)
    if r.status_code == 429 or r.status_code >= 500:
        time.sleep(RETRY_WAIT_S)
        r = fetch(BASE_URL, params=params, timeout=120)
    r.raise_for_status()
    return parse_publication_xml(r.content)


def fetch_price_year_cached(zone, year, cache_dir, token, today=None,
                            fetch=requests.get):
    """Cache one JSON per (zone, year), same layout/naming discipline as
    fetch_year_cached (immutable past years, self-describing partial current
    year, quarterly chunks). kind name: price_<zone>."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    today = today or dt.date.today()
    kind = f"price_{zone}"
    eic = PRICE_ZONES[zone]
    if year < today.year:
        path = cache_dir / f"{kind}_{year}.json"
        if path.exists():
            return path
        end = dt.datetime(year + 1, 1, 1)
    else:
        end_d = today + dt.timedelta(days=PRICE_AHEAD_DAYS)
        path = cache_dir / f"{kind}_{year}.upto-{end_d.strftime('%Y%m%d')}.json"
        if path.exists():
            return path
        end = dt.datetime(end_d.year, end_d.month, end_d.day)
    rows = []
    chunk_start = dt.datetime(year, 1, 1)
    while chunk_start < end:
        chunk_end = min(chunk_start + dt.timedelta(days=92), end)
        rows.extend(_fetch_price_chunk(token, eic, chunk_start, chunk_end, fetch=fetch))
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


def d1_completeness(cache_dir, target_date):
    """{day-ahead kind: bool} — is the D+1 delivery day present on disk?

    The source-level half of the data-quality check: it decides whether the
    cutoff had the published documents at all. The feature-level half lives in
    lib/matrix.d1_feature_completeness (what the model actually consumed)."""
    cache_dir = Path(cache_dir)
    if not cache_dir.exists():
        return {kind: False for kind in DA_KINDS}
    day = target_date.strftime("%Y-%m-%d")
    return {kind: day in covered_local_dates(_cached_rows(cache_dir, kind))
            for kind in DA_KINDS}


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


def load_price_hourly(cache_dir):
    """Cached A44 rows -> DataFrame indexed hourly ts_utc with one
    price_<zone> column per zone found (PT15M aggregated to hourly mean)."""
    parts = {}
    for zone in PRICE_ZONES:
        rows = [r for r in _cached_rows(cache_dir, f"price_{zone}") if "ts_utc" in r]
        if not rows:
            continue
        s = pd.Series([r["value"] for r in rows],
                      index=pd.to_datetime([r["ts_utc"] for r in rows], utc=True))
        s = s.groupby(level=0).mean()
        parts[f"price_{zone}"] = s.groupby(s.index.floor("h")).mean()
    if not parts:
        return pd.DataFrame()
    out = pd.DataFrame(parts).sort_index()
    out.index.name = "ts_utc"
    return out


def load_res_hourly(cache_dir):
    """Cached A69 rows -> DataFrame indexed hourly ts_utc with
    [entsoe_solar_da, entsoe_wind_da]. Wind = onshore+offshore summed per
    timestamp, then hourly mean (PT15M aggregated). Old cache files without
    psr_type yield nothing here (r.get -> None, unmapped)."""
    rows = [r for r in _cached_rows(cache_dir, "da_wind_solar")
            if "ts_utc" in r and r.get("psr_type") in PSR_COL]
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame({"ts": pd.to_datetime([r["ts_utc"] for r in rows], utc=True),
                       "psr": [r["psr_type"] for r in rows],
                       "col": [PSR_COL[r["psr_type"]] for r in rows],
                       "value": [r["value"] for r in rows]})
    # per psr: dedupe overlapping cache rows (mean per exact ts), aggregate to
    # hourly mean (resolutions differ per psr); only then sum psr types sharing
    # a column (wind on+off) on the common hourly grid (min_count keeps NaN
    # when no psr reported the hour)
    out = {}
    for col, g in df.groupby("col"):
        hourly = []
        for _, gg in g.groupby("psr"):
            s = gg.groupby("ts")["value"].mean()
            hourly.append(s.groupby(s.index.floor("h")).mean())
        out[col] = pd.concat(hourly, axis=1).sum(axis=1, min_count=1)
    out = pd.DataFrame(out).sort_index()
    # ENTSO-E omits nighttime solar points: missing solar in an hour where the
    # document exists (wind reported) means zero production, not missing data
    if {"entsoe_solar_da", "entsoe_wind_da"} <= set(out.columns):
        night = out["entsoe_solar_da"].isna() & out["entsoe_wind_da"].notna()
        out.loc[night, "entsoe_solar_da"] = 0.0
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
