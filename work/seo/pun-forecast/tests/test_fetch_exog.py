import datetime as dt
import io
import json
import zipfile
from pathlib import Path

import pandas as pd

from lib.fetch_gas import parse_gas_xml, gas_daily_from_zips, gas_value_for_origin
from lib.fetch_meteo import load_training_meteo, VARIABLES, MAX_LEAD

GAS_XML = b"""<?xml version="1.0" encoding="utf-8"?>
<NewDataSet>
  <negoziazione_continua>
    <DataSessione>20250110</DataSessione>
    <NomeProdotto>MGP-2025-01-11</NomeProdotto>
    <PrezzoMedio>48.713</PrezzoMedio>
    <Volumi>1000</Volumi>
  </negoziazione_continua>
  <negoziazione_continua>
    <DataSessione>20250110</DataSessione>
    <NomeProdotto>MGP-2025-01-13</NomeProdotto>
    <PrezzoMedio>49.5</PrezzoMedio>
  </negoziazione_continua>
  <negoziazione_continua>
    <DataSessione>20250110</DataSessione>
    <NomeProdotto>MGP-2025-01-12</NomeProdotto>
  </negoziazione_continua>
  <negoziazione_continua>
    <DataSessione>20250110</DataSessione>
    <NomeProdotto>WE-2025-02</NomeProdotto>
    <PrezzoMedio>50.0</PrezzoMedio>
  </negoziazione_continua>
</NewDataSet>"""


def test_gas_parser_dot_decimals_skips_tradeless_and_non_mgp():
    rows = parse_gas_xml(GAS_XML)
    assert len(rows) == 2  # tradeless MGP-2025-01-12 and WE-* excluded
    assert {r["delivery"] for r in rows} == {"2025-01-11", "2025-01-13"}
    assert rows[0]["price"] == 48.713  # dot decimal, NOT thousands separator


def test_gas_daily_picks_nearest_day_ahead(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("20250110MGPGASSintesiScambio.xml", GAS_XML)
    (tmp_path / "MGPGAS_2025.zip").write_bytes(buf.getvalue())
    daily = gas_daily_from_zips(tmp_path)
    assert len(daily) == 1
    assert daily["session"].iloc[0] == "2025-01-10"
    assert daily["delivery"].iloc[0] == "2025-01-11"  # nearest >= session wins
    assert daily["price"].iloc[0] == 48.713


def gas_df(sessions):
    return pd.DataFrame([{"session": s, "delivery": s, "price": p} for s, p in sessions])


def test_gas_lag_rule_normal_and_stale():
    df = gas_df([("2026-06-06", 40.0), ("2026-06-08", 42.0)])
    origin = dt.date(2026, 6, 10)
    price, session, warned = gas_value_for_origin(df, origin, min_lag_days=2)
    assert (price, session, warned) == (42.0, "2026-06-08", False)  # exactly t-2

    df_stale = gas_df([("2026-06-05", 41.0)])
    price, session, warned = gas_value_for_origin(df_stale, origin, min_lag_days=2)
    assert (price, session) == (41.0, "2026-06-05")
    assert warned is True  # staler than t-2: degrade with warning

    price, session, warned = gas_value_for_origin(gas_df([]), origin)
    assert price is None and warned is True


def make_prev_json(meteo_dir, city, year, times, null_vars=()):
    hourly = {"time": times}
    for v in VARIABLES:
        for n in range(1, MAX_LEAD + 1):
            col = f"{v}_previous_day{n}"
            hourly[col] = [None if v in null_vars else 10.0 + n] * len(times)
    Path(meteo_dir).mkdir(parents=True, exist_ok=True)
    (Path(meteo_dir) / f"prev_{city}_{year}.json").write_text(json.dumps({"hourly": hourly}))


def test_meteo_gaps_load_as_nan(tmp_path):
    times = ["2024-01-10T00:00", "2024-01-10T01:00"]  # inside the known archive gap
    make_prev_json(tmp_path, "milano", 2024, times,
                   null_vars=("wind_speed_10m", "shortwave_radiation"))
    df = load_training_meteo(tmp_path)
    assert len(df) == 2
    assert df["temperature_2m_prev_day7_milano"].notna().all()
    assert df["wind_speed_10m_prev_day1_milano"].isna().all()
    assert df["shortwave_radiation_prev_day7_milano"].isna().all()


def test_orchestrator_warn_skip(tmp_path, monkeypatch, capsys):
    import importlib
    mod = importlib.import_module("01_fetch_exog") if False else None
    # 01_fetch_exog is a script with a numeric prefix; load it via importlib
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fetch_exog", Path(__file__).parent.parent / "01_fetch_exog.py")
    fe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fe)

    def boom(*a, **kw):
        raise RuntimeError("network down")

    monkeypatch.setattr(fe, "fetch_history", boom)
    monkeypatch.setattr(fe, "fetch_previous_runs_year", boom)
    monkeypatch.setattr(fe, "fetch_production_forecast", boom)
    monkeypatch.setattr(fe, "fetch_year_cached", boom)
    monkeypatch.setattr(fe, "gas_daily_from_zips",
                        lambda *_: pd.DataFrame(columns=["session", "delivery", "price"]))
    fe.main()  # must not raise, even with every source (ENTSO-E included) down
    out = capsys.readouterr().out
    assert "WARN" in out and "DONE with" in out


# Supersedes test_no_entsoe_anywhere (v2 guard): since add-pun-entsoe-exog the
# integration is allowed, but API access stays isolated in lib/fetch_entsoe.py.
def test_entsoe_api_isolated_in_fetch_module():
    root = Path(__file__).parent.parent
    sources = list(root.glob("*.py")) + list((root / "lib").glob("*.py"))
    for src in sources:
        if src.name == "fetch_entsoe.py":
            continue
        text = src.read_text()
        assert "web-api.tp.entsoe.eu" not in text, f"ENTSO-E URL outside fetch module: {src}"
        assert "securityToken" not in text, f"ENTSO-E token handling outside fetch module: {src}"
