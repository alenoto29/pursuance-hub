"""Fetch GME MGP zips programmatically and build the canonical PUN series.

v2: downloads yearly zips via lib/gme_fetch (incremental cache in
data/raw/zips/), builds the canonical hourly UTC series (lib/canonical) and
derives the daily mean from it. Offline runs reuse cached zips with a warning.

Outputs:
  data/raw/pun_hourly.csv  (ts_utc, pun)        — canonical hourly UTC series
  data/raw/pun_daily.csv   (date, pun)          — local-day mean, product series
"""
import sys
import yaml
from pathlib import Path

from lib.gme_fetch import fetch_history
from lib.canonical import (hourly_rows_from_zips, to_canonical_utc,
                           validate_continuity, daily_from_hourly)

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    zips_dir = HERE / cfg["paths"]["raw_zips"]
    start_year = cfg.get("fetch", {}).get("start_year", 2022)

    try:
        fetch_history("MGP", start_year, zips_dir)
    except Exception as e:  # offline / GME down: warn, reuse cache
        print(f"WARN: MGP fetch failed ({e}); reusing cached zips in {zips_dir}")

    rows = hourly_rows_from_zips(zips_dir, market="MGP")
    if not rows:
        print(f"ERROR: no PUN rows. No cached MGP zips in {zips_dir} and fetch failed.")
        sys.exit(1)

    canon = to_canonical_utc(rows)
    gaps, dups = validate_continuity(canon)
    if gaps or dups:
        print(f"ERROR: canonical UTC series broken: gaps={gaps} dups={dups}")
        sys.exit(1)

    hourly_out = HERE / cfg["paths"]["pun_hourly"]
    hourly_out.parent.mkdir(parents=True, exist_ok=True)
    canon.assign(ts_utc=canon["ts_utc"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")) \
         .to_csv(hourly_out, index=False)

    daily = daily_from_hourly(canon)
    daily_out = HERE / cfg["paths"]["pun_daily"]
    daily.to_csv(daily_out, index=False)

    print(f"OK: {len(canon)} hourly rows (gaps=0 dups=0) -> {hourly_out}")
    print(f"OK: {len(daily)} daily rows {daily['date'].iloc[0]}..{daily['date'].iloc[-1]} -> {daily_out}")


if __name__ == "__main__":
    main()
