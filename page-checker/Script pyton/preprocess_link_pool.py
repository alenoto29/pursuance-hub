#!/usr/bin/env python3
"""
Preprocess WordPress CSV export into compact JSON link pool.

Input:  work/nrj0_17_04_export (1).csv  (ID, Title, Content, Permalink)
Output: work/team-kit/skills/page-checker/data/link_pool.json

Drops Content column (HTML body, ~15MB) to keep lookup fast.
Also extracts keyword fingerprint from Title for anchor-match scoring.
"""

import csv
import json
import re
import sys
from pathlib import Path

csv.field_size_limit(10**7)

REPO_ROOT = Path(__file__).resolve().parents[5]
DEFAULT_CSV = REPO_ROOT / "work" / "nrj0_17_04_export (1).csv"
OUT_JSON = REPO_ROOT / "work" / "team-kit" / "skills" / "page-checker" / "data" / "link_pool.json"

STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "a", "da", "in",
    "con", "su", "per", "tra", "fra", "e", "o", "ma", "che", "chi", "cui", "non",
    "si", "ci", "vi", "ne", "del", "dello", "della", "dei", "degli", "delle",
    "al", "allo", "alla", "ai", "agli", "alle", "dal", "dallo", "dalla", "dai",
    "dagli", "dalle", "nel", "nello", "nella", "nei", "negli", "nelle", "sul",
    "sullo", "sulla", "sui", "sugli", "sulle", "come", "quando", "dove", "se",
    "quindi", "perche", "pero", "anche", "ancora", "solo", "piu", "meno", "molto",
    "poco", "tutto", "tutti", "ogni", "quello", "questa", "questo", "sono", "ha",
    "ho", "fa", "fai", "sta", "va", "essere", "avere"
}


def fingerprint(title: str) -> list:
    """Extract significant keywords from title (lowercase, no stopwords, len >= 3)."""
    text = title.lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    words = [w for w in text.split() if len(w) >= 3 and w not in STOPWORDS]
    return words


def main() -> int:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    if not csv_path.exists():
        print(f"ERROR: CSV not found at {csv_path}", file=sys.stderr)
        return 1

    entries = []
    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            permalink = (row.get("Permalink") or "").strip()
            title = (row.get("Title") or "").strip()
            if not permalink or not title:
                continue
            entries.append({
                "id": row.get("ID", "").strip(),
                "title": title,
                "permalink": permalink,
                "fingerprint": fingerprint(title),
            })

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSON.open("w", encoding="utf-8") as f:
        json.dump({"count": len(entries), "entries": entries}, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(entries)} entries to {OUT_JSON}")
    print(f"Size: {OUT_JSON.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
