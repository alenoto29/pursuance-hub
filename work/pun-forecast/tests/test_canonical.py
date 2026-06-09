import datetime as dt
import io
import zipfile

import pandas as pd

from lib.canonical import (hourly_rows_from_zips, to_canonical_utc,
                           validate_continuity, daily_from_hourly)
from lib.gme_parse import parse_mgp_xml


def mgp_day_xml(date_s, n_hours, base_price=100.0):
    """Synthetic GME day XML, Italian comma decimals, positional Ora 1..n."""
    rows = "".join(
        f"<Prezzi><Data>{date_s}</Data><Mercato>MGP</Mercato><Ora>{o}</Ora>"
        f"<PUN>{str(base_price + o).replace('.', ',')}</PUN></Prezzi>"
        for o in range(1, n_hours + 1))
    return f'<?xml version="1.0" encoding="utf-8"?><NewDataSet>{rows}</NewDataSet>'.encode()


def hours_for_day(d):
    if d == dt.date(2024, 3, 31):
        return 23  # DST start
    if d == dt.date(2024, 10, 27):
        return 25  # DST end
    return 24


def synth_2024_rows():
    rows = []
    d = dt.date(2024, 1, 1)
    while d.year == 2024:
        rows.extend(parse_mgp_xml(mgp_day_xml(d.strftime("%Y%m%d"), hours_for_day(d))))
        d += dt.timedelta(days=1)
    return rows


def test_dst_day_row_counts():
    march = parse_mgp_xml(mgp_day_xml("20240331", 23))
    october = parse_mgp_xml(mgp_day_xml("20241027", 25))
    assert len(march) == 23 and [r["hour"] for r in march] == list(range(1, 24))
    assert len(october) == 25 and [r["hour"] for r in october] == list(range(1, 26))
    # each maps to consecutive UTC hours
    for day_rows, n in ((march, 23), (october, 25)):
        canon = to_canonical_utc(day_rows)
        assert len(canon) == n
        assert validate_continuity(canon) == (0, 0)


def test_full_2024_continuity():
    canon = to_canonical_utc(synth_2024_rows())
    assert len(canon) == 8784
    assert validate_continuity(canon) == (0, 0)
    assert canon["ts_utc"].iloc[0] == pd.Timestamp("2023-12-31 23:00:00", tz="UTC")
    assert canon["ts_utc"].iloc[-1] == pd.Timestamp("2024-12-31 22:00:00", tz="UTC")


def test_zip_member_filter_skips_prezzi15_and_gas(tmp_path):
    hourly = mgp_day_xml("20260101", 24)
    quarter = hourly.replace(b"<Prezzi>", b"<Prezzi15>").replace(b"</Prezzi>", b"</Prezzi15>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("20260101MGPPrezzi.xml", hourly)
        z.writestr("20260101MGPPrezzi15.xml", quarter)
        z.writestr("20260101MGPGASSintesiScambio.xml", b"<NewDataSet/>")
    (tmp_path / "MGP_2026.upto-20260101.zip").write_bytes(buf.getvalue())

    rows = hourly_rows_from_zips(tmp_path, market="MGP")
    assert len(rows) == 24


def test_market_glob_excludes_gas_zips(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("20260101MGPPrezzi.xml", mgp_day_xml("20260101", 24))
    (tmp_path / "MGPGAS_2026.zip").write_bytes(buf.getvalue())
    assert hourly_rows_from_zips(tmp_path, market="MGP") == []


def test_daily_is_mean_of_hourly():
    rows = parse_mgp_xml(mgp_day_xml("20240615", 24, base_price=100.0))
    daily = daily_from_hourly(to_canonical_utc(rows))
    assert len(daily) == 1
    assert daily["date"].iloc[0] == "2024-06-15"
    expected = sum(100.0 + o for o in range(1, 25)) / 24
    assert abs(daily["pun"].iloc[0] - expected) < 1e-9
