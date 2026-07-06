"""
03_scrape_x.py
Scrapa tweet italiani su energia elettrica fisso/variabile via Apify Twitter Scraper.
Output: raw_data/x/x_{YYYYMMDD}.json
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from apify_client import ApifyClient

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

APIFY_TOKEN = os.getenv("APIFY_TOKEN")
if not APIFY_TOKEN:
    sys.exit("ERROR: APIFY_TOKEN mancante in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

OUTPUT_DIR = ROOT / "raw_data" / "x"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime.now().strftime("%Y%m%d")
OUTPUT_FILE = OUTPUT_DIR / f"x_{TODAY}.json"

if OUTPUT_FILE.exists():
    print(f"[SKIP] {OUTPUT_FILE} già esistente — eliminare per ri-scrapare")
    sys.exit(0)

client = ApifyClient(APIFY_TOKEN)

results = []
max_per_query = config["x"]["max_tweets"] // len(config["search_terms"]["x"]) + 1

for query in config["search_terms"]["x"]:
    # Aggiungo lang:it direttamente nella query per filtrare solo italiano
    full_query = f"{query} lang:it since:{config['x']['since']}"
    print(f"[X] Searching: '{full_query}'")
    run = client.actor("apidojo/tweet-scraper").call(run_input={
        "searchTerms": [full_query],
        "maxTweets": max_per_query,
        "includeReplies": True
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"  → {len(items)} tweet")
    for item in items:
        results.append({
            "source": "x",
            "query": query,
            "id": item.get("id"),
            "text": item.get("text", ""),
            "author": item.get("author", {}).get("userName", ""),
            "likes": item.get("likeCount", 0),
            "retweets": item.get("retweetCount", 0),
            "replies": item.get("replyCount", 0),
            "url": item.get("url", ""),
            "created_at": item.get("createdAt", ""),
            "scraped_date": TODAY
        })

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n[OK] {len(results)} tweet salvati in {OUTPUT_FILE}")
