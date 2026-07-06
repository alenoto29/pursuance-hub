"""Canonical hourly UTC PUN series from raw GME rows.

Recipe verified in the 2026-06-10 data spike: GME `Ora` is POSITIONAL
(k-th hour of the local day, 1..23 on DST start, 1..25 on DST end), so
UTC = (local midnight Europe/Rome -> UTC) + (k-1) hours, with k = row
position ordered by `Ora`. Raw rows are never reinterpreted.
"""
import datetime as dt
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from lib.gme_parse import parse_mgp_xml

ROME = ZoneInfo("Europe/Rome")


def hourly_rows_from_zips(zips_dir, market="MGP"):
    """Parse hourly rows from cached <market>_*.zip files.

    Only members named *MGPPrezzi.xml are parsed; *MGPPrezzi15.xml (15-min
    MTU files present in 2026+ zips) are skipped by filename.
    """
    rows = []
    for zip_path in sorted(Path(zips_dir).glob(f"{market}_*.zip")):
        with zipfile.ZipFile(zip_path) as z:
            for member in z.namelist():
                name = member.rsplit("/", 1)[-1]
                if not name.endswith("MGPPrezzi.xml") or name.endswith("MGPPrezzi15.xml"):
                    continue
                rows.extend(parse_mgp_xml(z.read(member)))
    return rows


def to_canonical_utc(rows):
    """Raw rows -> DataFrame[ts_utc (tz-aware UTC), pun], hourly, sorted."""
    if not rows:
        return pd.DataFrame(columns=["ts_utc", "pun"])
    df = pd.DataFrame(rows).drop_duplicates(subset=["date", "hour"])
    out_ts, out_pun = [], []
    for date_s, day in df.groupby("date"):
        day = day.sort_values("hour")
        y, m, d = (int(x) for x in date_s.split("-"))
        midnight_utc = dt.datetime(y, m, d, tzinfo=ROME).astimezone(dt.timezone.utc)
        for k, pun in enumerate(day["pun"].tolist()):
            out_ts.append(midnight_utc + dt.timedelta(hours=k))
            out_pun.append(pun)
    canon = pd.DataFrame({"ts_utc": pd.to_datetime(out_ts, utc=True), "pun": out_pun})
    return canon.sort_values("ts_utc").reset_index(drop=True)


def validate_continuity(canon):
    """Return (gaps, dups) over the series span; both must be 0."""
    ts = canon["ts_utc"]
    dups = int(ts.duplicated().sum())
    if len(ts) < 2:
        return 0, dups
    gaps = int((ts.diff().dropna() != pd.Timedelta(hours=1)).sum())
    return gaps, dups


def daily_from_hourly(canon):
    """Local-day (Europe/Rome) mean -> DataFrame[date (str YYYY-MM-DD), pun]."""
    if canon.empty:
        return pd.DataFrame(columns=["date", "pun"])
    local = canon["ts_utc"].dt.tz_convert("Europe/Rome")
    df = pd.DataFrame({"date": local.dt.strftime("%Y-%m-%d"), "pun": canon["pun"]})
    return df.groupby("date", as_index=False)["pun"].mean().sort_values("date").reset_index(drop=True)
