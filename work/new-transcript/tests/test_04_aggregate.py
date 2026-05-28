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
