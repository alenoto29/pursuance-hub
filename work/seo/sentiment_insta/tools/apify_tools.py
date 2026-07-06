"""Apify API tools for Instagram comment scraping."""

import os
import re
import time
import json
import logging
from datetime import datetime, timezone

from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

ACTOR_ID = "apify/instagram-comment-scraper"
MAX_COMMENTS = 500
SLEEP_BETWEEN_POSTS = 3  # seconds


def get_client() -> ApifyClient:
    """Initialize Apify client with token from .env."""
    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise ValueError("APIFY_TOKEN mancante in .env")
    return ApifyClient(token)


def extract_shortcode(url: str) -> str | None:
    """Extract Instagram post shortcode from URL."""
    match = re.search(r"instagram\.com/(?:p|reel)/([A-Za-z0-9_-]+)", url)
    return match.group(1) if match else None


def scrape_comments(client: ApifyClient, post_url: str) -> list[dict]:
    """Scrape comments from a single Instagram post via Apify.

    Returns list of comment dicts with id, text, username, timestamp, likes.
    """
    run_input = {
        "directUrls": [post_url],
        "resultsLimit": MAX_COMMENTS,
    }

    logger.info(f"Lancio actor per {post_url}...")
    run = client.actor(ACTOR_ID).call(run_input=run_input)

    comments = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        comments.append({
            "id": item.get("id", ""),
            "text": item.get("text", ""),
            "username": item.get("ownerUsername", item.get("username", "")),
            "timestamp": item.get("timestamp", ""),
            "likes": item.get("likesCount", item.get("likes", 0)),
        })

    logger.info(f"  → {len(comments)} commenti raccolti")
    return comments


def scrape_posts(posts: list[dict], raw_data_dir: str) -> dict:
    """Scrape comments for all posts, skipping already scraped ones.

    Args:
        posts: list of post dicts from posts.json
        raw_data_dir: path to raw_data/ directory

    Returns:
        Summary dict with results per post.
    """
    client = get_client()
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    results = {}

    for post in posts:
        url = post["url"]
        shortcode = extract_shortcode(url)

        if not shortcode:
            logger.warning(f"URL non valido, saltato: {url}")
            results[url] = {"status": "skipped", "reason": "URL non valido"}
            continue

        # Check if already scraped
        existing = [f for f in os.listdir(raw_data_dir) if f.startswith(shortcode)]
        if existing:
            logger.info(f"Post {shortcode} già scrappato — saltato")
            results[url] = {"status": "skipped", "reason": "già scrappato"}
            continue

        try:
            comments = scrape_comments(client, url)
            output_file = os.path.join(raw_data_dir, f"{shortcode}_{today}.json")
            output_data = {
                "post_url": url,
                "source_account": post.get("source_account", ""),
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "comments_count": len(comments),
                "comments": comments,
            }

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)

            results[url] = {"status": "ok", "comments": len(comments), "file": output_file}
            logger.info(f"  → Salvato: {output_file}")

        except Exception as e:
            logger.error(f"Errore su {url}: {e}")
            results[url] = {"status": "error", "reason": str(e)}

        time.sleep(SLEEP_BETWEEN_POSTS)

    return results
