#!/usr/bin/env python3
"""Check duplicate-writing risk across X-or-Y pages."""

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
SKIP_DIRS = {".tmp", "__pycache__", "skills", "exports"}
INTRO_SUFFIXES = ("_INTRO.html", "FINAL_INTRO.html")
TEXT_SUFFIXES = ("_TESTO.html", "FINAL_TESTO.html")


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
        if tag in {"h2", "h3"}:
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
        if tag in {"h2", "h3"} and self.heading_stack:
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
    sources: tuple[Path, ...]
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


@dataclass(frozen=True)
class GroupResult:
    name: str
    units: list[Unit]
    scores: list[PairScore]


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


def parse_sources(paths: Iterable[Path]) -> tuple[str, tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    text_parts: list[str] = []
    headings: list[str] = []
    bold_terms: list[str] = []
    anchor_texts: list[str] = []
    for path in paths:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if path.suffix.lower() == ".rtf":
            text_parts.append(strip_rtf(raw))
            continue
        raw = re.sub(
            r"<script\b[^>]*type=[\"']application/ld\+json[\"'][\s\S]*?</script>",
            " ",
            raw,
            flags=re.IGNORECASE,
        )
        parser = EditorialParser()
        parser.feed(raw)
        text_parts.extend(parser.parts)
        headings.extend(parser.headings)
        bold_terms.extend(parser.bold_terms)
        anchor_texts.extend(parser.anchor_texts)
    return (
        normalize_text(" ".join(text_parts)),
        tuple(headings),
        tuple(bold_terms),
        tuple(anchor_texts),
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


def is_skipped(path: Path, include_output: bool) -> bool:
    if not include_output and "output" in path.parts:
        return True
    return any(part in SKIP_DIRS for part in path.parts)


def pick_one(paths: list[Path], final_name: str) -> Path | None:
    finals = [p for p in paths if p.name == final_name]
    if finals:
        return sorted(finals)[0]
    return sorted(paths)[0] if paths else None


def discover_page_dirs(root: Path, include_output: bool) -> list[Path]:
    dirs: list[Path] = []
    for child in sorted(root.iterdir() if root.exists() else []):
        if child.name == "output":
            continue
        if not child.is_dir() or is_skipped(child, include_output):
            continue
        names = {p.name for p in child.glob("*.html")}
        if any(name.endswith(INTRO_SUFFIXES) for name in names) or any(name.endswith(TEXT_SUFFIXES) for name in names):
            dirs.append(child)
    return dirs


def discover_units(root: Path, mode: str, include_output: bool, ngram: int) -> list[Unit]:
    items: list[tuple[str, tuple[Path, ...]]] = []
    for page_dir in discover_page_dirs(root, include_output):
        intro = pick_one([p for p in page_dir.glob("*.html") if p.name.endswith(INTRO_SUFFIXES)], "FINAL_INTRO.html")
        text = pick_one([p for p in page_dir.glob("*.html") if p.name.endswith(TEXT_SUFFIXES)], "FINAL_TESTO.html")
        if mode == "intro" and intro:
            items.append((f"{page_dir.name} [intro]", (intro,)))
        elif mode == "text" and text:
            items.append((f"{page_dir.name} [testo]", (text,)))
        elif mode == "page" and intro and text:
            items.append((f"{page_dir.name} [intro+testo]", (intro, text)))
    output_dir = root / "output"
    if include_output and output_dir.exists() and mode in {"intro", "text"}:
        suffixes = INTRO_SUFFIXES if mode == "intro" else TEXT_SUFFIXES
        for path in sorted(output_dir.glob("*.html")):
            if path.name.endswith(suffixes):
                items.append((f"output/{path.stem} [{mode}]", (path,)))
    units: list[Unit] = []
    for label, sources in items:
        text, headings, bold_terms, anchor_texts = parse_sources(sources)
        words = tuple(text.split())
        units.append(
            Unit(
                label=label,
                sources=sources,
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
    shared = tuple(" ".join(s) for s in sorted(shared_set)[:show_overlap])
    return PairScore(
        left=left.label,
        right=right.label,
        text_similarity=sim,
        difference=1.0 - sim,
        heading_similarity=sequence_jaccard(left.headings, right.headings),
        bold_similarity=set_jaccard(left.bold_terms, right.bold_terms),
        anchor_similarity=set_jaccard(left.anchor_texts, right.anchor_texts),
        overlap=len(shared_set),
        shared=shared,
    )


def build_group(root: Path, mode: str, include_output: bool, ngram: int, show_overlap: int) -> GroupResult:
    units = discover_units(root, mode, include_output, ngram)
    scores = [
        score_pair(left, right, show_overlap)
        for i, left in enumerate(units)
        for right in units[i + 1 :]
    ]
    return GroupResult(mode, units, sorted(scores, key=lambda p: p.text_similarity, reverse=True))


def violations(group: GroupResult, threshold: float, heading_threshold: float, token_threshold: float) -> list[PairScore]:
    return [
        score
        for score in group.scores
        if score.text_similarity > threshold
        or score.heading_similarity > heading_threshold
        or score.bold_similarity > token_threshold
        or score.anchor_similarity > token_threshold
    ]


def group_payload(group: GroupResult, threshold: float, heading_threshold: float, token_threshold: float) -> dict:
    warns = [
        {"label": unit.label, "sources": [str(s) for s in unit.sources], "words": len(unit.words)}
        for unit in group.units
        if not unit.shingles
    ]
    bad = violations(group, threshold, heading_threshold, token_threshold)
    return {
        "name": group.name,
        "units": [
            {
                "label": unit.label,
                "sources": [str(s) for s in unit.sources],
                "words": len(unit.words),
                "headings": len(unit.headings),
                "bold_terms": len(set(unit.bold_terms)),
                "anchor_texts": len(set(unit.anchor_texts)),
            }
            for unit in group.units
        ],
        "warnings": warns,
        "pairs": [score.__dict__ for score in group.scores],
        "violations": [score.__dict__ for score in bad],
        "verdict": "FAIL" if bad else "PASS",
    }


def print_report(groups: list[GroupResult], threshold: float, heading_threshold: float, token_threshold: float, top: int) -> None:
    print(f"Thresholds: text <= {threshold:.3f}, heading <= {heading_threshold:.3f}, bold/anchor <= {token_threshold:.3f}")
    total_bad = 0
    for group in groups:
        bad = violations(group, threshold, heading_threshold, token_threshold)
        total_bad += len(bad)
        print(f"\n[{group.name}] Units in scope: {len(group.units)}")
        for unit in group.units:
            if not unit.shingles:
                print(f"- warning empty_or_too_short: {unit.label} (words={len(unit.words)})")
        print(f"Top {min(top, len(group.scores))} closest text pairs:")
        for score in group.scores[:top]:
            print(
                f"- text={score.text_similarity:.3f} diff={score.difference:.3f} "
                f"h2seq={score.heading_similarity:.3f} bold={score.bold_similarity:.3f} "
                f"anchor={score.anchor_similarity:.3f} :: {score.left} <> {score.right}"
            )
            for shared in score.shared:
                print(f"  shared: {shared}")
        print(f"{'FAIL' if bad else 'PASS'}: {len(bad)} risky pair(s)")
    print(f"\nOverall verdict: {'FAIL' if total_bad else 'PASS'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="work/seo/x or Y", type=Path)
    parser.add_argument("--threshold", default=0.15, type=float)
    parser.add_argument("--heading-threshold", default=0.55, type=float)
    parser.add_argument("--token-threshold", default=0.35, type=float)
    parser.add_argument("--ngram", default=4, type=int)
    parser.add_argument("--top", default=30, type=int)
    parser.add_argument("--mode", choices=("all", "intro", "text", "page"), default="all")
    parser.add_argument("--include-output", action="store_true")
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
    modes = ("intro", "text", "page") if args.mode == "all" else (args.mode,)
    groups = [
        build_group(args.root, mode, args.include_output, args.ngram, args.show_overlap)
        for mode in modes
    ]
    total_bad = sum(len(violations(g, args.threshold, args.heading_threshold, args.token_threshold)) for g in groups)
    if args.json:
        payload = {
            "root": str(args.root),
            "threshold": args.threshold,
            "heading_threshold": args.heading_threshold,
            "token_threshold": args.token_threshold,
            "ngram": args.ngram,
            "groups": [group_payload(g, args.threshold, args.heading_threshold, args.token_threshold) for g in groups],
            "verdict": "FAIL" if total_bad else "PASS",
        }
        output = json.dumps(payload, ensure_ascii=False, indent=2)
        if not args.skip_proofread_output:
            payload["italian_proofreader"] = proofread_text(output, references_dir())
            output = json.dumps(payload, ensure_ascii=False, indent=2)
        print(output)
    else:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_report(groups, args.threshold, args.heading_threshold, args.token_threshold, args.top)
        output = buf.getvalue()
        print(output, end="")
        if not args.skip_proofread_output:
            emit_stderr_summary("check_xy_similarity output", output, references_dir())
    return 1 if total_bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
