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
import datetime as dt  # noqa: E402

import protected_tokens as ptok  # noqa: E402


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


def _split_keys(nodes: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    intro = {k.split("::", 1)[1]: v for k, v in nodes.items() if k.startswith("intro::")}
    testo = {k.split("::", 1)[1]: v for k, v in nodes.items() if k.startswith("testo::")}
    return intro, testo


def _validate_response(task_nodes: dict[str, str], response: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    """Keep only replacements that preserve protected tokens. Return (accepted, warnings)."""
    accepted: dict[str, str] = {}
    warnings: list[str] = []
    for key, original in task_nodes.items():
        if key not in response:
            continue
        new = response[key]
        ok, missing = ptok.tokens_preserved(original, new)
        if ok:
            accepted[key] = new
        else:
            warnings.append(f"rejected {key}: missing protected tokens {missing}")
    return accepted, warnings


def backup_page(fornitore: str, axis: str, cfg: dict) -> None:
    root = _repo_root()
    date = dt.date.today().isoformat()
    dest = root / cfg["backup_dir"] / date / fornitore / axis
    if dest.exists():
        return
    dest.mkdir(parents=True, exist_ok=True)
    src = fornitore_builds_dir(fornitore) / axis
    for name in (INTRO_NAME, TESTO_NAME):
        (dest / name).write_text((src / name).read_text(encoding="utf-8"), encoding="utf-8")


def _candidate_max_sim(target, new_intro, new_testo, state, pages, ngram) -> float:
    """Max similarity of the candidate target vs anchor and already-done pages."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        ti = Path(td) / INTRO_NAME
        tt = Path(td) / TESTO_NAME
        ti.write_text(new_intro, encoding="utf-8")
        tt.write_text(new_testo, encoding="utf-8")
        candidate = (ti, tt)
        compare_axes = [state["anchor"]] + [d["page"] for d in state["done"]]
        sims = [page_similarity(candidate, pages[ax], ngram) for ax in compare_axes if ax in pages]
        return max(sims) if sims else 0.0


def apply(fornitore: str) -> dict:
    cfg = load_config("pvo")
    state = _read_json(state_path())
    task = _read_json(task_path())
    response = _read_json(response_path())
    target = task["target_page"]
    pages = axis_pages(fornitore)

    accepted, warnings = _validate_response(task["nodes"], response)
    intro_repl, testo_repl = _split_keys(accepted)

    intro_path, testo_path = pages[target]
    intro_raw = intro_path.read_text(encoding="utf-8")
    testo_raw = testo_path.read_text(encoding="utf-8")
    new_intro = nseg.apply_replacements(intro_raw, nseg.segment(intro_raw), intro_repl)
    new_testo = nseg.apply_replacements(testo_raw, nseg.segment(testo_raw), testo_repl)

    sim_after = _candidate_max_sim(target, new_intro, new_testo, state, pages, cfg["ngram"])

    state["iteration"] += 1
    target_reached = sim_after <= cfg["threshold"]
    will_write = target_reached or state["iteration"] >= cfg["max_iter"]

    if accepted and will_write:
        backup_page(fornitore, target, cfg)
        intro_path.write_text(new_intro, encoding="utf-8")
        testo_path.write_text(new_testo, encoding="utf-8")

    advanced = False
    if will_write:
        state["done"].append({"page": target, "iterations": state["iteration"],
                              "sim_after": sim_after, "target_reached": target_reached,
                              "warnings": warnings})
        state["current_index"] += 1
        state["iteration"] = 0
        advanced = True

    has_next = state["current_index"] < len(state["targets"])
    _write_json(state_path(), state)

    return {
        "fornitore": fornitore,
        "target_page": target,
        "iteration": task["iteration"],
        "sim_after": sim_after,
        "target_reached": target_reached,
        "written": bool(accepted and will_write),
        "advanced": advanced,
        "next": has_next,
        "warnings": warnings,
    }


def write_report(state: dict) -> Path:
    report_dir = KIT / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    date = dt.date.today().isoformat()
    out = report_dir / f"auto-rewrite-{state['fornitore']}-{date}.md"
    lines = [
        f"# Auto-Rewrite — {state['fornitore']} — {date}",
        "",
        f"- Anchor (intatta): `{state['anchor']}`",
        f"- Pagine target: {', '.join(f'`{t}`' for t in state['targets'])}",
        "",
        "## Esiti per pagina",
    ]
    for d in state.get("done", []):
        flag = "✅" if d["target_reached"] else "⚠️ WARN (best-effort)"
        lines.append(f"- `{d['page']}`: {flag} — sim_after {d['sim_after']:.3f}, "
                     f"{d['iterations']} iter")
        for w in d.get("warnings", []):
            lines.append(f"  - {w}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "apply", "report", "status"))
    parser.add_argument("--fornitore", required=True)
    args = parser.parse_args()

    if args.command == "prepare":
        task = prepare(args.fornitore)
        print(json.dumps({"target_page": task["target_page"], "iteration": task["iteration"],
                          "nodes": len(task["nodes"]), "task_file": str(task_path())},
                         ensure_ascii=False))
    elif args.command == "apply":
        result = apply(args.fornitore)
        print(json.dumps(result, ensure_ascii=False))
    elif args.command == "report":
        state = _read_json(state_path())
        print(str(write_report(state)))
    else:  # status
        state = _read_json(state_path()) if state_path().exists() else {}
        print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
