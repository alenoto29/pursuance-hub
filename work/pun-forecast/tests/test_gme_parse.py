from pathlib import Path
from lib.gme_parse import parse_mgp_xml

FIXTURE = Path(__file__).parent / "fixtures" / "sample_mgp.xml"


def test_parse_returns_hourly_pun_rows():
    rows = parse_mgp_xml(FIXTURE.read_bytes())
    assert len(rows) == 3
    assert rows[0] == {"date": "2024-01-01", "hour": 1, "pun": 78.45}
    assert rows[1]["pun"] == 81.55
    assert rows[2] == {"date": "2024-01-02", "hour": 1, "pun": 100.00}


def test_parse_handles_pun_index_element():
    xml = b"""<NewDataSet><Prezzi><Data>20250101</Data><Ora>1</Ora>
              <PUNINDEX>90,10</PUNINDEX></Prezzi></NewDataSet>"""
    rows = parse_mgp_xml(xml)
    assert rows[0]["pun"] == 90.10


def test_parse_skips_rows_without_pun():
    xml = b"""<NewDataSet><Prezzi><Data>20240101</Data><Ora>1</Ora>
              <NORD>80,00</NORD></Prezzi></NewDataSet>"""
    assert parse_mgp_xml(xml) == []


def test_parse_skips_rows_missing_data_or_ora():
    xml = b"""<NewDataSet>
      <Prezzi><Ora>1</Ora><PUN>80,00</PUN></Prezzi>
      <Prezzi><Data>20240101</Data><PUN>80,00</PUN></Prezzi>
      <Prezzi><Data>20240101</Data><Ora>1</Ora><PUN>80,00</PUN></Prezzi>
    </NewDataSet>"""
    rows = parse_mgp_xml(xml)
    assert len(rows) == 1
    assert rows[0]["date"] == "2024-01-01"
