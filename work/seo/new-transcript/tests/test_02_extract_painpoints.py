"""Test 02_extract_painpoints.py schema + parsing."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step02", SCRIPTS / "02_extract_painpoints.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSchema:
    def test_painpoint_extraction_schema_valid(self):
        mod = _load_module()
        data = {
            "main_topic": "Disdetta contratto",
            "painpoints": [
                {"text": "Cliente non riesce a disdire online",
                 "category": "service",
                 "evidence_span": "non riesco a disdire"}
            ],
            "questions_asked": ["come si disdice?"],
            "blockers": ["modulo online non funziona"],
            "info_missing": ["procedura disdetta non chiara sulla pagina"],
        }
        parsed = mod.PainpointExtraction.model_validate(data)
        assert parsed.main_topic == "Disdetta contratto"
        assert len(parsed.painpoints) == 1

    def test_painpoint_category_valid(self):
        mod = _load_module()
        for cat in ("billing", "technical", "contract", "info", "service", "other"):
            data = {
                "main_topic": "x", "painpoints": [{"text": "t", "category": cat, "evidence_span": "e"}],
                "questions_asked": [], "blockers": [], "info_missing": [],
            }
            mod.PainpointExtraction.model_validate(data)

    def test_painpoint_empty_lists_ok(self):
        mod = _load_module()
        data = {"main_topic": "Chiamata banale",
                "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []}
        parsed = mod.PainpointExtraction.model_validate(data)
        assert parsed.painpoints == []

    def test_main_topic_required(self):
        mod = _load_module()
        with pytest.raises(Exception):
            mod.PainpointExtraction.model_validate({"painpoints": [], "questions_asked": [],
                                                     "blockers": [], "info_missing": []})


class TestPromptBuilder:
    def test_prompt_includes_transcript(self):
        mod = _load_module()
        transcript = "Cliente vuole disdire."
        manifest_row = {"row_id": "abc", "esito": "no_convert", "fornitore": "enel",
                         "client_need_llm": "Cancellation",
                         "sale_failure_reason_llm": "Lack of Information"}
        prompt = mod.build_extraction_prompt(transcript, manifest_row)
        assert transcript in prompt
        assert "enel" in prompt or "Enel" in prompt
        assert "no_convert" in prompt or "non converti" in prompt.lower()


class TestSkipExisting:
    def test_skip_if_output_exists(self, tmp_path):
        mod = _load_module()
        out_path = tmp_path / "abc.json"
        out_path.write_text('{"foo": 1}')
        assert mod.should_skip(out_path) is True

    def test_no_skip_if_missing(self, tmp_path):
        mod = _load_module()
        assert mod.should_skip(tmp_path / "missing.json") is False


class TestTruncateTranscript:
    def test_short_unchanged(self):
        mod = _load_module()
        assert mod.truncate_transcript("hello", max_chars=100) == "hello"

    def test_long_truncated(self):
        mod = _load_module()
        text = "A" * 1000 + "B" * 1000
        out = mod.truncate_transcript(text, max_chars=100)
        assert len(out) < len(text)
        assert "[...truncated...]" in out
        assert out.startswith("A")  # head preserved
        assert out.endswith("B")    # tail preserved
