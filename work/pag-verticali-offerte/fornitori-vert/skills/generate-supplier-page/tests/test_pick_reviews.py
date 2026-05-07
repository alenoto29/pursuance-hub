"""Test P3 pick_reviews.py — filter multi-sheet xlsx by fornitore, balance per platform."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
FIXTURES = Path(__file__).parent / "fixtures"
SCRIPT = ROOT / "scripts" / "pick_reviews.py"


def test_pick_a2a_reviews(tmp_path):
    out = tmp_path / "reviews.json"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--source", str(FIXTURES / "mock_reviews.xlsx"),
        "--fornitore", "a2a",
        "--max", "10",
        "--out", str(out),
    ], capture_output=True, text=True)
    assert r.returncode == 0, f"stderr: {r.stderr}"
    data = json.loads(out.read_text())
    assert data["fornitore"] == "a2a"
    assert 5 <= len(data["reviews"]) <= 10, f"got {len(data['reviews'])}"
    # No enel leak
    for rev in data["reviews"]:
        assert rev["fornitore"] == "a2a"
        assert rev["verbatim"]
        assert rev["platform"] in {"reddit", "youtube", "x", "facebook"}


def test_pick_enel_reviews(tmp_path):
    out = tmp_path / "reviews.json"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--source", str(FIXTURES / "mock_reviews.xlsx"),
        "--fornitore", "enel",
        "--max", "10",
        "--out", str(out),
    ], capture_output=True, text=True)
    assert r.returncode == 0, f"stderr: {r.stderr}"
    data = json.loads(out.read_text())
    assert data["fornitore"] == "enel"
    assert len(data["reviews"]) == 2  # only 2 in fixture
    for rev in data["reviews"]:
        assert rev["fornitore"] == "enel"


def test_platform_diversity(tmp_path):
    """A2A fixture has 5 reddit + 3 youtube + 2 x + 2 facebook = 12 → max 10 should pull from each."""
    out = tmp_path / "reviews.json"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--source", str(FIXTURES / "mock_reviews.xlsx"),
        "--fornitore", "a2a",
        "--max", "10",
        "--out", str(out),
    ], capture_output=True, text=True)
    assert r.returncode == 0
    data = json.loads(out.read_text())
    platforms = {rev["platform"] for rev in data["reviews"]}
    assert len(platforms) >= 3, f"expected ≥3 platforms, got {platforms}"


def test_skip_blank_rows(tmp_path):
    """Trailing blank rows in fixture must be skipped."""
    out = tmp_path / "reviews.json"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--source", str(FIXTURES / "mock_reviews.xlsx"),
        "--fornitore", "a2a",
        "--max", "20",
        "--out", str(out),
    ], capture_output=True, text=True)
    assert r.returncode == 0
    data = json.loads(out.read_text())
    assert data["total"] == 12  # 12 valid A2A rows in fixture
    for rev in data["reviews"]:
        assert rev["verbatim"] is not None and rev["verbatim"].strip()


def test_unknown_fornitore(tmp_path):
    """Unknown fornitore = empty result, not crash."""
    out = tmp_path / "reviews.json"
    r = subprocess.run([
        "python3", str(SCRIPT),
        "--source", str(FIXTURES / "mock_reviews.xlsx"),
        "--fornitore", "nonexistent",
        "--max", "10",
        "--out", str(out),
    ], capture_output=True, text=True)
    assert r.returncode == 0
    data = json.loads(out.read_text())
    assert data["total"] == 0
    assert data["reviews"] == []
