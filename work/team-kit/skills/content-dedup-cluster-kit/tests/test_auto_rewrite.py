#!/usr/bin/env python3
"""Tests for auto_rewrite orchestrator."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import auto_rewrite as ar


def test_load_config_defaults():
    cfg = ar.load_config("pvo")
    assert cfg["threshold"] == 0.15
    assert cfg["max_iter"] == 4
    assert cfg["ngram"] == 4
    assert cfg["anchor_priority"][0] == "luce"


def test_fornitore_dir_resolves():
    d = ar.fornitore_builds_dir("iren")
    assert d.as_posix().endswith("pag-verticali-offerte/fornitori-vert/iren/builds")


def test_axis_pages_discovers_intro_and_testo():
    pages = ar.axis_pages("iren")
    assert "luce" in pages
    intro, testo = pages["luce"]
    assert intro.name == "codice_intro.html"
    assert testo.name == "codice_testo.html"


def test_pick_anchor_uses_priority_order():
    cfg = ar.load_config("pvo")
    axes = ["prezzo-variabile", "gas", "luce"]   # unordered
    assert ar.pick_anchor(axes, cfg["anchor_priority"]) == "luce"


def test_page_similarity_identical_is_one():
    pages = ar.axis_pages("iren")
    luce = pages["luce"]
    sim = ar.page_similarity(luce, luce, ngram=4)
    assert sim > 0.99


import json
import shutil


def _reset_tmp():
    tmp = ar.tmp_dir()
    if tmp.exists():
        shutil.rmtree(tmp)


def test_prepare_creates_task_with_nodes_and_anchor_ref():
    _reset_tmp()
    task = ar.prepare("iren")
    assert task["fornitore"] == "iren"
    assert task["target_page"] in ("gas", "prezzo-fisso", "prezzo-variabile")
    assert task["target_page"] != "luce"        # anchor never targeted
    assert isinstance(task["nodes"], dict) and task["nodes"]
    assert task["anchor_reference_text"].strip()
    assert isinstance(task["forbidden_ngrams"], list)
    assert json.loads(ar.task_path().read_text(encoding="utf-8"))["target_page"] == task["target_page"]
    _reset_tmp()


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
