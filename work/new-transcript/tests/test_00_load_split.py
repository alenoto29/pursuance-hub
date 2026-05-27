"""Test 00_load_split.py."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    spec = importlib.util.spec_from_file_location("step00", SCRIPTS / "00_load_split.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(mod)
    return mod


def test_load_split_on_sample(tmp_path, sample_csv, monkeypatch):
    """Run script on sample, verify manifest counts + raw transcripts written."""
    output_manifest = tmp_path / "00_split.json"
    output_raw = tmp_path / "00_raw_transcripts"

    mod = _load_module()
    mod.run(csv_path=sample_csv, manifest_out=output_manifest, raw_dir=output_raw)

    manifest = json.loads(output_manifest.read_text())
    assert len(manifest) == 30
    assert sum(1 for r in manifest if r["esito"] == "convert") == 15
    assert sum(1 for r in manifest if r["esito"] == "no_convert") == 15

    # row_id unici
    assert len({r["row_id"] for r in manifest}) == 30

    # raw transcripts scritti
    written = list(output_raw.glob("*.txt"))
    assert len(written) == 30

    # ogni file ha contenuto non vuoto
    for f in written:
        assert f.read_text().strip(), f"empty file: {f.name}"
