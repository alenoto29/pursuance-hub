import datetime as dt
import json
from pathlib import Path

import pandas as pd

from lib.fetch_entsoe import (parse_gl_xml, fetch_year_cached, load_da_hourly,
                              load_wa_daily, load_token, wa_available_from,
                              covered_local_dates, d1_completeness)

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


# --- A69 wind & solar (add-pun-entsoe-renewables) ---

A69_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<GL_MarketDocument {NS}>
  <TimeSeries>
    <businessType>A93</businessType>
    <MktPSRType><psrType>B16</psrType></MktPSRType>
    <Period>
      <timeInterval><start>2026-06-01T00:00Z</start><end>2026-06-01T01:00Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><quantity>100.0</quantity></Point>
      <Point><position>2</position><quantity>200.0</quantity></Point>
      <Point><position>3</position><quantity>300.0</quantity></Point>
      <Point><position>4</position><quantity>400.0</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <businessType>A93</businessType>
    <MktPSRType><psrType>B19</psrType></MktPSRType>
    <Period>
      <timeInterval><start>2026-06-01T00:00Z</start><end>2026-06-01T01:00Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><quantity>10.0</quantity></Point>
      <Point><position>2</position><quantity>20.0</quantity></Point>
      <Point><position>3</position><quantity>30.0</quantity></Point>
      <Point><position>4</position><quantity>40.0</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <businessType>A93</businessType>
    <MktPSRType><psrType>B18</psrType></MktPSRType>
    <Period>
      <timeInterval><start>2026-06-01T00:00Z</start><end>2026-06-01T01:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>5.0</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>""".encode()


def test_parse_a69_captures_psr_type():
    rows = parse_gl_xml(A69_XML)
    psr = {r["psr_type"] for r in rows}
    assert psr == {"B16", "B18", "B19"}
    # existing kinds keep parsing with psr_type=None
    assert all(r["psr_type"] is None for r in parse_gl_xml(HOURLY_XML))


def test_load_res_hourly_maps_solar_and_sums_wind(tmp_path):
    from lib.fetch_entsoe import load_res_hourly
    _write_cache(tmp_path, "da_wind_solar", 2026, parse_gl_xml(A69_XML))
    df = load_res_hourly(tmp_path)
    assert len(df) == 1
    assert df["entsoe_solar_da"].iloc[0] == 250.0    # PT15M hourly mean
    assert df["entsoe_wind_da"].iloc[0] == 30.0      # B19 mean 25 + B18 5


def test_load_res_hourly_ignores_legacy_rows_without_psr(tmp_path):
    from lib.fetch_entsoe import load_res_hourly
    rows = [{"ts_utc": "2026-06-01T00:00:00Z", "value": 1.0, "business_type": "A04"}]
    _write_cache(tmp_path, "da_wind_solar", 2026, rows)
    assert load_res_hourly(tmp_path).empty


def test_load_res_hourly_night_solar_zero_not_nan(tmp_path):
    from lib.fetch_entsoe import load_res_hourly
    rows = [  # wind reported at 22:00, solar omitted (night) -> solar = 0
        {"ts_utc": "2026-06-01T22:00:00Z", "value": 500.0,
         "business_type": "A93", "psr_type": "B19"},
        {"ts_utc": "2026-06-01T12:00:00Z", "value": 9000.0,
         "business_type": "A93", "psr_type": "B16"},
        {"ts_utc": "2026-06-01T12:00:00Z", "value": 400.0,
         "business_type": "A93", "psr_type": "B19"}]
    _write_cache(tmp_path, "da_wind_solar", 2026, rows)
    df = load_res_hourly(tmp_path)
    night = df.loc[pd.Timestamp("2026-06-01T22:00:00Z")]
    assert night["entsoe_solar_da"] == 0.0
    assert night["entsoe_wind_da"] == 500.0


# --- A44 neighbor day-ahead prices (add-pun-neighbor-prices) ---

PUB_NS = 'xmlns="urn:iec62325.351:tc57wg16:451-3:publicationdocument:7:3"'

PRICE_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<Publication_MarketDocument {PUB_NS}>
  <TimeSeries>
    <businessType>A62</businessType>
    <Period>
      <timeInterval><start>2024-03-09T23:00Z</start><end>2024-03-10T01:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><price.amount>68.42</price.amount></Point>
      <Point><position>2</position><price.amount>61.07</price.amount></Point>
    </Period>
  </TimeSeries>
</Publication_MarketDocument>""".encode()

PRICE_15M_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<Publication_MarketDocument {PUB_NS}>
  <TimeSeries>
    <businessType>A62</businessType>
    <Period>
      <timeInterval><start>2026-05-26T22:00Z</start><end>2026-05-26T23:00Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><price.amount>10.0</price.amount></Point>
      <Point><position>2</position><price.amount>20.0</price.amount></Point>
      <Point><position>3</position><price.amount>30.0</price.amount></Point>
      <Point><position>4</position><price.amount>40.0</price.amount></Point>
    </Period>
  </TimeSeries>
</Publication_MarketDocument>""".encode()


def test_parse_publication_prices_hourly():
    from lib.fetch_entsoe import parse_publication_xml
    rows = parse_publication_xml(PRICE_XML)
    assert [(r["ts_utc"], r["value"]) for r in rows] == [
        ("2024-03-09T23:00:00Z", 68.42), ("2024-03-10T00:00:00Z", 61.07)]


def test_parse_publication_ack_is_empty():
    from lib.fetch_entsoe import parse_publication_xml
    assert parse_publication_xml(ACK_XML) == []


def test_load_price_hourly_aggregates_15m(tmp_path):
    from lib.fetch_entsoe import parse_publication_xml, load_price_hourly
    rows = parse_publication_xml(PRICE_15M_XML)
    (tmp_path / "price_fr_2026.json").write_text(json.dumps(
        {"fetched_utc": "x", "kind": "price_fr", "year": 2026, "rows": rows}))
    df = load_price_hourly(tmp_path)
    assert list(df.columns) == ["price_fr"]
    assert df["price_fr"].iloc[0] == 25.0  # mean of the 4 quarter values


def test_fetch_price_year_cached_writes_and_reuses(tmp_path):
    from lib.fetch_entsoe import fetch_price_year_cached
    calls = []

    class FakeResp:
        status_code = 200
        content = PRICE_XML
        def raise_for_status(self): pass

    def fake_fetch(url, params=None, timeout=None):
        calls.append(params)
        assert params["documentType"] == "A44"
        assert params["in_Domain"] == params["out_Domain"] == "10YFR-RTE------C"
        return FakeResp()

    p = fetch_price_year_cached("fr", 2023, tmp_path, "tok",
                                today=dt.date(2026, 7, 1), fetch=fake_fetch)
    assert p.name == "price_fr_2023.json"
    assert len(calls) >= 4  # quarterly chunks
    n = len(calls)
    p2 = fetch_price_year_cached("fr", 2023, tmp_path, "tok",
                                 today=dt.date(2026, 7, 1), fetch=fake_fetch)
    assert p2 == p and len(calls) == n  # cache hit, no new calls


# --- D+1 delivery-day completeness (fix-pun-scheduler-recovery) ---

TODAY = dt.date(2026, 7, 10)
D1 = "2026-07-11"


def _counting_fetch(calls):
    class FakeResp:
        status_code = 200
        content = ACK_XML
        def raise_for_status(self): pass

    def fake(url, params=None, timeout=None):
        calls.append(params["periodStart"])
        return FakeResp()
    return fake


def _write_partial(cache_dir, kind, upto, rows):
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    path = Path(cache_dir) / f"{kind}_2026.upto-{upto}.json"
    path.write_text(json.dumps({"kind": kind, "year": 2026, "rows": rows}))
    return path


def _hour_row(ts_utc):
    return {"ts_utc": ts_utc, "value": 1.0, "business_type": "A04", "psr_type": None}


def test_covered_local_dates_maps_utc_to_rome_calendar():
    # 22:00Z on 10 Jul (CEST, UTC+2) is local midnight of 11 Jul
    assert covered_local_dates([_hour_row("2026-07-10T22:00:00Z")]) == {"2026-07-11"}
    assert covered_local_dates([_hour_row("2026-07-10T21:00:00Z")]) == {"2026-07-10"}
    # P1D week-ahead rows already carry a local date
    assert covered_local_dates([{"date": "2026-07-11", "value": 1.0}]) == {"2026-07-11"}


def test_current_year_cache_missing_d1_is_refetched():
    """A 13:30 cache exists but lacks the D+1 delivery day (A71/A69 publish in
    the afternoon). Filename existence must not count as complete."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        _write_partial(d, "da_gen", "20260712", [_hour_row("2026-07-09T22:00:00Z")])
        calls = []
        fetch_year_cached("da_gen", 2026, d, "tok", today=TODAY,
                          fetch=_counting_fetch(calls))
        assert calls, "incomplete cache must trigger a refetch"
        # still incomplete after the retry (ack = no rows) -> retries again later
        calls2 = []
        fetch_year_cached("da_gen", 2026, d, "tok", today=TODAY,
                          fetch=_counting_fetch(calls2))
        assert calls2, "still-incomplete cache must stay retryable same day"


def test_current_year_cache_with_d1_is_complete_no_http():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        _write_partial(d, "da_gen", "20260712", [_hour_row("2026-07-10T22:00:00Z")])
        calls = []
        path = fetch_year_cached("da_gen", 2026, d, "tok", today=TODAY,
                                 fetch=_counting_fetch(calls))
        assert calls == [] and path.name == "da_gen_2026.upto-20260712.json"


def test_week_ahead_kind_not_subject_to_d1_check():
    """wa_load is not a day-ahead source: its cache stays filename-addressed
    (no refetch storm when the next ISO week is not published yet)."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        _write_partial(d, "wa_load", "20260718", [{"date": "2026-07-09", "value": 1.0}])
        calls = []
        fetch_year_cached("wa_load", 2026, d, "tok", today=TODAY,
                          fetch=_counting_fetch(calls))
        assert calls == []


def test_past_year_cache_never_rechecked():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        Path(d, "da_gen_2025.json").write_text(json.dumps(
            {"kind": "da_gen", "year": 2025, "rows": []}))
        calls = []
        fetch_year_cached("da_gen", 2025, d, "tok", today=TODAY,
                          fetch=_counting_fetch(calls))
        assert calls == []


def test_d1_completeness_reports_each_day_ahead_source(tmp_path):
    _write_partial(tmp_path, "da_load", "20260712", [_hour_row("2026-07-10T22:00:00Z")])
    _write_partial(tmp_path, "da_gen", "20260712", [_hour_row("2026-07-09T22:00:00Z")])
    assert d1_completeness(tmp_path, dt.date.fromisoformat(D1)) == {
        "da_load": True, "da_gen": False, "da_wind_solar": False}
