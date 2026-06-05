import io, zipfile
from pathlib import Path
from lib.ingest import daily_from_zips

FIXTURE = (Path(__file__).parent / "fixtures" / "sample_mgp.xml").read_bytes()


def _make_zip(tmp_path, name, members):
    p = tmp_path / name
    with zipfile.ZipFile(p, "w") as z:
        for fn, data in members.items():
            z.writestr(fn, data)
    return p


def test_daily_from_zips_aggregates_hourly_to_daily_mean(tmp_path):
    zips_dir = tmp_path / "zips"
    zips_dir.mkdir()
    _make_zip(zips_dir, "2024.zip", {"20240101MGPPrezzi.xml": FIXTURE})
    df = daily_from_zips(zips_dir)
    assert list(df.columns) == ["date", "pun"]
    assert len(df) == 2
    # 2024-01-01: mean(78.45, 81.55) == 80.00
    row = df[df["date"] == "2024-01-01"].iloc[0]
    assert round(row["pun"], 2) == 80.00
    # sorted ascending by date
    assert df.iloc[0]["date"] == "2024-01-01"


def test_daily_from_zips_empty_dir_returns_empty(tmp_path):
    zips_dir = tmp_path / "zips"
    zips_dir.mkdir()
    df = daily_from_zips(zips_dir)
    assert df.empty
