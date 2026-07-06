"""Test 02b_extract_call_briefs_minimax.py schema + prompt helpers."""
import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(
        "step02b", SCRIPTS / "02b_extract_call_briefs_minimax.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_call_brief_schema_valid():
    mod = _load_module()
    data = {
        "primary_call_reason": "Il cliente chiama per capire come fare una voltura.",
        "primary_call_reason_evidence": "volevo fare una voltura",
        "conversation_stop_reason": "La chiamata non prosegue per mancanza del codice POD.",
        "conversation_stop_reason_evidence": "non ho il codice POD",
        "quick_summary": "Il cliente chiede una voltura. L'operatore richiede dati mancanti.",
        "confidence": "high",
    }
    parsed = mod.CallBrief.model_validate(data)
    assert parsed.primary_call_reason.startswith("Il cliente")
    assert parsed.confidence == "high"


def test_confidence_required_enum():
    mod = _load_module()
    data = {
        "primary_call_reason": "x",
        "primary_call_reason_evidence": "e",
        "conversation_stop_reason": "y",
        "conversation_stop_reason_evidence": "e",
        "quick_summary": "z",
        "confidence": "certain",
    }
    with pytest.raises(Exception):
        mod.CallBrief.model_validate(data)


def test_coerce_call_brief_fills_missing_values():
    mod = _load_module()
    out = mod.coerce_call_brief({"confidence": "CERTAIN"})
    assert out["confidence"] == "low"
    assert out["primary_call_reason"] == "Non determinabile dal transcript"


def test_transcript_window_keeps_start_and_end():
    mod = _load_module()
    text = "A" * 1000 + "B" * 1000
    out = mod.transcript_window(text, max_chars=100)
    assert len(out) < len(text)
    assert out.startswith("A")
    assert out.endswith("B")
    assert "middle omitted" in out


def test_prompt_separates_reason_from_stop():
    mod = _load_module()
    prompt = mod.build_call_brief_prompt(
        "Cliente: vorrei cambiare fornitore.\nOperatore: serve il POD.",
        {
            "row_id": "a",
            "esito": "no_convert",
            "fornitore": "enel",
            "client_need_llm": "Switch",
            "sale_failure_reason_llm": "Lack of Information",
        },
        {"main_topic": "Cambio fornitore", "blockers": ["POD mancante"]},
    )
    assert "primary_call_reason" in prompt
    assert "conversation_stop_reason" in prompt
    assert "Distingui" in prompt
