"""Apify social scraper — X/Twitter, Reddit, YouTube.

Fetches user opinions about Italian energy providers.
Output: .tmp/social_raw/{provider}_{platform}_{YYYYMMDD}.json

Usage:
    python3 tools/social_scraper.py
    python3 tools/social_scraper.py --provider enel-energia --platform reddit
"""

import os
import json
import time
import logging
import argparse
from datetime import datetime, timezone
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ── Apify actors ─────────────────────────────────────────────────────────────
ACTORS = {
    "x":       "apidojo/tweet-scraper",
    "reddit":  "trudax/reddit-scraper-lite",
    "youtube": "apify/youtube-scraper",
}

MAX_ITEMS = 10   # per provider × platform
SLEEP_BETWEEN = 4  # seconds

# ── Provider search config ────────────────────────────────────────────────────
PROVIDERS = {
    "enel-energia":   ["Enel Energia", "Enel luce gas"],
    "iren-luce-gas":  ["Iren Luce Gas", "Iren energia"],
    "acea-energia":   ["Acea Energia", "Acea luce gas"],
    "eni-plenitude":  ["Eni Plenitude", "Plenitude energia"],
    "a2a-energia":    ["A2A Energia", "A2A luce"],
    "edison-energia": ["Edison Energia", "Edison luce gas"],
    "sorgenia":       ["Sorgenia", "Sorgenia energia"],
    "illumia":        ["Illumia", "Illumia luce gas"],
}

# Appended to each term to bias toward reviews/opinions
QUERY_SUFFIX = " opinioni OR recensione OR bolletta"


def get_client() -> ApifyClient:
    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise ValueError("APIFY_TOKEN mancante in .env")
    return ApifyClient(token)


def _run_actor(client: ApifyClient, actor_id: str, run_input: dict) -> list[dict]:
    """Generic actor runner — returns list of dataset items."""
    run = client.actor(actor_id).call(run_input=run_input)
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    return items


def scrape_x(client: ApifyClient, terms: list[str], max_items: int) -> list[dict]:
    """Fetch tweets mentioning the provider."""
    queries = [t + QUERY_SUFFIX for t in terms]
    run_input = {
        "searchTerms": queries,
        "maxItems": max_items,
        "queryType": "Latest",
        "lang": "it",
    }
    items = _run_actor(client, ACTORS["x"], run_input)
    return [
        {
            "platform": "x",
            "text": item.get("fullText") or item.get("text", ""),
            "author": "@" + (item.get("author", {}).get("userName") or item.get("userName", "utente")),
            "likes": item.get("likeCount", 0),
            "url": item.get("url", ""),
        }
        for item in items
        if (item.get("fullText") or item.get("text", "")).strip()
    ]


def scrape_reddit(client: ApifyClient, terms: list[str], max_items: int) -> list[dict]:
    """Fetch Reddit posts/comments mentioning the provider."""
    run_input = {
        "searches": [t + " opinioni OR recensione" for t in terms],
        "maxItems": max_items,
        "type": "posts",
        "sort": "relevance",
    }
    items = _run_actor(client, ACTORS["reddit"], run_input)
    results = []
    for item in items:
        text = item.get("selftext") or item.get("title", "")
        if not text.strip():
            continue
        results.append({
            "platform": "reddit",
            "text": text[:600],  # trim long posts
            "author": "u/" + (item.get("author", "anonimo")),
            "likes": item.get("score", 0),
            "url": item.get("url", ""),
        })
    return results


def scrape_youtube(client: ApifyClient, terms: list[str], max_items: int) -> list[dict]:
    """Fetch YouTube video titles + descriptions (comments require separate actor)."""
    keyword = terms[0] + " recensione OR opinioni"
    run_input = {
        "searchKeywords": keyword,
        "maxResults": max_items,
        "language": "it",
    }
    items = _run_actor(client, ACTORS["youtube"], run_input)
    results = []
    for item in items:
        # Use description snippet as "comment" — closest proxy without comment actor
        text = item.get("description") or item.get("title", "")
        if not text.strip():
            continue
        channel = item.get("channelName") or item.get("channel", {}).get("name", "canale")
        results.append({
            "platform": "youtube",
            "text": text[:600],
            "author": "@" + channel.replace(" ", ""),
            "likes": item.get("viewCount", 0),
            "url": item.get("url", ""),
        })
    return results


SCRAPERS = {
    "x": scrape_x,
    "reddit": scrape_reddit,
    "youtube": scrape_youtube,
}


def scrape_provider(client: ApifyClient, provider_slug: str, platforms: list[str], out_dir: Path) -> dict:
    """Scrape all platforms for one provider. Returns {platform: [comments]}."""
    terms = PROVIDERS[provider_slug]
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    results = {}

    for platform in platforms:
        out_file = out_dir / f"{provider_slug}_{platform}_{today}.json"

        if out_file.exists():
            logger.info(f"  [{platform}] già scrappato — salto")
            with open(out_file, encoding="utf-8") as f:
                results[platform] = json.load(f).get("comments", [])
            continue

        logger.info(f"  [{platform}] scraping '{terms[0]}'...")
        try:
            comments = SCRAPERS[platform](client, terms, MAX_ITEMS)
            data = {
                "provider": provider_slug,
                "platform": platform,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "comments": comments,
            }
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"    → {len(comments)} commenti → {out_file.name}")
            results[platform] = comments
        except Exception as e:
            logger.error(f"    Errore [{platform}]: {e}")
            results[platform] = []

        time.sleep(SLEEP_BETWEEN)

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", help="Slug fornitore (es. enel-energia). Default: tutti.")
    parser.add_argument("--platform", help="Piattaforma: x, reddit, youtube. Default: tutte.")
    args = parser.parse_args()

    out_dir = Path(__file__).parent.parent / ".tmp" / "social_raw"
    out_dir.mkdir(parents=True, exist_ok=True)

    providers = [args.provider] if args.provider else list(PROVIDERS.keys())
    platforms = [args.platform] if args.platform else list(ACTORS.keys())

    unknown = [p for p in providers if p not in PROVIDERS]
    if unknown:
        raise ValueError(f"Provider sconosciuti: {unknown}. Validi: {list(PROVIDERS.keys())}")

    client = get_client()
    summary = {}

    for provider in providers:
        logger.info(f"\n=== {provider} ===")
        summary[provider] = scrape_provider(client, provider, platforms, out_dir)

    # Save summary
    summary_file = out_dir / f"summary_{datetime.now(timezone.utc).strftime('%Y%m%d')}.json"
    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump({k: {p: len(v) for p, v in v2.items()} for k, v2 in summary.items()},
                  f, ensure_ascii=False, indent=2)
    logger.info(f"\nSummary → {summary_file}")


if __name__ == "__main__":
    main()
