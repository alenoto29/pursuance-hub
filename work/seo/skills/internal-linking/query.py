"""
Internal linking API. Consumed by skills that generate papernest.it content.

Source: work/seo/internal-linking-database.md (auto-gen from entity/scripts/08_*).

Functions:
  load(force=False) -> dict[url, dict]
  get_anchors(url) -> list[str] | None
  suggest_links(source_url, topic_keywords, k=5) -> list[tuple[url, anchor, score]]
  url_exists(url) -> bool
  canonicalize(url) -> str
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlparse, urlunparse

_DB_PATH = Path(__file__).parent.parent.parent / "internal-linking-database.md"
_cache: dict | None = None


def canonicalize(url: str) -> str:
    url = url.strip()
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path
    if path and not path.endswith("/"):
        last = path.rsplit("/", 1)[-1]
        if "." not in last:
            path = path + "/"
    return urlunparse((scheme, netloc, path, "", "", ""))


def load(force: bool = False) -> dict[str, dict]:
    global _cache
    if _cache is not None and not force:
        return _cache
    if not _DB_PATH.exists():
        raise FileNotFoundError(f"internal-linking-database.md not found: {_DB_PATH}")
    from data import parse
    raw = parse(_DB_PATH)
    _cache = {canonicalize(url): entry for url, entry in raw.items()}
    return _cache


def get_anchors(url: str) -> list[str] | None:
    db = load()
    entry = db.get(canonicalize(url))
    return entry["anchors"] if entry else None


def url_exists(url: str) -> bool:
    return canonicalize(url) in load()


def _keyword_match(keywords: list[str], entry: dict) -> float:
    if not keywords:
        return 0.0
    text = (entry["title"] + " " + " ".join(entry["anchors"])).lower()
    hits = sum(1 for kw in keywords if kw.lower() in text)
    return hits / len(keywords)


def _anchor_bonus(keywords: list[str], entry: dict) -> float:
    if not keywords:
        return 0.0
    anchor_text = " ".join(entry["anchors"]).lower()
    return 1.0 if any(kw.lower() in anchor_text for kw in keywords) else 0.0


def suggest_links(
    source_url: str,
    topic_keywords: list[str],
    k: int = 5,
) -> list[tuple[str, str, float]]:
    db = load()
    source_can = canonicalize(source_url)
    source_entry = db.get(source_can)
    source_cluster = source_entry["cluster"] if source_entry else None

    scored: list[tuple[float, str, str]] = []
    for url, entry in db.items():
        if url == source_can:
            continue
        km = _keyword_match(topic_keywords, entry)
        sc = 1.0 if (source_cluster and entry["cluster"] == source_cluster) else 0.0
        ab = _anchor_bonus(topic_keywords, entry)
        score = km * 0.5 + sc * 0.3 + ab * 0.2
        if score <= 0.0:
            continue
        anchor = entry["anchors"][0] if entry["anchors"] else entry["title"]
        scored.append((score, url, anchor))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [(url, anchor, score) for score, url, anchor in scored[:k]]
