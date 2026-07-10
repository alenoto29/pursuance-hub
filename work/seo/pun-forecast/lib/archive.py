"""Forecast archive: data/forecasts/<origin>.json, schema_version 2 (design D6).

Append-only: a committed origin file is never modified; re-running on the same
origin before commit overwrites the uncommitted file (idempotent). Files are
COMMITTED to git (deliberate gitignore exception) — they are the product.
No actuals inside: the forecast-vs-actual join is export's job.

EVERY forecast produced at the cutoff is archived, whatever its quality. A run
that only publishes its good days reports a track record of its good days:
selection bias, not a track record. Honesty lives in `status`, never in a
missing file. Schema 2 adds `status` + `data_quality` + `drift`.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

SCHEMA_VERSION = 2

# champion  — every enabled feature group was complete for D+1 at the cutoff
# degraded  — the champion model ran with a hole in its live information set
# fallback  — reserved: emitted once a reduced-feature/naive fallback model has
#             been validated on its own. Nothing writes it yet; a status the
#             code cannot produce is a promise, so it stays unused until then.
STATUSES = ("champion", "degraded", "fallback")


def live_status(data_quality):
    """champion only when the live D+1 information set is whole."""
    if not data_quality:
        return "degraded"
    return "champion" if all(v == 1.0 for v in data_quality.values()) else "degraded"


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
                   information_set, calibration, anchor, *,
                   status, data_quality, drift):
    """Write <origin>.json. daily: DataFrame[date, horizon, p10, p50, p90]
    with exactly 7 rows. Returns the Path. Never touches other origins.

    status/data_quality/drift are required: a snapshot whose quality is unstated
    reads as a clean forecast, which is the failure this schema exists to stop.
    drift is recorded, never consulted — it describes the historical backtest,
    not this forecast."""
    assert status in STATUSES, f"unknown status {status!r}"
    daily = daily.sort_values("horizon")
    assert len(daily) == 7 and daily["horizon"].tolist() == list(range(1, 8)), \
        "archive expects exactly 7 daily triplets, horizons 1-7"
    assert ((daily["p10"] <= daily["p50"]) & (daily["p50"] <= daily["p90"])).all(), \
        "anti-crossing violated"
    payload = {
        "schema_version": SCHEMA_VERSION,
        "origin": str(origin_date),
        "created_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status,
        "data_quality": data_quality,
        "drift": drift,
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
    by_status = {}
    for rec in records:
        # schema 1 predates the status field: "unknown", never silently champion
        status = rec.get("status", "unknown")
        by_status[status] = by_status.get(status, 0) + 1
        for d in rec["daily"]:
            y = actual.get(d["date"])
            row = {"origin": rec["origin"], "status": status, **d,
                   "actual": round(float(y), 3) if y is not None else None}
            if y is not None:
                scored += 1
                row["in_band"] = bool(d["p10"] <= y <= d["p90"])
                hits += row["in_band"]
                row["abs_err_p50"] = round(abs(d["p50"] - y), 3)
            rows.append(row)
    return {"rows": rows,
            "coverage_overall": round(hits / scored, 4) if scored else None,
            "n_scored": scored, "n_forecasts": len(records),
            "by_status": by_status}
