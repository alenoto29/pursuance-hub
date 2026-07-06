"""Storage and file I/O utilities for the sentiment pipeline."""

import json
import os
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(BASE_DIR, "raw_data")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed_data")
INSIGHTS_DIR = os.path.join(BASE_DIR, "insights")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
POSTS_FILE = os.path.join(BASE_DIR, "posts.json")
REGISTRY_FILE = os.path.join(PROCESSED_DIR, "registry.json")


def ensure_dirs():
    """Create all required directories if they don't exist."""
    for d in [RAW_DATA_DIR, PROCESSED_DIR, INSIGHTS_DIR, LOGS_DIR]:
        os.makedirs(d, exist_ok=True)


def load_posts() -> list[dict]:
    """Load posts from posts.json."""
    if not os.path.exists(POSTS_FILE):
        raise FileNotFoundError(f"posts.json non trovato: {POSTS_FILE}")
    with open(POSTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("posts", [])


def save_posts(posts: list[dict]):
    """Save posts list back to posts.json."""
    with open(POSTS_FILE, "w", encoding="utf-8") as f:
        json.dump({"posts": posts}, f, ensure_ascii=False, indent=2)
    logger.info(f"posts.json aggiornato: {len(posts)} post")


def add_posts(urls: list[str], source_account: str = "", topic_hint: str = "") -> list[dict]:
    """Add new URLs to posts.json, skipping duplicates. Returns updated list."""
    posts = load_posts()
    existing_urls = {p["url"] for p in posts}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    added = 0

    for url in urls:
        url = url.strip()
        if not url or url in existing_urls:
            continue
        posts.append({
            "url": url,
            "source_account": source_account,
            "topic_hint": topic_hint,
            "added_date": today,
        })
        existing_urls.add(url)
        added += 1

    save_posts(posts)
    logger.info(f"Aggiunti {added} nuovi post (totale: {len(posts)})")
    return posts


def load_registry() -> dict:
    """Load processing registry."""
    if not os.path.exists(REGISTRY_FILE):
        return {"processed_files": []}
    with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def update_registry(entry: dict):
    """Add an entry to the processing registry."""
    registry = load_registry()
    registry["processed_files"].append(entry)
    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)


def setup_logging() -> logging.Logger:
    """Configure logging to file and console."""
    ensure_dirs()
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    log_file = os.path.join(LOGS_DIR, f"session_{today}.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    return logging.getLogger(__name__)
