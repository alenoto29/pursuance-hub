#!/usr/bin/env python3
"""smoke_e2e.py — end-to-end deterministico del solo stage CSV (no rete).
Costruisce un run-dir temporaneo con enriched.json fisso, lancia 02_write_csv.py,
verifica che il CSV esca e abbia le righe attese.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"

enriched = [
    {"author_name": "Mario Rossi", "publisher": "corriere.it",
     "email": "m.rossi@rcs.it", "email_source_url": "https://corriere.it/autori/mario-rossi",
     "article_url": "https://corriere.it/a1", "note": ""},
    {"author_name": "Lucia Bianchi", "publisher": "money.it",
     "email": "not_found", "email_source_url": "",
     "article_url": "https://money.it/b1", "note": "freelance"},
]

with tempfile.TemporaryDirectory() as d:
    run = Path(d)
    (run / ".tmp").mkdir()
    (run / ".tmp" / "enriched.json").write_text(json.dumps(enriched))
    r = subprocess.run(
        [sys.executable, str(TOOLS / "02_write_csv.py"), "--run-dir", str(run),
         "--topic", "Bollette", "--angle", "caro 2025", "--market", "IT", "--date", "2026-06-08"],
        capture_output=True, text=True)
    assert r.returncode == 0, f"write_csv failed: {r.stderr}\n{r.stdout}"
    csvs = list((run / "OUTPUT").glob("*.csv"))
    assert len(csvs) == 1, f"expected 1 csv, got {csvs}"
    content = csvs[0].read_text()
    assert "Mario Rossi" in content and "m.rossi@rcs.it" in content
    assert "Lucia Bianchi" in content and "not_found" in content
    assert csvs[0].name == "journalists_IT_bollette_2026-06-08.csv"
    print("smoke_e2e PASS")
