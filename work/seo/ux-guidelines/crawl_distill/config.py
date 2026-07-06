"""Shared config + cache paths for the ux-guidelines pipeline.

growth.design is intentionally absent (image-carousel content, deferred to manual
side-input — see ../CLAUDE.md).
"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # work/seo/ux-guidelines/
CACHE_DIR = ROOT / "crawl_distill" / ".crawl_cache"    # raw crawl, SHA1-by-URL (gitignored)
DISTILL_CACHE = ROOT / "crawl_distill" / ".distill_cache"  # content-hash -> rules (gitignored)
TMP = ROOT / "crawl_distill" / ".tmp"                   # queue/out scratch (gitignored)
CORPUS = ROOT / "ux-principles.json"                   # source of truth (committed)
VOCAB = ROOT / "component-vocab.md"

# 3 approved text sources. 1-hop from each seed, same-domain only, capped.
SEEDS = [
    "https://lawsofux.com/",
    "https://www.uidesign.tips/ui-tips",
    "https://uxgoodpatterns.com/",
]
MAX_HOPS = 1
PER_SITE_CAP = 80          # hard cap on pages fetched per seed domain (overflow logged)
SAME_DOMAIN_ONLY = True

# Required rule schema fields (01_distill validates).
RULE_FIELDS = ["id", "principle", "summary", "applies_to", "when", "action", "source_url", "related"]


def url_hash(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()


def cache_path(url: str) -> Path:
    return CACHE_DIR / (url_hash(url) + ".json")


def content_hash(text: str) -> str:
    return hashlib.sha256((text or "").strip().encode("utf-8")).hexdigest()


def load_vocab_tags() -> set:
    """Parse controlled tags from component-vocab.md (first backtick token per table row)."""
    tags = set()
    if not VOCAB.exists():
        return tags
    for line in VOCAB.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("| `"):                     # table row: | `tag` | ... |
            tag = line.split("`")[1]
            if tag and tag != "tag":                    # skip header row "| `tag` |"
                tags.add(tag)
    return tags
