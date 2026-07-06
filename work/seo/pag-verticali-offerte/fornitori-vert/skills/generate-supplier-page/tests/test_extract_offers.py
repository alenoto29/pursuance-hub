import json
import subprocess
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def test_extract_offers_a2a_luce(tmp_path):
    out_file = tmp_path / "offerte.json"
    result = subprocess.run([
        "python3", "scripts/extract_offers.py",
        "--source", str(FIXTURES / "mock_price_history.html"),
        "--fornitore", "a2a",
        "--snap-date", "2026-05-04",
        "--out", str(out_file),
    ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
    assert result.returncode == 0, result.stderr

    data = json.loads(out_file.read_text())
    assert data["fornitore"] == "a2a"
    assert data["snap_date"] == "2026-05-04"
    # Dedup: 4 offerte but 1 dup -> 3 unique
    assert len(data["offerte"]) == 3
    nomi = [o["nome"] for o in data["offerte"]]
    assert "A2A BONUS 10 LUCE" in nomi
    assert "A2A SMART CASA" in nomi
    assert "A2A CASA SICURA GAS" in nomi
    # Check dedup count
    assert nomi.count("A2A SMART CASA") == 1
    # Check fields
    luce_var = next(o for o in data["offerte"] if o["nome"] == "A2A BONUS 10 LUCE")
    assert luce_var["commodity"] == "luce"
    assert luce_var["tipo"] == "variabile"
    assert luce_var["F1"] == "0.02500"
    assert luce_var["CCV"] == "114.00000"


def test_extract_offers_variable_columns(tmp_path):
    """Real ARERA file has rows with 6 cells (mono-fascia: date+F1+CCV+scadenza+durata+cod, no F2/F3).
    Parser must build column index from <th> labels, not assume fixed 8-cell shape."""
    fixture = tmp_path / "mock_6col.html"
    fixture.write_text("""<!DOCTYPE html><html><body>
<div class="offer-card" data-cat="G_MLIBERO" data-tipo="fissa" data-supplier="a2aenergiaspa">
  <div class="offer-meta"><span class="offer-name">A2A CLICK GAS</span></div>
  <table>
    <tr><th>Data snap</th><th>F1</th><th>CCV</th><th>Scadenza</th><th>Durata</th><th>COD</th></tr>
    <tr><td class="date-col">2026-05-04</td><td>0.47000</td><td>108.00000</td><td>05/05/2026</td><td>12</td><td>000294GSFML01XX</td></tr>
  </table>
</div>
</body></html>""")
    out_file = tmp_path / "out.json"
    result = subprocess.run([
        "python3", "scripts/extract_offers.py",
        "--source", str(fixture),
        "--fornitore", "a2a",
        "--snap-date", "2026-05-04",
        "--out", str(out_file),
    ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
    assert result.returncode == 0, result.stderr
    data = json.loads(out_file.read_text())
    assert len(data["offerte"]) == 1
    o = data["offerte"][0]
    assert o["F1"] == "0.47000"
    assert o["F2"] == "—"
    assert o["F3"] == "—"
    assert o["CCV"] == "108.00000"
    assert o["scadenza"] == "05/05/2026"
    assert o["durata_mesi"] == "12"
    assert o["cod_offerta"] == "000294GSFML01XX"
    assert o["commodity"] == "gas"
    assert o["tipo"] == "fisso"
