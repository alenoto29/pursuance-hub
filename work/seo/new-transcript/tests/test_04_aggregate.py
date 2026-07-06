"""Test 04_aggregate.py pivot integrity."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step04", SCRIPTS / "04_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_pivot_topic_x_esito_integrity():
    mod = _load_module()
    # mock minimo
    manifest = [
        {"row_id": "a", "esito": "convert", "fornitore": "enel",
         "client_need_llm": "Switch", "sale_failure_reason_llm": "None (sale)", "url": "x"},
        {"row_id": "b", "esito": "no_convert", "fornitore": "enel",
         "client_need_llm": "Cancellation", "sale_failure_reason_llm": "Lack of Information", "url": "y"},
    ]
    topics = {
        "clusters": [
            {"cluster_id": 0, "label": "Topic A", "size": 2, "category": "contract",
             "members_row_ids": ["a", "b"], "examples": []},
        ],
        "source_map": [
            {"row_id": "a", "text": "txt1", "kind": "painpoint", "category": "contract"},
            {"row_id": "b", "text": "txt2", "kind": "painpoint", "category": "contract"},
        ],
    }
    painpoints = {
        "a": {"main_topic": "x", "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []},
        "b": {"main_topic": "y", "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []},
    }
    result = mod.build_pivots(manifest, topics, painpoints)
    pivot = result["pivot_topic_x_esito"]
    assert "Topic A" in pivot
    assert pivot["Topic A"]["convert"] + pivot["Topic A"]["no_convert"] == 2


def test_meta_counts():
    mod = _load_module()
    manifest = [{"row_id": "a", "esito": "convert", "fornitore": "enel",
                  "client_need_llm": "", "sale_failure_reason_llm": "", "url": ""}]
    topics = {"clusters": [], "source_map": []}
    painpoints = {}
    result = mod.build_pivots(manifest, topics, painpoints)
    assert result["meta"]["total_transcripts"] == 1
    assert result["meta"]["total_convert"] == 1


def test_content_opportunities_preserve_call_needs():
    mod = _load_module()
    manifest = [
        {"row_id": "a", "esito": "no_convert", "fornitore": "enel",
         "client_need_llm": "Information", "sale_failure_reason_llm": "Lack of Information",
         "url": "https://example.com/enel/numero-verde/"},
    ]
    topics = {
        "clusters": [
            {"cluster_id": 0, "label": "Costi voltura poco chiari",
             "members": [{"kind": "painpoint", "row_id": "a", "text": "Cliente non capisce il costo voltura",
                           "category": "billing", "evidence_span": "quanto costa la voltura?"}]}
        ]
    }
    painpoints = {
        "a": {
            "main_topic": "Richiesta costo voltura",
            "painpoints": [],
            "questions_asked": ["Quanto costa la voltura?"],
            "blockers": ["Costo non chiaro prima della chiamata"],
            "info_missing": ["Costo voltura e documenti richiesti"],
        }
    }

    result = mod.build_pivots(manifest, topics, painpoints)
    opportunity = result["content_opportunities"][0]
    assert opportunity["url"] == "https://example.com/enel/numero-verde/"
    assert opportunity["content_item_count"] == 3
    assert opportunity["lack_information"] == 1
    assert {item["type"] for item in opportunity["items"]} == {"info_missing", "question", "blocker"}

    row_content = result["row_content_index"]["a"]
    assert row_content["main_topic"] == "Richiesta costo voltura"
    assert row_content["questions_asked"] == ["Quanto costa la voltura?"]
    assert row_content["info_missing"] == ["Costo voltura e documenti richiesti"]


def test_call_briefs_are_embedded_by_row_id():
    mod = _load_module()
    manifest = [{"row_id": "a", "esito": "no_convert", "fornitore": "enel",
                 "client_need_llm": "Switch", "sale_failure_reason_llm": "Need Time", "url": "x"}]
    topics = {"clusters": [], "source_map": []}
    painpoints = {}
    call_briefs = {
        "a": {
            "primary_call_reason": "Il cliente chiama per cambiare fornitore.",
            "primary_call_reason_evidence": "vorrei cambiare fornitore",
            "conversation_stop_reason": "Il cliente prende tempo prima di firmare.",
            "conversation_stop_reason_evidence": "ci penso un attimo",
            "quick_summary": "La chiamata riguarda uno switch, ma non arriva alla firma.",
            "confidence": "medium",
        }
    }

    result = mod.build_pivots(manifest, topics, painpoints, call_briefs)
    assert result["meta"]["total_call_briefs"] == 1
    assert result["call_brief_index"]["a"]["conversation_stop_reason"].startswith("Il cliente")
