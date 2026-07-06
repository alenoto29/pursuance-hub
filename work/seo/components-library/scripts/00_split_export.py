#!/usr/bin/env python3
"""Split WP CSV export into per-page editor-source HTML files.

Usage: python3 scripts/00_split_export.py [path/to/export.csv]
Default CSV: work/seo/nrj0export-09-06.csv (repo-relative).

Output: pages/<slug>.html (Content verbatim) + pages/_index.json
Deterministic: same CSV -> byte-identical output. Exits 1 on slug collision.
"""
import csv
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

csv.field_size_limit(sys.maxsize)

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = PROJECT.parent / "nrj0export-09-06.csv"
PAGES = PROJECT / "pages"


def slug_from_permalink(permalink: str, row_n: int) -> str:
    # malformed CSV rows leak HTML into Permalink — accept only real URLs
    if not permalink.strip().startswith("http"):
        return f"no-permalink-{row_n}"
    parsed = urlparse(permalink.strip())
    path = parsed.path.strip("/")
    if path:
        return path.replace("/", "__")
    # unpublished/draft pages have query-string permalinks (?post_type=nrj-0&p=NNNN)
    params = dict(p.split("=", 1) for p in parsed.query.split("&") if "=" in p)
    if "p" in params:
        return f"draft-{params['p']}"
    return "home"


def main() -> int:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    if not csv_path.exists():
        print(f"CSV not found: {csv_path}", file=sys.stderr)
        return 1

    PAGES.mkdir(exist_ok=True)
    for old in PAGES.glob("*.html"):
        old.unlink()
    index = {}
    seen = {}

    with open(csv_path, newline="", encoding="utf-8") as f:
        for row_n, row in enumerate(csv.DictReader(f), start=2):
            content = (row.get("Content") or "").strip()
            if not content:
                continue
            permalink = (row.get("Permalink") or "").strip()
            slug = slug_from_permalink(permalink, row_n)
            if slug in seen:
                print(
                    f"SLUG COLLISION: {slug}\n  a: {seen[slug]}\n  b: {permalink}",
                    file=sys.stderr,
                )
                return 1
            seen[slug] = permalink
            (PAGES / f"{slug}.html").write_text(content, encoding="utf-8")
            index[slug] = {
                "title": (row.get("Title") or "").strip(),
                "permalink": permalink,
                "intro": bool((row.get("wysiwyg-intro") or "").strip()),
                "chars": len(content),
            }

    (PAGES / "_index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True),
        encoding="utf-8",
    )
    print(f"split: {len(index)} pages -> {PAGES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
