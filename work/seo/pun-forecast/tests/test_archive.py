import json
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from lib.archive import (SCHEMA_VERSION, write_forecast, read_archive,
                         build_track_record, live_status)


def triplets(base=100.0):
    return pd.DataFrame({
        "date": [f"2026-06-{16 + i}" for i in range(7)],
        "horizon": list(range(1, 8)),
        "p10": [base - 10 - i for i in range(7)],
        "p50": [base] * 7,
        "p90": [base + 10 + i for i in range(7)],
    })


MODEL = {"name": "lightgbm-quantile", "code_version": "abc123",
         "config_hash": "deadbeef0000", "train_window": "expanding", "train_rows": 1}
INFO = {"pun_max_date": "2026-06-15", "gas_last_session": "2026-06-13",
        "meteo_forecast_fetched_utc": "2026-06-15T05:00:00Z"}
CAL = {"method": "conformal-per-horizon", "origins_used": 52, "target_coverage": 0.8}
ANCHOR = {"last_known_week_mean": 101.5, "last_known_week": "2026-06-08/2026-06-14"}
DQ = {"meteo": 1.0, "entsoe_gen_da": 1.0}
DRIFT = {"gate_pass": True, "per_horizon": {}, "blocking": False}


def write(tmp_path, origin="2026-06-15", base=100.0, status="champion"):
    return write_forecast(tmp_path, origin, triplets(base), MODEL, INFO, CAL, ANCHOR,
                          status=status, data_quality=DQ, drift=DRIFT)


def test_schema_valid_seven_entries_no_actuals(tmp_path):
    path = write(tmp_path)
    payload = json.loads(path.read_text())
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["origin"] == "2026-06-15"
    assert len(payload["daily"]) == 7
    assert [d["horizon"] for d in payload["daily"]] == list(range(1, 8))
    for d in payload["daily"]:
        assert d["p10"] <= d["p50"] <= d["p90"]
        assert "actual" not in d  # actuals live in export, never in archive
    assert payload["model"]["code_version"] == "abc123"
    assert payload["information_set"]["pun_max_date"] == "2026-06-15"
    assert payload["status"] == "champion"
    assert payload["data_quality"] == DQ
    assert payload["drift"]["blocking"] is False


def test_rejects_bad_triplets(tmp_path):
    bad = triplets()
    bad.loc[0, "p10"] = 999.0  # crossing
    with pytest.raises(AssertionError):
        write_forecast(tmp_path, "2026-06-15", bad, MODEL, INFO, CAL, ANCHOR,
                       status="champion", data_quality=DQ, drift=DRIFT)
    with pytest.raises(AssertionError):
        write_forecast(tmp_path, "2026-06-15", triplets().head(5), MODEL, INFO, CAL,
                       ANCHOR, status="champion", data_quality=DQ, drift=DRIFT)


def test_status_is_required_and_validated(tmp_path):
    with pytest.raises(TypeError):  # omitting status must not silently pass
        write_forecast(tmp_path, "2026-06-15", triplets(), MODEL, INFO, CAL, ANCHOR)
    with pytest.raises(AssertionError):
        write_forecast(tmp_path, "2026-06-15", triplets(), MODEL, INFO, CAL, ANCHOR,
                       status="excellent", data_quality=DQ, drift=DRIFT)


def test_live_status_degrades_on_any_incomplete_group():
    assert live_status({"meteo": 1.0, "entsoe_gen_da": 1.0}) == "champion"
    assert live_status({"meteo": 1.0, "entsoe_gen_da": 0.0}) == "degraded"
    assert live_status({"meteo": 1.0, "entsoe_gen_da": 0.9583}) == "degraded"
    assert live_status({}) == "degraded"  # nothing measured, nothing claimed


def test_degraded_forecast_is_archived_not_dropped(tmp_path):
    """A hard day must stay in the record: dropping it is selection bias."""
    path = write(tmp_path, status="degraded")
    assert json.loads(path.read_text())["status"] == "degraded"
    track = build_track_record(read_archive(tmp_path), pd.DataFrame(
        {"date": ["2026-06-16"], "pun": [95.0]}))
    assert track["n_forecasts"] == 1
    assert track["by_status"] == {"degraded": 1}
    assert all(r["status"] == "degraded" for r in track["rows"])


def test_schema_1_records_read_as_unknown_status(tmp_path):
    """The pre-schema-2 snapshots (incl. the stranded 2026-07-08/09 pair) are
    not retroactively certified as champion."""
    (tmp_path / "2026-06-15.json").write_text(json.dumps(
        {"schema_version": 1, "origin": "2026-06-15",
         "daily": [{"date": "2026-06-16", "horizon": 1, "p10": 1, "p50": 2, "p90": 3}]}))
    track = build_track_record(read_archive(tmp_path), pd.DataFrame(
        {"date": ["2026-06-16"], "pun": [2.0]}))
    assert track["by_status"] == {"unknown": 1}
    assert track["rows"][0]["status"] == "unknown"


def test_idempotent_rerun_overwrites_same_origin_only(tmp_path):
    p_old = write(tmp_path, origin="2026-06-08", base=90.0)
    before = p_old.read_text()
    write(tmp_path, origin="2026-06-15", base=100.0)
    p2 = write(tmp_path, origin="2026-06-15", base=105.0)  # re-run same origin
    assert json.loads(p2.read_text())["daily"][0]["p50"] == 105.0
    assert p_old.read_text() == before  # other origins untouched
    assert len(list(Path(tmp_path).glob("*.json"))) == 2


def test_mixed_schema_versions_read(tmp_path):
    write(tmp_path, origin="2026-06-15")
    future = {"schema_version": 3, "origin": "2026-06-22",
              "daily": [{"date": "2026-06-23", "horizon": 1,
                         "p10": 1, "p50": 2, "p90": 3}],
              "new_v3_key": {"whatever": True}}
    (tmp_path / "2026-06-22.json").write_text(json.dumps(future))
    (tmp_path / ".gitkeep").write_text("")
    records = read_archive(tmp_path)
    assert [r["origin"] for r in records] == ["2026-06-15", "2026-06-22"]


def test_track_record_joins_actuals_without_touching_files(tmp_path):
    path = write(tmp_path)
    before = path.read_text()
    pun_daily = pd.DataFrame({"date": ["2026-06-16", "2026-06-17"],
                              "pun": [95.0, 200.0]})  # one in band, one out
    track = build_track_record(read_archive(tmp_path), pun_daily)
    assert track["n_forecasts"] == 1 and track["n_scored"] == 2
    scored = [r for r in track["rows"] if r["actual"] is not None]
    assert scored[0]["in_band"] is True and scored[1]["in_band"] is False
    assert track["coverage_overall"] == 0.5
    unrealized = [r for r in track["rows"] if r["actual"] is None]
    assert len(unrealized) == 5
    assert path.read_text() == before  # archive file untouched


def _ignored(path):
    """git check-ignore, rooted at the project dir so the pathspec cannot drift
    with the repo layout (a hardcoded parents[N] silently rerooted when
    work/ became work/seo/, and every assertion below passed vacuously)."""
    proj = Path(__file__).resolve().parents[1]  # work/seo/pun-forecast
    r = subprocess.run(["git", "check-ignore", path], cwd=proj,
                       capture_output=True, text=True)
    return r.returncode == 0


def test_gitignore_exception_forecasts_tracked():
    assert not _ignored("data/forecasts/probe.json"), \
        "data/forecasts/ must be git-trackable — it is the product"
    assert _ignored("data/raw/zips/probe.csv"), "data/raw/ must stay ignored"
    # the scheduler must never try to stage this: `git add` on an ignored
    # pathspec exits non-zero and used to abort the publish step
    assert _ignored("dashboard.json"), "dashboard.json is regenerated, not committed"
