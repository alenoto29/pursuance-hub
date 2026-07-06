#!/usr/bin/env python3
"""Check cross-page text similarity for pag-verticali-offerte HTML builds."""

from __future__ import annotations

import argparse
import contextlib
import html
import io
import json
import re
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable

from proofread_output import emit_stderr_summary, proofread_text, references_dir


SKIP_TAGS = {"style", "script", "noscript", "svg", "template"}
AREAS = ("offerte-vert", "fornitori-vert")
INTRO_NAMES = ("codice_intro.html", "01_intro.html")
INTRO_SUFFIXES = ("_intro.html", "_intro_WORKING.html")
TEXT_NAMES = ("codice_testo.html",)
TEXT_SUFFIXES = ("_testo.html", "_testo_WORKING.html")


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        if tag.lower() in SKIP_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip_depth:
            self.parts.append(data)


@dataclass(frozen=True)
class Unit:
    label: str
    sources: tuple[Path, ...]
    words: tuple[str, ...]
    shingles: set[tuple[str, ...]]


@dataclass(frozen=True)
class PairScore:
    left: str
    right: str
    similarity: float
    difference: float
    overlap: int
    left_shingles: int
    right_shingles: int
    shared: tuple[str, ...]


@dataclass(frozen=True)
class GroupResult:
    name: str
    units: list[Unit]
    scores: list[PairScore]


def is_skipped(path: Path) -> bool:
    return any(part in path.parts for part in (".tmp", "__pycache__", "components"))


def is_intro(path: Path) -> bool:
    return path.name in INTRO_NAMES or path.name.endswith(INTRO_SUFFIXES)


def is_text(path: Path) -> bool:
    return path.name in TEXT_NAMES or path.name.endswith(TEXT_SUFFIXES)


def discover_files(root: Path, family: str) -> list[Path]:
    paths: list[Path] = []
    matcher = is_intro if family == "intro" else is_text
    for area_name in AREAS:
        area = root / area_name
        if not area.exists():
            continue
        for path in area.rglob("*.html"):
            if not is_skipped(path) and matcher(path):
                paths.append(path)
    return sorted(paths)


def discover_pages(root: Path) -> list[tuple[str, tuple[Path, ...]]]:
    pages: list[tuple[str, tuple[Path, ...]]] = []
    for intro in discover_files(root, "intro"):
        text_candidates = [
            path
            for path in intro.parent.iterdir()
            if path.is_file()
            and path.suffix == ".html"
            and is_text(path)
            and not path.name.endswith("_WORKING.html")
        ]
        if not text_candidates:
            continue
        text = sorted(text_candidates)[0]
        label = f"{intro.parent} [intro+testo]"
        pages.append((label, (intro, text)))
    return sorted(pages, key=lambda item: item[0])


def visible_text(paths: Iterable[Path]) -> str:
    raw = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in paths)
    raw = re.sub(
        r"<script\b[^>]*type=[\"']application/ld\+json[\"'][\s\S]*?</script>",
        " ",
        raw,
        flags=re.IGNORECASE,
    )
    parser = VisibleTextParser()
    parser.feed(raw)
    text = html.unescape(" ".join(parser.parts))
    text = re.sub(r"\$[A-Z0-9_]+\$", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = text.replace("’", "'").lower()
    text = re.sub(r"[^a-zàèéìòù0-9']+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def make_words(text: str) -> tuple[str, ...]:
    return tuple(w for w in text.split() if w)


def make_shingles(words: tuple[str, ...], ngram: int) -> set[tuple[str, ...]]:
    if len(words) < ngram:
        return set()
    return {tuple(words[i : i + ngram]) for i in range(len(words) - ngram + 1)}


def load_units(items: Iterable[tuple[str, tuple[Path, ...]]], ngram: int) -> list[Unit]:
    units: list[Unit] = []
    for label, sources in items:
        words = make_words(visible_text(sources))
        units.append(
            Unit(
                label=label,
                sources=sources,
                words=words,
                shingles=make_shingles(words, ngram),
            )
        )
    return units


def score_pair(left: Unit, right: Unit, show_overlap: int) -> PairScore:
    union = left.shingles | right.shingles
    shared_set = left.shingles & right.shingles
    similarity = len(shared_set) / len(union) if union else 0.0
    shared = tuple(" ".join(s) for s in sorted(shared_set)[:show_overlap])
    return PairScore(
        left=left.label,
        right=right.label,
        similarity=similarity,
        difference=1.0 - similarity,
        overlap=len(shared_set),
        left_shingles=len(left.shingles),
        right_shingles=len(right.shingles),
        shared=shared,
    )


def all_scores(units: list[Unit], show_overlap: int) -> list[PairScore]:
    scores: list[PairScore] = []
    for i, left in enumerate(units):
        for right in units[i + 1 :]:
            scores.append(score_pair(left, right, show_overlap))
    return sorted(scores, key=lambda p: p.similarity, reverse=True)


def build_group(root: Path, mode: str, ngram: int, show_overlap: int) -> GroupResult:
    if mode == "page":
        items = discover_pages(root)
    else:
        paths = discover_files(root, mode)
        items = [(str(path), (path,)) for path in paths]
    units = load_units(items, ngram)
    return GroupResult(name=mode, units=units, scores=all_scores(units, show_overlap))


def group_payload(group: GroupResult, threshold: float) -> dict:
    warnings = [
        {
            "label": unit.label,
            "sources": [str(source) for source in unit.sources],
            "words": len(unit.words),
            "shingles": len(unit.shingles),
        }
        for unit in group.units
        if not unit.shingles
    ]
    violations = [score for score in group.scores if score.similarity > threshold]
    return {
        "name": group.name,
        "units": [
            {
                "label": unit.label,
                "sources": [str(source) for source in unit.sources],
                "words": len(unit.words),
                "shingles": len(unit.shingles),
            }
            for unit in group.units
        ],
        "warnings": warnings,
        "pairs": [score.__dict__ for score in group.scores],
        "violations": [score.__dict__ for score in violations],
        "verdict": "FAIL" if violations else "PASS",
    }


def json_payload(
    root: Path,
    groups: list[GroupResult],
    threshold: float,
    ngram: int,
) -> dict:
    return {
        "root": str(root),
        "threshold": threshold,
        "ngram": ngram,
        "groups": [group_payload(group, threshold) for group in groups],
        "verdict": "FAIL"
        if any(score.similarity > threshold for group in groups for score in group.scores)
        else "PASS",
    }


def print_group_report(group: GroupResult, threshold: float, top: int) -> None:
    warnings = [unit for unit in group.units if not unit.shingles]
    violations = [score for score in group.scores if score.similarity > threshold]
    print(f"\n[{group.name}] Units in scope: {len(group.units)}")
    if warnings:
        print("Warnings:")
        for unit in warnings:
            print(f"- empty_or_too_short: {unit.label} (words={len(unit.words)}, shingles=0)")
    print(f"Top {min(top, len(group.scores))} closest pairs:")
    for score in group.scores[:top]:
        print(
            f"- sim={score.similarity:.3f} diff={score.difference:.3f} "
            f"overlap={score.overlap} :: {score.left} <> {score.right}"
        )
        if score.shared:
            for shared in score.shared:
                print(f"  shared: {shared}")
    if violations:
        print(f"FAIL: {len(violations)} pair(s) above threshold")
        for score in violations:
            print(f"- sim={score.similarity:.3f}: {score.left} <> {score.right}")
    else:
        max_similarity = group.scores[0].similarity if group.scores else 0.0
        print(f"PASS: all pairs are below threshold. Max similarity: {max_similarity:.3f}")


def print_text_report(
    root: Path,
    groups: list[GroupResult],
    threshold: float,
    top: int,
) -> None:
    print(f"Root: {root}")
    print(f"Threshold: similarity <= {threshold:.3f} (difference >= {1 - threshold:.3f})")
    for group in groups:
        print_group_report(group, threshold, top)
    violations = [score for group in groups for score in group.scores if score.similarity > threshold]
    print(f"\nOverall verdict: {'FAIL' if violations else 'PASS'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="work/seo/pag-verticali-offerte", type=Path)
    parser.add_argument("--threshold", default=0.15, type=float)
    parser.add_argument("--ngram", default=4, type=int)
    parser.add_argument("--top", default=30, type=int)
    parser.add_argument(
        "--mode",
        choices=("all", "intro", "text", "page"),
        default="all",
        help="all checks intro files, text files and combined intro+testo pages separately for crawler/indexing risk.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument(
        "--skip-proofread-output",
        action="store_true",
        help="Skip final Italian proofreader QA on generated output.",
    )
    parser.add_argument(
        "--show-overlap",
        default=0,
        type=int,
        help="Show this many shared n-grams for each reported pair.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.ngram < 2:
        print("ERROR: --ngram must be >= 2", file=sys.stderr)
        return 2
    modes = ("intro", "text", "page") if args.mode == "all" else (args.mode,)
    groups = [build_group(args.root, mode, args.ngram, args.show_overlap) for mode in modes]
    violations = [score for group in groups for score in group.scores if score.similarity > args.threshold]
    if args.json:
        payload = json_payload(args.root, groups, args.threshold, args.ngram)
        output = json.dumps(payload, ensure_ascii=False, indent=2)
        if not args.skip_proofread_output:
            payload["italian_proofreader"] = proofread_text(output, references_dir())
            output = json.dumps(payload, ensure_ascii=False, indent=2)
        print(output)
    else:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_text_report(args.root, groups, args.threshold, args.top)
        output = buf.getvalue()
        print(output, end="")
        if not args.skip_proofread_output:
            emit_stderr_summary("check_pvo_similarity output", output, references_dir())
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
