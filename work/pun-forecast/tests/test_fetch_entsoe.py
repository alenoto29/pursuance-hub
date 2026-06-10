import datetime as dt
import json
from pathlib import Path

import pandas as pd

from lib.fetch_entsoe import (parse_gl_xml, fetch_year_cached, load_da_hourly,
                              load_wa_daily, load_token, wa_available_from)

NS = 'xmlns="urn:iec62325.351:tc57wg16:451-6:generationloaddocument:3:0"'

HOURLY_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<GL_MarketDocument {NS}>
  <TimeSeries>
    <businessType>A04</businessType>
    <Period>
      <timeInterval><start>2022-01-09T23:00Z</start><end>2022-01-10T01:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>23436.0</quantity></Point>
      <Point><position>2</position><quantity>22476.0</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>""".encode()

QUARTER_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<GL_MarketDocument {NS}>
  <TimeSeries>
    <businessType>A04</businessType>
    <Period>
      <timeInterval><start>2026-05-26T22:00Z</start><end>2026-05-26T23:00Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><quantity>100.0</quantity></Point>
      <Point><position>2</position><quantity>200.0</quantity></Point>
      <Point><position>3</position><quantity>300.0</quantity></Point>
      <Point><position>4</position><quantity>400.0</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>""".encode()

WEEK_AHEAD_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<GL_MarketDocument {NS}>
  <TimeSeries>
    <businessType>A60</businessType>
    <Period>
      <timeInterval><start>2026-06-10T22:00Z</start><end>2026-06-12T22:00Z</end></timeInterval>
      <resolution>P1D</resolution>
      <Point><position>1</position><quantity>26274.0</quantity></Point>
      <Point><position>2</position><quantity>26470.0</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <businessType>A61</businessType>
    <Period>
      <timeInterval><start>2026-06-10T22:00Z</start><end>2026-06-12T22:00Z</end></timeInterval>
      <resolution>P1D</resolution>
      <Point><position>1</position><quantity>39669.0</quantity></Point>
      <Point><position>2</position><quantity>40689.0</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>""".encode()

ACK_XML = b"""<?xml version="1.0" encoding="utf-8"?>
<Acknowledgement_MarketDocument xmlns="urn:iec62325.351:tc57wg16:451-1:acknowledgementdocument:8:1">
  <Reason><code>999</code><text>No matching data found</text></Reason>
</Acknowledgement_MarketDocument>"""


def test_parse_hourly_positions_are_utc():
    rows = parse_gl_xml(HOURLY_XML)
    assert [(r["ts_utc"], r["value"]) for r in rows] == [
        ("2022-01-09T23:00:00Z", 23436.0), ("2022-01-10T00:00:00Z", 22476.0)]


def test_parse_week_ahead_p1d_local_dates_min_max():
    rows = parse_gl_xml(WEEK_AHEAD_XML)
    mins = [r for r in rows if r["business_type"] == "A60"]
    maxs = [r for r in rows if r["business_type"] == "A61"]
    # 22:00Z = local midnight Europe/Rome (CEST): day labels follow local calendar
    assert [(r["date"], r["value"]) for r in mins] == [
        ("2026-06-11", 26274.0), ("2026-06-12", 26470.0)]
    assert maxs[0]["value"] == 39669.0


def test_parse_ack_is_empty_not_error():
    assert parse_gl_xml(ACK_XML) == []


def _write_cache(cache_dir, kind, year, rows):
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    (Path(cache_dir) / f"{kind}_{year}.json").write_text(
        json.dumps({"kind": kind, "year": year, "rows": rows}))


def test_load_da_hourly_aggregates_pt15m(tmp_path):
    _write_cache(tmp_path, "da_load", 2026, parse_gl_xml(QUARTER_XML))
    df = load_da_hourly(tmp_path)
    assert len(df) == 1
    assert df["entsoe_load_da"].iloc[0] == 250.0  # mean of the 4 quarter-hours


def test_load_wa_daily_pivots_min_max(tmp_path):
    _write_cache(tmp_path, "wa_load", 2026, parse_gl_xml(WEEK_AHEAD_XML))
    df = load_wa_daily(tmp_path)
    assert list(df.columns) == ["entsoe_load_wa_max", "entsoe_load_wa_min"]
    assert df.loc[pd.Timestamp("2026-06-11"), "entsoe_load_wa_min"] == 26274.0
    assert df.loc[pd.Timestamp("2026-06-12"), "entsoe_load_wa_max"] == 40689.0


def test_cache_idempotent_no_http_when_cached(tmp_path):
    calls = []

    class FakeResp:
        status_code = 200
        content = ACK_XML
        def raise_for_status(self):
            pass

    def fake_fetch(url, params=None, timeout=None):
        calls.append(params["periodStart"])
        return FakeResp()

    today = dt.date(2026, 6, 10)
    p1 = fetch_year_cached("da_load", 2025, tmp_path, "tok", today=today, fetch=fake_fetch)
    n_first = len(calls)
    assert n_first > 0 and p1.exists()
    p2 = fetch_year_cached("da_load", 2025, tmp_path, "tok", today=today, fetch=fake_fetch)
    assert p2 == p1 and len(calls) == n_first  # second call: zero HTTP


def test_current_year_cache_self_describing_and_replaced(tmp_path):
    class FakeResp:
        status_code = 200
        content = ACK_XML
        def raise_for_status(self):
            pass

    fake = lambda url, params=None, timeout=None: FakeResp()
    p1 = fetch_year_cached("da_load", 2026, tmp_path, "tok",
                           today=dt.date(2026, 6, 10), fetch=fake)
    assert p1.name == "da_load_2026.upto-20260612.json"  # today + ahead_days(2)
    p2 = fetch_year_cached("da_load", 2026, tmp_path, "tok",
                           today=dt.date(2026, 6, 11), fetch=fake)
    assert p2.name == "da_load_2026.upto-20260613.json"
    assert not p1.exists()  # stale partial replaced


def test_load_token_missing_file_and_key(tmp_path):
    assert load_token(tmp_path / "nope.env") is None
    env = tmp_path / "e.env"
    env.write_text("OTHER_KEY=abc\n")
    assert load_token(env) is None
    env.write_text('Entsoen_APIKEY="secret-token"\n')
    assert load_token(env) == "secret-token"


def test_wa_available_from_friday_of_previous_iso_week():
    # target Wed 2026-06-17 (ISO week Jun 15-21) -> published Fri 2026-06-12
    # target Sun 2026-06-14 (ISO week Jun 8-14)  -> published Fri 2026-06-05
    # target Mon 2026-06-15 (week start)         -> published Fri 2026-06-12
    out = wa_available_from(pd.to_datetime(["2026-06-17", "2026-06-14", "2026-06-15"]))
    assert list(out) == [pd.Timestamp("2026-06-12"), pd.Timestamp("2026-06-05"),
                         pd.Timestamp("2026-06-12")]
