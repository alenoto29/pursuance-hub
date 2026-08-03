"""Compare the run just produced against the previous dated snapshot.

Two things matter and they are reported separately:
  - days that are new since last time (expected growth)
  - days that already existed and whose numbers moved (Apple settles spend late,
    AppsFlyer back-fills attribution) — this is the part worth reading

Usage:
    python3 run_delta.py [--outputs ../../outputs]
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
SNAPSHOT = re.compile(r"daily_(\d{4}-\d{2}-\d{2})\.csv$")
# Metrics worth reporting a move on; the rest is derived from these.
WATCHED = ("spend_eur", "installs", "installs_af", "revenue_eur", "credit_used_users")
KEY = ("date", "platform", "channel_display", "campaign_key")


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load(path):
    with path.open(encoding="utf-8") as handle:
        return {tuple(row[k] for k in KEY): row for row in csv.DictReader(handle)}


def snapshots(outputs):
    dated = sorted(p for p in outputs.glob("daily_*.csv") if SNAPSHOT.search(p.name))
    return dated


def totals(rows, field):
    values = [num(row.get(field)) for row in rows]
    present = [v for v in values if v is not None]
    return sum(present) if present else None


def compare(previous, current):
    new_days = sorted({key[0] for key in current} - {key[0] for key in previous})
    moved = []
    for key, row in current.items():
        before = previous.get(key)
        if before is None:
            continue
        for field in WATCHED:
            was, now = num(before.get(field)), num(row.get(field))
            if was is None and now is None:
                continue
            if was != now:
                moved.append((key, field, was, now))
    return new_days, moved


def fmt(value):
    return "—" if value is None else (f"{value:.2f}".rstrip("0").rstrip(".") or "0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", default=str(PROJECT / "outputs"))
    args = parser.parse_args()
    outputs = Path(args.outputs)

    dated = snapshots(outputs)
    current_path = outputs / "daily_latest.csv"
    if not current_path.exists():
        print("no daily_latest.csv — run the pipeline first")
        return 1
    current = load(current_path)

    print("totals in this run:")
    rows = list(current.values())
    for field in WATCHED:
        print(f"  {field:<22} {fmt(totals(rows, field))}")

    if len(dated) < 2:
        print("\nno earlier snapshot to compare against — first run of this dashboard")
        return 0

    previous_path = dated[-2]
    new_days, moved = compare(load(previous_path), current)
    print(f"\nvs {previous_path.name}:")
    print(f"  new days: {', '.join(new_days) if new_days else 'none'}")
    if not moved:
        print("  no past day changed")
        return 0
    print(f"  {len(moved)} value(s) changed on days that already existed:")
    for (day, platform, channel, campaign), field, was, now in sorted(moved)[:25]:
        print(f"    {day} {channel}/{campaign} {field}: {fmt(was)} -> {fmt(now)}")
    if len(moved) > 25:
        print(f"    … and {len(moved) - 25} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
