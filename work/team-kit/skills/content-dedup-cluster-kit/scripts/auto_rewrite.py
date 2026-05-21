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
import json  # noqa: E402

import lexicon_suggester as lx  # noqa: E402
import node_segmenter as nseg  # noqa: E402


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


def tmp_dir() -> Path:
    d = KIT / ".tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


def state_path() -> Path:
    return tmp_dir() / "auto_rewrite_state.json"


def task_path() -> Path:
    return tmp_dir() / "rewrite_task.json"


def response_path() -> Path:
    return tmp_dir() / "rewrite_response.json"


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _init_state(fornitore: str, cfg: dict) -> dict:
    pages = axis_pages(fornitore)
    axes = list(pages.keys())
    anchor = pick_anchor(axes, cfg["anchor_priority"])
    targets = [a for a in cfg["anchor_priority"] if a in axes and a != anchor]
    targets += [a for a in sorted(axes) if a != anchor and a not in targets]
    return {
        "fornitore": fornitore,
        "cluster": "pvo",
        "anchor": anchor,
        "targets": targets,
        "current_index": 0,
        "iteration": 0,
        "done": [],
    }


def _visible(sources: tuple[Path, ...]) -> str:
    return cps.visible_text(sources)


def _forbidden_ngrams(target_sources, anchor_sources, ngram, top=12) -> list[str]:
    """Cross-page 4-grams shared between target and anchor = exactly what to break."""
    pages = {
        "target": "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in target_sources),
        "anchor": "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in anchor_sources),
    }
    lexicon = lx.load_lexicon(lx.default_lexicon_paths("pvo"))
    suggestions = lx.suggest(pages, lexicon, n=ngram, min_occurrences=2, min_distinct_pages=2)
    return [s["ngram"] for s in suggestions[:top]]


def prepare(fornitore: str) -> dict:
    cfg = load_config("pvo")
    if state_path().exists():
        state = _read_json(state_path())
    else:
        state = _init_state(fornitore, cfg)
        _write_json(state_path(), state)
    pages = axis_pages(fornitore)
    anchor_sources = pages[state["anchor"]]
    target_axis = state["targets"][state["current_index"]]
    target_sources = pages[target_axis]

    intro_raw = target_sources[0].read_text(encoding="utf-8")
    testo_raw = target_sources[1].read_text(encoding="utf-8")
    intro_nodes = nseg.segment(intro_raw)
    testo_nodes = nseg.segment(testo_raw)
    nodes = {f"intro::{n.id}": n.inner for n in intro_nodes}
    nodes.update({f"testo::{n.id}": n.inner for n in testo_nodes})

    task = {
        "fornitore": fornitore,
        "target_page": target_axis,
        "iteration": state["iteration"] + 1,
        "max_iter": cfg["max_iter"],
        "threshold": cfg["threshold"],
        "anchor_page": state["anchor"],
        "anchor_reference_text": _visible(anchor_sources),
        "forbidden_ngrams": _forbidden_ngrams(target_sources, anchor_sources, cfg["ngram"]),
        "nodes": nodes,
        "instructions": (
            "Riscrivi l'inner HTML di OGNI nodo in italiano (registro 'tu'), "
            "mantenendo prezzi, codici ARERA, $IT_NRJ_*$, href dei link e nomi "
            "fornitori invariati. Spezza i forbidden_ngrams. Diverdi dal testo "
            "anchor_reference_text. Conserva i tag inline (<strong>, <a href>). "
            "Scrivi la risposta in .tmp/rewrite_response.json come {node_key: nuovo_inner_html}."
        ),
    }
    _write_json(task_path(), task)
    return task
