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


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
