#!/usr/bin/env python3
"""Check duplicate-writing risk across a site/content export."""

from __future__ import annotations

import argparse
import contextlib
import html
import io
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable

from proofread_output import emit_stderr_summary, proofread_text, references_dir


SKIP_TAGS = {"style", "script", "noscript", "svg", "template"}
DEFAULT_SKIP_DIRS = {
    ".git",
    ".tmp",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "skills",
    "scripts",
    "assets",
    "references",
    "reports",
    "exports",
}


class EditorialParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.skip_depth = 0
        self.parts: list[str] = []
        self.heading_stack: list[str] = []
        self.bold_depth = 0
        self.anchor_depth = 0
        self.heading_buf: list[str] = []
        self.bold_buf: list[str] = []
        self.anchor_buf: list[str] = []
        self.headings: list[str] = []
        self.bold_terms: list[str] = []
        self.anchor_texts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag in {"h1", "h2", "h3"}:
            self.heading_stack.append(tag)
            self.heading_buf = []
        elif tag in {"strong", "b"}:
            self.bold_depth += 1
            if self.bold_depth == 1:
                self.bold_buf = []
        elif tag == "a":
            self.anchor_depth += 1
            if self.anchor_depth == 1:
                self.anchor_buf = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1
            return
        if self.skip_depth:
            return
        if tag in {"h1", "h2", "h3"} and self.heading_stack:
            text = normalize_text(" ".join(self.heading_buf))
            if text:
                self.headings.append(text)
            self.heading_stack.pop()
            self.heading_buf = []
        elif tag in {"strong", "b"} and self.bold_depth:
            self.bold_depth -= 1
            if self.bold_depth == 0:
                text = normalize_text(" ".join(self.bold_buf))
                if text:
                    self.bold_terms.append(text)
                self.bold_buf = []
        elif tag == "a" and self.anchor_depth:
            self.anchor_depth -= 1
            if self.anchor_depth == 0:
                text = normalize_text(" ".join(self.anchor_buf))
                if text:
                    self.anchor_texts.append(text)
                self.anchor_buf = []

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        self.parts.append(data)
        if self.heading_stack:
            self.heading_buf.append(data)
        if self.bold_depth:
            self.bold_buf.append(data)
        if self.anchor_depth:
            self.anchor_buf.append(data)


@dataclass(frozen=True)
class Unit:
    label: str
    source: Path
    words: tuple[str, ...]
    shingles: set[tuple[str, ...]]
    headings: tuple[str, ...]
    bold_terms: tuple[str, ...]
    anchor_texts: tuple[str, ...]


@dataclass(frozen=True)
class PairScore:
    left: str
    right: str
    text_similarity: float
    difference: float
    heading_similarity: float
    bold_similarity: float
    anchor_similarity: float
    overlap: int
    shared: tuple[str, ...]


def normalize_text(text: str) -> str:
    text = html.unescape(text).replace("’", "'").lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\$[A-Z0-9_]+\$", " ", text)
    text = re.sub(r"[^a-zàèéìòù0-9']+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def strip_rtf(raw: str) -> str:
    raw = re.sub(r"\\'[0-9a-fA-F]{2}", " ", raw)
    raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", " ", raw)
    raw = raw.replace("{", " ").replace("}", " ")
    return raw


def parse_file(path: Path) -> tuple[str, tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".rtf":
        return normalize_text(strip_rtf(raw)), (), (), ()
    if path.suffix.lower() in {".md", ".txt"}:
        return normalize_text(raw), (), (), ()
    raw = re.sub(
        r"<script\b[^>]*type=[\"']application/ld\+json[\"'][\s\S]*?</script>",
        " ",
        raw,
        flags=re.IGNORECASE,
    )
    parser = EditorialParser()
    parser.feed(raw)
    return (
        normalize_text(" ".join(parser.parts)),
        tuple(parser.headings),
        tuple(parser.bold_terms),
        tuple(parser.anchor_texts),
    )


def make_shingles(words: tuple[str, ...], ngram: int) -> set[tuple[str, ...]]:
    if len(words) < ngram:
        return set()
    return {tuple(words[i : i + ngram]) for i in range(len(words) - ngram + 1)}


def set_jaccard(left: Iterable[str], right: Iterable[str]) -> float:
    a = {x for x in left if x}
    b = {x for x in right if x}
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def sequence_jaccard(left: tuple[str, ...], right: tuple[str, ...]) -> float:
    return set_jaccard((f"{i}:{h}" for i, h in enumerate(left)), (f"{i}:{h}" for i, h in enumerate(right)))


def parse_csv(value: str) -> set[str]:
    return {item.strip() for item in value.split(",") if item.strip()}


def discover_files(root: Path, exts: set[str], skip_dirs: set[str], include_dirs: set[str]) -> list[Path]:
    paths: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in exts:
            continue
        rel_parts = path.relative_to(root).parts
        if include_dirs and not any(part in include_dirs for part in rel_parts):
            continue
        if any(part in skip_dirs for part in rel_parts):
            continue
        paths.append(path)
    return sorted(paths)


def load_units(paths: list[Path], root: Path, ngram: int, min_words: int) -> list[Unit]:
    units: list[Unit] = []
    for path in paths:
        text, headings, bold_terms, anchor_texts = parse_file(path)
        words = tuple(text.split())
        if len(words) < min_words:
            continue
        units.append(
            Unit(
                label=str(path.relative_to(root)),
                source=path,
                words=words,
                shingles=make_shingles(words, ngram),
                headings=headings,
                bold_terms=bold_terms,
                anchor_texts=anchor_texts,
            )
        )
    return units


def score_pair(left: Unit, right: Unit, show_overlap: int) -> PairScore:
    shared_set = left.shingles & right.shingles
    union = left.shingles | right.shingles
    sim = len(shared_set) / len(union) if union else 0.0
    return PairScore(
        left=left.label,
        right=right.label,
        text_similarity=sim,
        difference=1.0 - sim,
        heading_similarity=sequence_jaccard(left.headings, right.headings),
        bold_similarity=set_jaccard(left.bold_terms, right.bold_terms),
        anchor_similarity=set_jaccard(left.anchor_texts, right.anchor_texts),
        overlap=len(shared_set),
        shared=tuple(" ".join(s) for s in sorted(shared_set)[:show_overlap]),
    )


def score_units(units: list[Unit], show_overlap: int) -> list[PairScore]:
    scores = [
        score_pair(left, right, show_overlap)
        for i, left in enumerate(units)
        for right in units[i + 1 :]
    ]
    return sorted(scores, key=lambda p: p.text_similarity, reverse=True)


def violations(scores: list[PairScore], threshold: float, heading_threshold: float, token_threshold: float) -> list[PairScore]:
    return [
        score
        for score in scores
        if score.text_similarity > threshold
        or score.heading_similarity > heading_threshold
        or score.bold_similarity > token_threshold
        or score.anchor_similarity > token_threshold
    ]


def payload(root: Path, units: list[Unit], scores: list[PairScore], args: argparse.Namespace) -> dict:
    bad = violations(scores, args.threshold, args.heading_threshold, args.token_threshold)
    return {
        "root": str(root),
        "threshold": args.threshold,
        "heading_threshold": args.heading_threshold,
        "token_threshold": args.token_threshold,
        "ngram": args.ngram,
        "units": [
            {
                "label": unit.label,
                "source": str(unit.source),
                "words": len(unit.words),
                "headings": len(unit.headings),
                "bold_terms": len(set(unit.bold_terms)),
                "anchor_texts": len(set(unit.anchor_texts)),
            }
            for unit in units
        ],
        "pairs": [score.__dict__ for score in scores],
        "violations": [score.__dict__ for score in bad],
        "verdict": "FAIL" if bad else "PASS",
    }


def print_report(units: list[Unit], scores: list[PairScore], args: argparse.Namespace) -> None:
    bad = violations(scores, args.threshold, args.heading_threshold, args.token_threshold)
    print(f"Root: {args.root}")
    print(f"Units in scope: {len(units)}")
    print(f"Thresholds: text <= {args.threshold:.3f}, heading <= {args.heading_threshold:.3f}, bold/anchor <= {args.token_threshold:.3f}")
    print(f"\nTop {min(args.top, len(scores))} closest text pairs:")
    for score in scores[: args.top]:
        print(
            f"- text={score.text_similarity:.3f} diff={score.difference:.3f} "
            f"hseq={score.heading_similarity:.3f} bold={score.bold_similarity:.3f} "
            f"anchor={score.anchor_similarity:.3f} :: {score.left} <> {score.right}"
        )
        for shared in score.shared:
            print(f"  shared: {shared}")
    print(f"\nOverall verdict: {'FAIL' if bad else 'PASS'} ({len(bad)} risky pair(s))")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="work", type=Path)
    parser.add_argument("--extensions", default=".html,.md,.rtf")
    parser.add_argument("--skip-dirs", default=",".join(sorted(DEFAULT_SKIP_DIRS)))
    parser.add_argument("--include-dirs", default="", help="Optional CSV of directory names to include, e.g. output,pages")
    parser.add_argument("--min-words", default=80, type=int)
    parser.add_argument("--threshold", default=0.15, type=float)
    parser.add_argument("--heading-threshold", default=0.55, type=float)
    parser.add_argument("--token-threshold", default=0.35, type=float)
    parser.add_argument("--ngram", default=4, type=int)
    parser.add_argument("--top", default=30, type=int)
    parser.add_argument("--show-overlap", default=0, type=int)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--skip-proofread-output",
        action="store_true",
        help="Skip final Italian proofreader QA on generated output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    exts = parse_csv(args.extensions.lower())
    skip_dirs = parse_csv(args.skip_dirs)
    include_dirs = parse_csv(args.include_dirs)
    paths = discover_files(args.root, exts, skip_dirs, include_dirs)
    units = load_units(paths, args.root, args.ngram, args.min_words)
    scores = score_units(units, args.show_overlap)
    bad = violations(scores, args.threshold, args.heading_threshold, args.token_threshold)
    if args.json:
        data = payload(args.root, units, scores, args)
        output = json.dumps(data, ensure_ascii=False, indent=2)
        if not args.skip_proofread_output:
            data["italian_proofreader"] = proofread_text(output, references_dir())
            output = json.dumps(data, ensure_ascii=False, indent=2)
        print(output)
    else:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_report(units, scores, args)
        output = buf.getvalue()
        print(output, end="")
        if not args.skip_proofread_output:
            emit_stderr_summary("check_site_similarity output", output, references_dir())
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
