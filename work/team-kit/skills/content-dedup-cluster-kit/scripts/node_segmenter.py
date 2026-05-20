#!/usr/bin/env python3
"""Extract rewritable prose blocks from papernest HTML and splice replacements.

A "rewritable node" is the inner content of a <p>, <h2>, <h3>, or <li> that is
NOT inside a protected container (table/dashboard/reviews/schema/style/script).
A node MAY contain a CTA constant ($IT_NRJ_*$) — it is still extracted (so its
prose can be differentiated), and the CTA token is protected at apply-time by
protected_tokens.tokens_preserved. Each node carries a stable id and the exact
source span [start, end) of its inner HTML, so replacements can be spliced back
byte-exactly.
"""
from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser

TARGET_TAGS = {"p", "h2", "h3", "li"}
PROTECTED_TAGS = {"script", "style", "noscript", "svg", "table", "thead",
                  "tbody", "tr", "td", "th"}
PROTECTED_CLASS_SUBSTR = ("dashboard", "offer", "review", "recension",
                          "cta", "schema", "table")
VOID_TAGS = {"br", "img", "hr", "input", "meta", "link", "source"}


@dataclass(frozen=True)
class Node:
    """A rewritable prose node. `start`/`end` are CHARACTER offsets into the
    same `str` passed to `segment()`. Callers MUST read/write the file as text
    with a consistent encoding (never byte-slice) so spans stay valid for
    multi-byte chars like €.
    """
    id: str
    tag: str
    inner: str
    start: int
    end: int


def _line_starts(raw: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(raw):
        if ch == "\n":
            starts.append(i + 1)
    return starts


class _Segmenter(HTMLParser):
    def __init__(self, raw: str) -> None:
        super().__init__(convert_charrefs=False)
        self.raw = raw
        self._ls = _line_starts(raw)
        self.stack: list[dict] = []
        self.protected_depth = 0
        self.nodes: list[Node] = []
        self._counter = 0

    def _abs(self) -> int:
        line, col = self.getpos()
        return self._ls[line - 1] + col

    def _content_start(self, tag_open_abs: int) -> int:
        # find the '>' that closes this start tag, skipping quoted attr values
        i = tag_open_abs
        quote = ""
        while i < len(self.raw):
            ch = self.raw[i]
            if quote:
                if ch == quote:
                    quote = ""
            elif ch in "\"'":
                quote = ch
            elif ch == ">":
                return i + 1
            i += 1
        return len(self.raw)

    @staticmethod
    def _is_protected_attrs(attrs) -> bool:
        for key, val in attrs:
            if key.lower() == "class" and val:
                low = val.lower()
                if any(sub in low for sub in PROTECTED_CLASS_SUBSTR):
                    return True
        return False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in VOID_TAGS:
            return
        protected = tag in PROTECTED_TAGS or self._is_protected_attrs(attrs)
        open_abs = self._abs()
        frame = {
            "tag": tag,
            "protected": protected,
            "is_target": tag in TARGET_TAGS,
            "content_start": self._content_start(open_abs),
        }
        if protected:
            self.protected_depth += 1
        self.stack.append(frame)

    def handle_startendtag(self, tag, attrs):
        return  # self-closing → never a target with inner content

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in VOID_TAGS:
            return
        end_abs = self._abs()
        # pop until matching tag
        frame = None
        while self.stack:
            top = self.stack.pop()
            if top["protected"]:
                self.protected_depth -= 1
            if top["tag"] == tag:
                frame = top
                break
        if frame is None or not frame["is_target"]:
            return
        if frame["protected"]:
            return  # the target tag itself carries a protected class
        if self.protected_depth > 0:
            return  # nested inside a protected container
        inner = self.raw[frame["content_start"]:end_abs]
        if not inner.strip():
            return
        self._counter += 1
        self.nodes.append(
            Node(
                id=f"n{self._counter:04d}",
                tag=frame["tag"],
                inner=inner,
                start=frame["content_start"],
                end=end_abs,
            )
        )


def segment(raw: str) -> list[Node]:
    parser = _Segmenter(raw)
    parser.feed(raw)
    parser.close()
    return parser.nodes


def apply_replacements(raw: str, nodes: list[Node], replacements: dict[str, str]) -> str:
    """Return `raw` with each node's inner span replaced by replacements[node.id].

    Nodes not present in `replacements` are left unchanged. Splices are applied
    right-to-left so earlier spans keep their original offsets.
    """
    by_start = sorted(nodes, key=lambda n: n.start, reverse=True)
    out = raw
    for node in by_start:
        if node.id not in replacements:
            continue
        new_inner = replacements[node.id]
        out = out[:node.start] + new_inner + out[node.end:]
    return out
