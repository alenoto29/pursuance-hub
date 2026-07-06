"""Forecast archive: data/forecasts/<origin>.json, schema_version 1 (design D6).

Append-only: a committed origin file is never modified; re-running on the same
origin before commit overwrites the uncommitted file (idempotent). Files are
COMMITTED to git (deliberate gitignore exception) — they are the product.
No actuals inside: the forecast-vs-actual join is export's job.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

SCHEMA_VERSION = 1


def code_version(repo_dir):
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              cwd=repo_dir, capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def config_hash(config_path):
    return hashlib.sha256(Path(config_path).read_bytes()).hexdigest()[:12]


def write_forecast(archive_dir, origin_date, daily, model_info,
                   information_set, calibration, anchor):
    """Write <origin>.json. daily: DataFrame[date, horizon, p10, p50, p90]
    with exactly 7 rows. Returns the Path. Never touches other origins."""
    daily = daily.sort_values("horizon")
    assert len(daily) == 7 and daily["horizon"].tolist() == list(range(1, 8)), \
        "archive expects exactly 7 daily triplets, horizons 1-7"
    assert ((daily["p10"] <= daily["p50"]) & (daily["p50"] <= daily["p90"])).all(), \
        "anti-crossing violated"
    payload = {
        "schema_version": SCHEMA_VERSION,
        "origin": str(origin_date),
        "created_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "model": model_info,
        "information_set": information_set,
        "calibration": calibration,
        "daily": [
            {"date": str(r["date"]), "horizon": int(r["horizon"]),
             "p10": round(float(r["p10"]), 3), "p50": round(float(r["p50"]), 3),
             "p90": round(float(r["p90"]), 3)}
            for _, r in daily.iterrows()],
        "anchor": anchor,
    }
    archive_dir = Path(archive_dir)
    archive_dir.mkdir(parents=True, exist_ok=True)
    path = archive_dir / f"{origin_date}.json"
    path.write_text(json.dumps(payload, indent=1))
    return path


def read_archive(archive_dir):
    """All committed forecasts, every schema_version ever written.

    Returns list of payload dicts sorted by origin. Duplicate origins cannot
    happen on disk (one file per origin); unknown future schema versions are
    read as-is (forward-compatible: only keys known per-version are consumed)."""
    records = []
    for path in sorted(Path(archive_dir).glob("*.json")):
        if path.name == ".gitkeep":
            continue
        try:
            payload = json.loads(path.read_text())
        except json.JSONDecodeError:
            print(f"WARN: unreadable archive file {path.name}, skipped")
            continue
        if "origin" not in payload or "daily" not in payload:
            print(f"WARN: archive file {path.name} missing core keys, skipped")
            continue
        records.append(payload)
    seen = {}
    for rec in records:  # last wins on (impossible but guarded) duplicates
        if rec["origin"] in seen:
            print(f"WARN: duplicate origin {rec['origin']} in archive, last committed wins")
        seen[rec["origin"]] = rec
    return [seen[k] for k in sorted(seen)]


def build_track_record(records, pun_daily):
    """Join archived forecasts with realized daily PUN.

    pun_daily: DataFrame[date(str), pun]. Returns dict with per-forecast rows
    (predicted triplet vs actual where realized) + overall band coverage."""
    actual = dict(zip(pun_daily["date"], pun_daily["pun"]))
    rows, hits, scored = [], 0, 0
    for rec in records:
        for d in rec["daily"]:
            y = actual.get(d["date"])
            row = {"origin": rec["origin"], **d,
                   "actual": round(float(y), 3) if y is not None else None}
            if y is not None:
                scored += 1
                row["in_band"] = bool(d["p10"] <= y <= d["p90"])
                hits += row["in_band"]
                row["abs_err_p50"] = round(abs(d["p50"] - y), 3)
            rows.append(row)
    return {"rows": rows,
            "coverage_overall": round(hits / scored, 4) if scored else None,
            "n_scored": scored, "n_forecasts": len(records)}
