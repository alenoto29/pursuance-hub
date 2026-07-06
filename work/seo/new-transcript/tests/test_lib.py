"""Test _lib.py utilities."""
import json
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from _lib import parse_fornitore_from_url, make_row_id, atomic_write_text, FORNITORE_DISPLAY_NAMES


class TestParseFornitore:
    def test_papernest_numero_verde(self):
        url = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/numero-verde-contatti-assistenza/"
        assert parse_fornitore_from_url(url) == "enel"

    def test_papernest_distributori(self):
        url = "https://www.papernest.it/luce-gas/distributori/e-distribuzione/numero-verde-contatti-assistenza/"
        assert parse_fornitore_from_url(url) == "e-distribuzione"

    def test_energia_luce_subdomain(self):
        url = "https://energia-luce.it/edison/contatti/area-clienti/"
        assert parse_fornitore_from_url(url) == "edison"

    def test_prontobolletta(self):
        url = "https://www.prontobolletta.it/italgas/contatti/"
        assert parse_fornitore_from_url(url) == "italgas"

    def test_prontobolletta_facile_energy(self):
        url = "https://www.prontobolletta.it/facile-energy/numero-verde/"
        assert parse_fornitore_from_url(url) == "facile-energy"

    def test_unknown_returns_unknown(self):
        assert parse_fornitore_from_url("https://example.com/random/") == "unknown"

    def test_empty_url(self):
        assert parse_fornitore_from_url("") == "unknown"

    def test_papernest_business_path(self):
        url = "https://www.papernest.it/luce-gas/business/iberdrola/numero-verde-contatti-assistenza/"
        assert parse_fornitore_from_url(url) == "iberdrola"

    def test_prontobolletta_contatti_suffix_stripped(self):
        url = "https://www.prontobolletta.it/enel-energia-contatti/"
        assert parse_fornitore_from_url(url) == "enel-energia"

    def test_junk_contatti_slug_returns_unknown(self):
        url = "https://www.prontobolletta.it/contatti/?k=g"
        assert parse_fornitore_from_url(url) == "unknown"


class TestRowId:
    def test_stable_hash(self):
        a = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        b = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        assert a == b

    def test_different_inputs(self):
        a = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        b = make_row_id("Pronto, buongiorno", "https://www.papernest.it/bar/")
        assert a != b

    def test_length(self):
        rid = make_row_id("transcript content here", "https://example.com/")
        assert len(rid) == 12
        assert rid.isalnum()


class TestAtomicWrite:
    def test_write_creates_file(self, tmp_path: Path):
        target = tmp_path / "out.txt"
        atomic_write_text(target, "hello world")
        assert target.read_text() == "hello world"

    def test_no_partial_on_error(self, tmp_path: Path, monkeypatch):
        import os as _os
        target = tmp_path / "out.txt"
        monkeypatch.setattr(_os, "replace", lambda *a, **kw: (_ for _ in ()).throw(OSError("simulated")))
        with pytest.raises(OSError):
            atomic_write_text(target, "content")
        assert not target.exists()
        # nessun .tmp_* file deve restare in tmp_path
        leftover = list(tmp_path.glob(".tmp_*"))
        assert leftover == [], f"tmp file leaked: {leftover}"


class TestFornitoreDisplay:
    def test_display_names_present(self):
        assert "enel" in FORNITORE_DISPLAY_NAMES
        assert FORNITORE_DISPLAY_NAMES["enel"] == "Enel"

    def test_display_unknown(self):
        assert FORNITORE_DISPLAY_NAMES.get("nonexistent", "unknown").lower() == "unknown"
