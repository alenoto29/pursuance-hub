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

import sys
import yaml

THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
FORNITORI_VERT = Path("work/pag-verticali-offerte/fornitori-vert")

sys.path.insert(0, str(KIT / "scripts"))
import check_pvo_similarity as cps  # noqa: E402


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


INTRO_NAME = "codice_intro.html"
TESTO_NAME = "codice_testo.html"


def axis_pages(fornitore: str) -> dict[str, tuple[Path, Path]]:
    """Return {axis: (intro_path, testo_path)} for every axis with both files."""
    base = fornitore_builds_dir(fornitore)
    out: dict[str, tuple[Path, Path]] = {}
    if not base.exists():
        return out
    for axis_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        intro = axis_dir / INTRO_NAME
        testo = axis_dir / TESTO_NAME
        if intro.exists() and testo.exists():
            out[axis_dir.name] = (intro, testo)
    return out


def pick_anchor(axes: list[str], anchor_priority: list[str]) -> str:
    for candidate in anchor_priority:
        if candidate in axes:
            return candidate
    return sorted(axes)[0]  # deterministic fallback


def _unit(sources: tuple[Path, ...], ngram: int) -> cps.Unit:
    words = cps.make_words(cps.visible_text(sources))
    return cps.Unit(label="", sources=sources, words=words,
                    shingles=cps.make_shingles(words, ngram))


def page_similarity(a: tuple[Path, Path], b: tuple[Path, Path], ngram: int) -> float:
    """Jaccard 4-gram similarity of the combined intro+testo of two pages."""
    return cps.score_pair(_unit(a, ngram), _unit(b, ngram), show_overlap=0).similarity
