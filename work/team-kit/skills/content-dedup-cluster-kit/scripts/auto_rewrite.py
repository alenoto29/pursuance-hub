#!/usr/bin/env python3
"""Auto-rewrite orchestrator (agent-in-the-loop) for content-dedup-cluster-kit.

The host agent (Claude/GPT/Gemini) is the rewrite engine. This script is the
deterministic referee: it scores similarity, extracts/reinserts prose nodes,
validates protected tokens, manages the loop state, backs up originals, and
writes the report. It never calls an LLM.

Loop (driven by SKILL.md):
    auto_rewrite.py prepare --fornitore X  -> .tmp/rewrite_task.json
    [agent writes .tmp/rewrite_response.json]
    auto_rewrite.py apply   --fornitore X  -> stdout JSON {target_reached,...}
repeat until target_reached or iteration == max_iter for every non-anchor page.
"""
from __future__ import annotations

from pathlib import Path

import yaml

THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
FORNITORI_VERT = Path("work/pag-verticali-offerte/fornitori-vert")


def _repo_root() -> Path:
    """Walk up until we find the repo root (contains 'work/pag-verticali-offerte')."""
    for parent in THIS.parents:
        if (parent / "work" / "pag-verticali-offerte").exists():
            return parent
    raise RuntimeError("repo root not found (work/pag-verticali-offerte missing)")


def load_config(cluster: str) -> dict:
    path = KIT / "sub-skills" / cluster / "autorewrite-config.yaml"
    if not path.exists():
        raise FileNotFoundError(f"missing auto-rewrite config: {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def fornitore_builds_dir(fornitore: str) -> Path:
    return _repo_root() / FORNITORI_VERT / fornitore / "builds"
