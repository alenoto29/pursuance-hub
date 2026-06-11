#!/usr/bin/env python3
"""Scan split pages for reusable component candidates.

Usage: python3 scripts/01_scan_candidates.py
Reads pages/*.html, writes candidates_report.md (ranked: type, pages, occurrences, examples).

Two candidate families:
- ppn-* shortcodes (theme-rendered, zero CSS to carry)
- raw-HTML patterns (inline-styled tables, button groups, styled boxes, <style>-backed blocks)
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PAGES = PROJECT / "pages"
REPORT = PROJECT / "candidates_report.md"

RAW_PATTERNS = {
    "raw-table": re.compile(r"<table[^>]*style=", re.I),
    "raw-button-nav": re.compile(r"<a[^>]*>\s*<button[^>]*style=", re.I),
    "raw-styled-box": re.compile(
        r"<div[^>]*style=\"\"?[^\"]*(?:border-radius|background-color)[^\"]*\"", re.I
    ),
    "raw-details-accordion": re.compile(r"<details[\s>]", re.I),
    "raw-style-block": re.compile(r"<style[\s>]", re.I),
    "raw-flex-cards": re.compile(r"<div[^>]*style=\"\"?[^\"]*display:\s*flex", re.I),
}


def main() -> int:
    index = json.loads((PAGES / "_index.json").read_text(encoding="utf-8"))
    ppn = defaultdict(lambda: {"pages": set(), "count": 0})
    raw = defaultdict(lambda: {"pages": set(), "count": 0})

    for page in sorted(PAGES.glob("*.html")):
        slug = page.stem
        if slug.startswith(("draft-", "no-permalink-")):
            continue  # candidates only from published pages (donor must be linkable)
        html = page.read_text(encoding="utf-8")
        for tag in re.findall(r"<(ppn-[a-z-]+)", html):
            ppn[tag]["pages"].add(slug)
            ppn[tag]["count"] += 1
        for name, pat in RAW_PATTERNS.items():
            hits = pat.findall(html)
            if hits:
                raw[name]["pages"].add(slug)
                raw[name]["count"] += len(hits)

    lines = ["# Candidate components — scan report", ""]
    for title, bucket in (("ppn-* shortcodes", ppn), ("Raw-HTML patterns", raw)):
        lines += [f"## {title}", "", "| candidate | pages | occurrences | examples |", "|---|---|---|---|"]
        for name, d in sorted(bucket.items(), key=lambda kv: -len(kv[1]["pages"])):
            examples = ", ".join(
                index[s]["permalink"] for s in sorted(d["pages"])[:3] if s in index
            )
            lines.append(f"| `{name}` | {len(d['pages'])} | {d['count']} | {examples} |")
        lines.append("")

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"report: {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
