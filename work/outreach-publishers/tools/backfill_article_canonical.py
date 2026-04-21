#!/usr/bin/env python3
"""Backfill url_canonical for articles inserted before migration 004.

Usage (local):    python3 tools/backfill_article_canonical.py
Usage (prod):     fly -a papernest-outreach ssh console -C "python3 /app/tools/backfill_article_canonical.py"

Dry-run first:    python3 tools/backfill_article_canonical.py --dry-run
"""
import argparse
import os
import sqlite3
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "routes"))

from routes.articles import _canonical_url  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--db", default=os.getenv("DB_PATH", str(BACKEND_DIR / "db.sqlite")))
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT id, url FROM articles WHERE url_canonical IS NULL").fetchall()
    print(f"articles to backfill: {len(rows)}")

    canon_to_winner = {}
    updates = []
    duplicates = []

    for r in rows:
        canon = _canonical_url(r["url"])
        if not canon:
            continue
        if canon in canon_to_winner:
            duplicates.append({"id": r["id"], "url": r["url"], "canon": canon,
                               "winner_id": canon_to_winner[canon]})
        else:
            canon_to_winner[canon] = r["id"]
            updates.append((canon, r["id"]))

    print(f"unique canonicals to set: {len(updates)}")
    print(f"duplicates detected (will remain with url_canonical NULL): {len(duplicates)}")
    if duplicates:
        print("  sample:")
        for d in duplicates[:5]:
            print(f"    id={d['id']} canon={d['canon']!r} duplicate_of={d['winner_id']}")

    if args.dry_run:
        print("dry-run, no writes")
        return

    conn.executemany("UPDATE articles SET url_canonical=? WHERE id=?", updates)
    conn.commit()
    print(f"backfilled {len(updates)} rows")


if __name__ == "__main__":
    main()
