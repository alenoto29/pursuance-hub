#!/usr/bin/env python3
"""Run content differentiation checks with auto-detect path-based routing.

Workflow:
1. Path-detect cluster (xy / pvo / site) → invoca checker similarity esistente.
2. Italian proofreader (esistente) + LanguageTool (nuovo, graceful fallback).
3. Page-checker text-only (default no fetch HTTP, opt-in via --page-check-url).
4. Lexicon-suggester: 4-gram cross-pagina con alternative dal DB per-cluster.

Ordine gate dentro sub-skill (deciso ADR 2026-05-19):
dedup → proofreader+LanguageTool → page-checker text-only → lexicon-suggester
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from page_checker_gate import markdown_section as page_checker_markdown_section
from proofread_output import append_markdown_qa, references_dir

import languagetool_check
import lexicon_suggester


THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
CHECK_PVO = KIT / "scripts" / "check_pvo_similarity.py"
CHECK_XY = KIT / "scripts" / "check_xy_similarity.py"
CHECK_SITE = KIT / "scripts" / "check_site_similarity.py"


CLUSTERS = {
    "pvo": {
        "label": "pag-verticali-offerte",
        "root": Path("work/pag-verticali-offerte"),
        "checker": CHECK_PVO,
        "extensions": (".html",),
    },
    "xy": {
        "label": "x-or-y",
        "root": Path("work/x or Y"),
        "checker": CHECK_XY,
        "extensions": (".html",),
    },
    "site": {
        "label": "site/all-pages",
        "root": Path("work"),
        "checker": CHECK_SITE,
        "extensions": (".html", ".md", ".rtf"),
    },
}

# Path patterns → cluster
PATH_HINTS = (
    ("work/x or y", "xy"),
    ("work/pag-verticali-offerte/offerte-vert", "pvo"),
    ("work/pag-verticali-offerte/fornitori-vert", "pvo"),
    ("work/pag-verticali-offerte", "pvo"),
)

SKIP_DIRS_DEFAULT = {".git", ".tmp", "__pycache__", "node_modules", ".venv", "venv", "reports", "exports"}


def detect_cluster(path: Path | None) -> str:
    if path is None:
        return "site"
    posix = str(path).replace("\\", "/").lower()
    for hint, cluster in PATH_HINTS:
        if hint in posix:
            return cluster
    return "site"


def collect_pages(root: Path, extensions: tuple[str, ...]) -> dict[str, str]:
    """Walk root and return {relative_path: content}. Skip technical dirs."""
    if not root.exists():
        return {}
    if root.is_file():
        return {str(root): root.read_text(encoding="utf-8", errors="ignore")}
    pages: dict[str, str] = {}
    for ext in extensions:
        for file_path in root.rglob(f"*{ext}"):
            if any(part in SKIP_DIRS_DEFAULT for part in file_path.parts):
                continue
            try:
                pages[str(file_path.relative_to(root))] = file_path.read_text(
                    encoding="utf-8", errors="ignore"
                )
            except OSError:
                continue
    return pages


def run_json(cmd: list[str]) -> tuple[int, dict[str, Any]]:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        print(result.stderr, file=sys.stderr)
        raise SystemExit(result.returncode)
    return result.returncode, json.loads(result.stdout)


def run_cluster(name: str, args: argparse.Namespace) -> dict[str, Any]:
    cfg = CLUSTERS[name]
    root = args.root or args.path or cfg["root"]
    if name == "pvo":
        cmd = [
            sys.executable, str(cfg["checker"]),
            "--root", str(root),
            "--threshold", str(args.threshold),
            "--ngram", str(args.ngram),
            "--top", str(args.top),
            "--show-overlap", str(args.show_overlap),
            "--json",
        ]
        if args.skip_proofread_output:
            cmd.append("--skip-proofread-output")
        if args.mode != "all":
            cmd.extend(["--mode", args.mode])
    elif name == "xy":
        cmd = [
            sys.executable, str(cfg["checker"]),
            "--root", str(root),
            "--threshold", str(args.threshold),
            "--heading-threshold", str(args.heading_threshold),
            "--token-threshold", str(args.token_threshold),
            "--ngram", str(args.ngram),
            "--top", str(args.top),
            "--show-overlap", str(args.show_overlap),
            "--json",
        ]
        if args.skip_proofread_output:
            cmd.append("--skip-proofread-output")
        if args.mode != "all":
            cmd.extend(["--mode", args.mode])
        if args.include_output:
            cmd.append("--include-output")
    else:
        cmd = [
            sys.executable, str(cfg["checker"]),
            "--root", str(root),
            "--extensions", args.extensions,
            "--skip-dirs", args.skip_dirs,
            "--include-dirs", args.include_dirs,
            "--min-words", str(args.min_words),
            "--threshold", str(args.threshold),
            "--heading-threshold", str(args.heading_threshold),
            "--token-threshold", str(args.token_threshold),
            "--ngram", str(args.ngram),
            "--top", str(args.top),
            "--show-overlap", str(args.show_overlap),
            "--json",
        ]
        if args.skip_proofread_output:
            cmd.append("--skip-proofread-output")
    rc, payload = run_json(cmd)
    return {"cluster": name, "label": cfg["label"], "root": str(root), "returncode": rc, "payload": payload}


def run_lexicon_suggester(root: Path, cluster: str, extensions: tuple[str, ...]) -> list[dict[str, Any]]:
    pages = collect_pages(root, extensions)
    if not pages:
        return []
    lexicon = lexicon_suggester.load_lexicon(lexicon_suggester.default_lexicon_paths(cluster))
    return lexicon_suggester.suggest(pages, lexicon)


def run_languagetool(root: Path, extensions: tuple[str, ...]) -> dict[str, Any]:
    pages = collect_pages(root, extensions)
    if not pages:
        return {"status": "PASS", "findings": [], "blocking": 0, "warning": 0}
    aggregated = "\n\n".join(content for content in pages.values())
    return languagetool_check.check_text(aggregated)


def group_summary(group: dict[str, Any]) -> tuple[int, int, float]:
    pairs = group.get("pairs", [])
    violations = group.get("violations", [])
    max_sim = 0.0
    if pairs:
        first = pairs[0]
        max_sim = float(first.get("similarity", first.get("text_similarity", 0.0)))
    return len(group.get("units", [])), len(violations), max_sim


def write_report(
    results: list[dict[str, Any]],
    report_dir: Path,
    page_check_urls: list[str],
    suggestions_by_cluster: dict[str, list[dict[str, Any]]],
    lt_by_cluster: dict[str, dict[str, Any]],
) -> Path:
    report_dir.mkdir(parents=True, exist_ok=True)
    date = dt.date.today().isoformat()
    out = report_dir / f"content-dedup-cluster-kit-{date}.md"
    lines = [
        f"# Content Dedup Cluster Kit - {date}",
        "",
        "## Sintesi",
    ]
    for result in results:
        payload = result["payload"]
        lines.append(f"- `{result['cluster']}` ({result['label']}): **{payload['verdict']}**")
        if "groups" in payload:
            for group in payload["groups"]:
                units, violations, max_sim = group_summary(group)
                lines.append(f"  - `{group['name']}`: {units} unità, {violations} violazioni, max sim {max_sim:.3f}")
        else:
            max_sim = float(payload["pairs"][0]["text_similarity"]) if payload.get("pairs") else 0.0
            lines.append(
                f"  - files: {len(payload.get('units', []))}, "
                f"violazioni: {len(payload.get('violations', []))}, max sim {max_sim:.3f}"
            )
    lines.extend([
        "",
        "## Regola editoriale comune",
        "- Mantieni i primi 2-3 H2 solo quando servono davvero per search intent e UX.",
        "- Ruota gli H2 successivi per ordine, taglio, esempi, casi d'uso e profondità.",
        "- Differenzia soprattutto scrittura: frasi, lessico, ritmo, grassetti, link e anchor text.",
        "- Tutti i periodi devono avere senso sintattico, grammaticale e di analisi del periodo.",
        "- Non toccare prezzi, CTA, placeholder, dati ARERA, schema, fonti, recensioni o citazioni reali.",
    ])

    for cluster, suggestions in suggestions_by_cluster.items():
        lines.append("")
        lines.append(f"### Cluster `{cluster}`")
        lines.append(lexicon_suggester.markdown_section(suggestions).rstrip())
        lt_qa = lt_by_cluster.get(cluster, {"status": "UNAVAILABLE", "findings": [], "blocking": 0, "warning": 0})
        lines.append(languagetool_check.markdown_section(lt_qa).rstrip())

    content, _qa = append_markdown_qa("\n".join(lines) + "\n", references_dir())
    content = content.rstrip() + page_checker_markdown_section(content, page_check_urls)
    out.write_text(content, encoding="utf-8")
    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=("pvo", "xy", "site", "all", "auto"), default="auto",
                        help="Cluster da eseguire. 'auto' (default) = detect dal --path.")
    parser.add_argument("--path", type=Path, help="Path da auditare. Triggera path-detect se --cluster=auto.")
    parser.add_argument("--root", type=Path, help="Root override per il checker (sovrascrive --path nel checker).")
    parser.add_argument("--report-dir", default=str(KIT / "reports"), type=Path)
    parser.add_argument("--mode", choices=("all", "intro", "text", "page"), default="all")
    parser.add_argument("--threshold", default=0.15, type=float)
    parser.add_argument("--heading-threshold", default=0.55, type=float)
    parser.add_argument("--token-threshold", default=0.35, type=float)
    parser.add_argument("--ngram", default=4, type=int)
    parser.add_argument("--top", default=30, type=int)
    parser.add_argument("--show-overlap", default=3, type=int)
    parser.add_argument("--skip-proofread-output", action="store_true")
    parser.add_argument("--skip-languagetool", action="store_true",
                        help="Salta analisi sintattica/grammaticale LanguageTool.")
    parser.add_argument("--skip-lexicon-suggester", action="store_true",
                        help="Salta lexicon-suggester (4-gram cross-pagina).")
    parser.add_argument("--page-check-url", action="append", default=[],
                        help="URL live opzionale per page-checker gate. Default off (rate-limit conscious).")
    parser.add_argument("--include-output", action="store_true")
    parser.add_argument("--extensions", default=".html,.md,.rtf")
    parser.add_argument("--skip-dirs", default=".git,.tmp,__pycache__,node_modules,.venv,venv,skills,scripts,assets,references,reports,exports")
    parser.add_argument("--include-dirs", default="")
    parser.add_argument("--min-words", default=80, type=int)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.cluster == "auto":
        target_path = args.path or args.root
        detected = detect_cluster(target_path)
        print(f"[router] auto-detect cluster: {detected} (from path={target_path})", file=sys.stderr)
        names = (detected,)
    elif args.cluster == "all":
        names = ("pvo", "xy", "site")
    else:
        names = (args.cluster,)

    if (args.root or args.path) and len(names) > 1:
        print("ERROR: --path/--root can be used only with one --cluster", file=sys.stderr)
        return 2

    results = [run_cluster(name, args) for name in names]

    suggestions_by_cluster: dict[str, list[dict[str, Any]]] = {}
    lt_by_cluster: dict[str, dict[str, Any]] = {}
    for result in results:
        cluster = result["cluster"]
        root = Path(result["root"])
        extensions = CLUSTERS[cluster]["extensions"]
        if args.skip_lexicon_suggester:
            suggestions_by_cluster[cluster] = []
        else:
            suggestions_by_cluster[cluster] = run_lexicon_suggester(root, cluster, extensions)
        if args.skip_languagetool:
            lt_by_cluster[cluster] = {"status": "UNAVAILABLE", "findings": [], "blocking": 0, "warning": 0}
        else:
            lt_by_cluster[cluster] = run_languagetool(root, extensions)
        result["payload"]["lexicon_suggestions"] = suggestions_by_cluster[cluster]
        result["payload"]["languagetool_findings"] = lt_by_cluster[cluster].get("findings", [])

    report = write_report(results, args.report_dir, args.page_check_url, suggestions_by_cluster, lt_by_cluster)
    print(f"report: {report}")

    fail = any(result["payload"]["verdict"] == "FAIL" for result in results)
    lt_fail = any(qa.get("status") == "FAIL" for qa in lt_by_cluster.values())
    return 1 if (fail or lt_fail) else 0


if __name__ == "__main__":
    raise SystemExit(main())
