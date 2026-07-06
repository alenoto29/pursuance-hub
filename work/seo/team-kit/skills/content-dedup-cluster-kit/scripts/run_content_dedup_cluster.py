#!/usr/bin/env python3
"""Run content differentiation checks by cluster and write a macro report."""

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


THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
CHECK_PVO = KIT / "scripts" / "check_pvo_similarity.py"
CHECK_XY = KIT / "scripts" / "check_xy_similarity.py"
CHECK_SITE = KIT / "scripts" / "check_site_similarity.py"


CLUSTERS = {
    "pvo": {
        "label": "pag-verticali-offerte",
        "root": Path("work/seo/pag-verticali-offerte"),
        "checker": CHECK_PVO,
    },
    "xy": {
        "label": "x-or-y",
        "root": Path("work/seo/x or Y"),
        "checker": CHECK_XY,
    },
    "site": {
        "label": "site/all-pages",
        "root": Path("work"),
        "checker": CHECK_SITE,
    },
}


def run_json(cmd: list[str]) -> tuple[int, dict[str, Any]]:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        print(result.stderr, file=sys.stderr)
        raise SystemExit(result.returncode)
    return result.returncode, json.loads(result.stdout)


def run_cluster(name: str, args: argparse.Namespace) -> dict[str, Any]:
    cfg = CLUSTERS[name]
    root = args.root or cfg["root"]
    if name == "pvo":
        cmd = [
            sys.executable,
            str(cfg["checker"]),
            "--root",
            str(root),
            "--threshold",
            str(args.threshold),
            "--ngram",
            str(args.ngram),
            "--top",
            str(args.top),
            "--show-overlap",
            str(args.show_overlap),
            "--json",
        ]
        if args.skip_proofread_output:
            cmd.append("--skip-proofread-output")
        if args.mode != "all":
            cmd.extend(["--mode", args.mode])
    elif name == "xy":
        cmd = [
            sys.executable,
            str(cfg["checker"]),
            "--root",
            str(root),
            "--threshold",
            str(args.threshold),
            "--heading-threshold",
            str(args.heading_threshold),
            "--token-threshold",
            str(args.token_threshold),
            "--ngram",
            str(args.ngram),
            "--top",
            str(args.top),
            "--show-overlap",
            str(args.show_overlap),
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
            sys.executable,
            str(cfg["checker"]),
            "--root",
            str(root),
            "--extensions",
            args.extensions,
            "--skip-dirs",
            args.skip_dirs,
            "--include-dirs",
            args.include_dirs,
            "--min-words",
            str(args.min_words),
            "--threshold",
            str(args.threshold),
            "--heading-threshold",
            str(args.heading_threshold),
            "--token-threshold",
            str(args.token_threshold),
            "--ngram",
            str(args.ngram),
            "--top",
            str(args.top),
            "--show-overlap",
            str(args.show_overlap),
            "--json",
        ]
        if args.skip_proofread_output:
            cmd.append("--skip-proofread-output")
    rc, payload = run_json(cmd)
    return {"cluster": name, "label": cfg["label"], "returncode": rc, "payload": payload}


def group_summary(group: dict[str, Any]) -> tuple[int, int, float]:
    pairs = group.get("pairs", [])
    violations = group.get("violations", [])
    max_sim = 0.0
    if pairs:
        first = pairs[0]
        max_sim = float(first.get("similarity", first.get("text_similarity", 0.0)))
    return len(group.get("units", [])), len(violations), max_sim


def write_report(results: list[dict[str, Any]], report_dir: Path, page_check_urls: list[str]) -> Path:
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
        "- Non toccare prezzi, CTA, placeholder, dati ARERA, schema, fonti, recensioni o citazioni reali.",
    ])
    content, _qa = append_markdown_qa("\n".join(lines) + "\n", references_dir())
    content = content.rstrip() + page_checker_markdown_section(content, page_check_urls)
    out.write_text(content, encoding="utf-8")
    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=("pvo", "xy", "site", "all"), default="all")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--report-dir", default=str(KIT / "reports"), type=Path)
    parser.add_argument("--mode", choices=("all", "intro", "text", "page"), default="all")
    parser.add_argument("--threshold", default=0.15, type=float)
    parser.add_argument("--heading-threshold", default=0.55, type=float)
    parser.add_argument("--token-threshold", default=0.35, type=float)
    parser.add_argument("--ngram", default=4, type=int)
    parser.add_argument("--top", default=30, type=int)
    parser.add_argument("--show-overlap", default=3, type=int)
    parser.add_argument(
        "--skip-proofread-output",
        action="store_true",
        help="Skip Italian proofreader QA on checker outputs and final report.",
    )
    parser.add_argument(
        "--page-check-url",
        action="append",
        default=[],
        help="Optional live URL to run the final page-checker gate on. Can be passed multiple times.",
    )
    parser.add_argument("--include-output", action="store_true")
    parser.add_argument("--extensions", default=".html,.md,.rtf")
    parser.add_argument("--skip-dirs", default=".git,.tmp,__pycache__,node_modules,.venv,venv,skills,scripts,assets,references,reports,exports")
    parser.add_argument("--include-dirs", default="")
    parser.add_argument("--min-words", default=80, type=int)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    names = ("pvo", "xy", "site") if args.cluster == "all" else (args.cluster,)
    if args.root and len(names) > 1:
        print("ERROR: --root can be used only with one --cluster", file=sys.stderr)
        return 2
    results = [run_cluster(name, args) for name in names]
    report = write_report(results, args.report_dir, args.page_check_url)
    print(f"report: {report}")
    return 1 if any(result["payload"]["verdict"] == "FAIL" for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
