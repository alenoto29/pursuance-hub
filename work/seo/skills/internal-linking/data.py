"""
Parser for work/seo/internal-linking-database.md.
Returns dict[canonical_url, {title, anchors, cluster}].
"""
from __future__ import annotations

import re
from pathlib import Path

_URL_RE = re.compile(r'\*\*URL:\*\*\s*`([^`]+)`')
_ANCHOR_RE = re.compile(r'^\s*-\s*`([^`]+)`')
_EMOJI_STRIP = re.compile(r'^[^a-zA-ZàèéìòùÀÈÉÌÒÙ]+')


def _strip_emoji(s: str) -> str:
    return _EMOJI_STRIP.sub('', s).strip()


def parse(path: Path) -> dict[str, dict]:
    text = path.read_text(encoding="utf-8")
    entries: dict[str, dict] = {}

    current_cluster = "Uncategorized"
    current_title: str | None = None
    current_url: str | None = None
    current_anchors: list[str] = []
    in_anchors = False

    def _flush():
        if current_url:
            entries[current_url] = {
                "title": current_title or "",
                "anchors": current_anchors[:],
                "cluster": current_cluster,
            }

    for line in text.splitlines():
        # Cluster heading
        if line.startswith("## "):
            _flush()
            current_url = None
            current_title = None
            current_anchors = []
            in_anchors = False
            current_cluster = _strip_emoji(line[3:].strip())
            continue

        # Entry heading
        if line.startswith("### "):
            _flush()
            current_title = line[4:].strip()
            current_url = None
            current_anchors = []
            in_anchors = False
            continue

        # URL line
        m = _URL_RE.search(line)
        if m:
            current_url = m.group(1).strip()
            in_anchors = False
            continue

        # Anchor section header
        if "**Anchor text consigliati:**" in line:
            in_anchors = True
            continue

        # Anchor items
        if in_anchors:
            am = _ANCHOR_RE.match(line)
            if am:
                current_anchors.append(am.group(1))
            elif line.strip() and not line.lstrip().startswith("-"):
                in_anchors = False

    _flush()
    return entries
