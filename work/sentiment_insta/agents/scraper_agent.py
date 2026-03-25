#!/usr/bin/env python3
"""Scraper agent — orchestrates Instagram comment scraping via Apify.

Usage:
    python3 agents/scraper_agent.py                    # scrape all posts in posts.json
    python3 agents/scraper_agent.py --add URL1 URL2    # add URLs then scrape
"""

import sys
import os
import argparse
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.storage_tools import (
    load_posts, add_posts, ensure_dirs, setup_logging, RAW_DATA_DIR
)
from tools.apify_tools import scrape_posts


def main():
    parser = argparse.ArgumentParser(description="Scrape Instagram comments via Apify")
    parser.add_argument("--add", nargs="+", help="URL Instagram da aggiungere prima dello scraping")
    parser.add_argument("--source", default="", help="Account sorgente (opzionale)")
    parser.add_argument("--topic", default="", help="Topic hint (opzionale)")
    parser.add_argument("--dry-run", action="store_true", help="Solo validazione, no scraping")
    args = parser.parse_args()

    logger = setup_logging()
    ensure_dirs()

    logger.info("=" * 50)
    logger.info("SCRAPER AGENT — Avvio")
    logger.info("=" * 50)
    start = time.time()

    # Add new URLs if provided
    if args.add:
        add_posts(args.add, source_account=args.source, topic_hint=args.topic)

    # Load posts
    posts = load_posts()
    if not posts:
        logger.warning("Nessun post in posts.json — niente da scrapare")
        return

    logger.info(f"Post da processare: {len(posts)}")

    if args.dry_run:
        for p in posts:
            logger.info(f"  [DRY RUN] {p['url']}")
        logger.info("Dry run completato — nessuna chiamata API")
        return

    # Scrape
    results = scrape_posts(posts, RAW_DATA_DIR)

    # Summary
    elapsed = time.time() - start
    ok = sum(1 for r in results.values() if r["status"] == "ok")
    skipped = sum(1 for r in results.values() if r["status"] == "skipped")
    errors = sum(1 for r in results.values() if r["status"] == "error")
    total_comments = sum(r.get("comments", 0) for r in results.values())

    logger.info("")
    logger.info("=" * 50)
    logger.info("SCRAPING COMPLETATO")
    logger.info(f"Tempo totale: {elapsed:.0f}s")
    logger.info(f"Post scrappati: {ok} | Saltati: {skipped} | Errori: {errors}")
    logger.info(f"Commenti totali raccolti: {total_comments}")
    logger.info("-" * 50)
    for url, r in results.items():
        if r["status"] == "ok":
            logger.info(f"  ✓ {url} → {r['comments']} commenti")
        elif r["status"] == "skipped":
            logger.info(f"  ⊘ {url} → {r['reason']}")
        else:
            logger.info(f"  ✗ {url} → ERRORE: {r['reason']}")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
