#!/usr/bin/env python3
"""Step 4 pass 1 — check draft HTML against anti-AI ban list.

Reads references/anti-ai-banlist.md, extracts regex patterns from
"Livello 1" and "Livello 5" tables, runs case-insensitive search on
visible text of input HTML (strips <style>, <script>, attribute vals).

Exit codes:
- 0 = clean (zero matches)
- 1 = matches found (non-zero) — printed on stdout with location line/col
- 2 = unexpected error
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

BANLIST_SECTION_RE = re.compile(
    r"^##\s+Livello\s+[1-6]\s+.*?$(.*?)(?=^##\s|^\Z)",
    re.MULTILINE | re.DOTALL,
)
TABLE_ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|", re.MULTILINE)


def load_patterns(banlist_path: Path) -> list[str]:
    text = banlist_path.read_text(encoding="utf-8")
    patterns: list[str] = []
    for section_match in BANLIST_SECTION_RE.finditer(text):
        section = section_match.group(1)
        for row_match in TABLE_ROW_RE.finditer(section):
            pat = row_match.group(1).strip()
            if pat and pat not in patterns:
                patterns.append(pat)
    inline_pats = re.findall(r"`([^`]+)`\s*(?:→|->|-->)", text)
    for pat in inline_pats:
        if pat not in patterns:
            patterns.append(pat)
    return patterns


def extract_visible_text(html_text: str) -> str:
    text = re.sub(r"<style[^>]*>.*?</style>", " ", html_text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def search_matches(text: str, patterns: list[str]) -> list[tuple[str, str]]:
    matches: list[tuple[str, str]] = []
    for pat in patterns:
        try:
            rx = re.compile(pat, re.IGNORECASE)
        except re.error:
            rx = re.compile(re.escape(pat), re.IGNORECASE)
        for m in rx.finditer(text):
            start = max(0, m.start() - 30)
            end = min(len(text), m.end() + 30)
            ctx = text[start:end].replace("\n", " ")
            matches.append((pat, f"...{ctx}..."))
    return matches


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="input", required=True, type=Path)
    ap.add_argument("--banlist", type=Path, default=None)
    args = ap.parse_args()

    banlist = args.banlist or Path(__file__).parent.parent / "references" / "anti-ai-banlist.md"
    if not banlist.exists():
        print(f"[check_banlist] ERROR: banlist not found: {banlist}", file=sys.stderr)
        return 2

    if not args.input.exists():
        print(f"[check_banlist] ERROR: input not found: {args.input}", file=sys.stderr)
        return 2

    patterns = load_patterns(banlist)
    html_text = args.input.read_text(encoding="utf-8")
    visible = extract_visible_text(html_text)
    matches = search_matches(visible, patterns)

    if not matches:
        print(f"[check_banlist] OK: 0 ban-list matches in {args.input}")
        return 0

    print(f"[check_banlist] FAIL: {len(matches)} ban-list matches:")
    for pat, ctx in matches:
        print(f"  [{pat}]  {ctx}")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(2)
