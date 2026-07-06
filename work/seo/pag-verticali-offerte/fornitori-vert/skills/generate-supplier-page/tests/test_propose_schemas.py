"""Test P4 propose_schemas.py — generate 2 JSON-LD variants per axis."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "propose_schemas.py"

MASTER_FIXTURE = {
    "a2a": {
        "slug": "a2a",
        "nome_legale": "A2A Energia S.p.A.",
        "nome_brand": "A2A",
        "sede": "Milano",
        "sito_web": "https://www.a2aenergia.eu",
        "url_offerte_ufficiale": "https://www.a2aenergia.eu/casa/offerte",
        "url_papernest_brand_hub": "/luce-gas/fornitori-energia-elettrica/a2a/",
        "partner_papernest": False,
    }
}

ENTITIES_FIXTURE = {
    "entities_per_axis": {
        "luce": ["A2A Energia", "PUN GME", "ARERA", "PLACET"],
        "gas": ["A2A Calore"],
        "prezzo-fisso": [],
        "prezzo-variabile": [],
    }
}


def _run(tmp_path, axis):
    master = tmp_path / "master.json"
    master.write_text(json.dumps(MASTER_FIXTURE))
    entities = tmp_path / "entities.json"
    entities.write_text(json.dumps(ENTITIES_FIXTURE))
    out_dir = tmp_path / "schemas"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--fornitore", "a2a",
        "--axis", axis,
        "--master", str(master),
        "--entities", str(entities),
        "--out-dir", str(out_dir),
    ], capture_output=True, text=True)
    return r, out_dir


def test_propose_2_variants_luce(tmp_path):
    r, out_dir = _run(tmp_path, "luce")
    assert r.returncode == 0, f"stderr: {r.stderr}"
    a = out_dir / "luce_option_A.json"
    b = out_dir / "luce_option_B.json"
    assert a.exists() and b.exists()
    da = json.loads(a.read_text())
    db = json.loads(b.read_text())
    assert da["@context"] == "https://schema.org"
    assert "@graph" in da and "@graph" in db
    assert len(da["@graph"]) > len(db["@graph"]), "Variant A entity-rich should have more nodes"
    assert da["_meta"]["variant"] == "A"
    assert db["_meta"]["variant"] == "B"


def test_url_pattern(tmp_path):
    r, out_dir = _run(tmp_path, "luce")
    assert r.returncode == 0
    da = json.loads((out_dir / "luce_option_A.json").read_text())
    webpage = next((n for n in da["@graph"] if n.get("@type") == "WebPage"), None)
    assert webpage is not None
    assert "/a2a/offerte/luce/" in webpage["url"]


def test_organization_node_present(tmp_path):
    r, out_dir = _run(tmp_path, "luce")
    assert r.returncode == 0
    for v in ("A", "B"):
        d = json.loads((out_dir / f"luce_option_{v}.json").read_text())
        org = next((n for n in d["@graph"] if n.get("@type") == "Organization"), None)
        assert org is not None
        assert org["name"] == "A2A Energia S.p.A."
        assert org["url"] == "https://www.a2aenergia.eu"


def test_entities_carried_to_meta(tmp_path):
    r, out_dir = _run(tmp_path, "luce")
    assert r.returncode == 0
    da = json.loads((out_dir / "luce_option_A.json").read_text())
    db = json.loads((out_dir / "luce_option_B.json").read_text())
    assert "A2A Energia" in da["_meta"]["entities_used"]
    # variant B truncates to 3
    assert len(db["_meta"]["entities_used"]) <= 3


def test_axis_prezzo_fisso(tmp_path):
    r, out_dir = _run(tmp_path, "prezzo-fisso")
    assert r.returncode == 0, f"stderr: {r.stderr}"
    a = out_dir / "prezzo-fisso_option_A.json"
    assert a.exists()
    da = json.loads(a.read_text())
    webpage = next((n for n in da["@graph"] if n.get("@type") == "WebPage"), None)
    assert "/a2a/offerte/prezzo-fisso/" in webpage["url"]
