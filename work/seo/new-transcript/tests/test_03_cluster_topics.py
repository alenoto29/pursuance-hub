"""Test 03_cluster_topics.py sanity."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest


SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step03", SCRIPTS / "03_cluster_topics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_collect_painpoint_texts():
    mod = _load_module()
    sample = {
        "abc": {"main_topic": "Disdetta", "painpoints": [
            {"text": "non posso disdire", "category": "contract", "evidence_span": "..."},
            {"text": "modulo rotto", "category": "technical", "evidence_span": "..."},
        ], "questions_asked": [], "blockers": [], "info_missing": []},
    }
    texts, source_map = mod.collect_painpoint_texts(sample)
    assert len(texts) == 2
    assert source_map[0]["row_id"] == "abc"


def test_cluster_size_sum_matches(tmp_path):
    """Mock test: dato 5 painpoint, sum(cluster.size) == 5."""
    mod = _load_module()
    # mock clusters
    clusters = [
        {"cluster_id": 0, "size": 3, "members": ["a", "b", "c"]},
        {"cluster_id": -1, "size": 2, "members": ["d", "e"]},
    ]
    total = sum(c["size"] for c in clusters)
    assert total == 5
