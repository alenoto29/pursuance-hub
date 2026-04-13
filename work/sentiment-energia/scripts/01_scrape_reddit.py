"""
01_scrape_reddit.py
Scrapa thread e commenti Reddit su energia elettrica fisso/variabile via Apify.
Output: raw_data/reddit/reddit_{YYYYMMDD}.json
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

OUTPUT_DIR = ROOT / "raw_data" / "reddit"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime.now().strftime("%Y%m%d")
OUTPUT_FILE = OUTPUT_DIR / f"reddit_{TODAY}.json"

if OUTPUT_FILE.exists():
    print(f"[SKIP] {OUTPUT_FILE} già esistente — eliminare per ri-scrapare")
    sys.exit(0)

client = ApifyClient(APIFY_TOKEN)

results = []

for query in config["search_terms"]["reddit"]:
    print(f"[Reddit] Searching: '{query}'")
    run = client.actor("trudax/reddit-scraper-lite").call(run_input={
        "searches": [query],
        "type": "posts",
        "maxPostCount": config["reddit"]["max_posts"],
        "maxComments": config["reddit"]["max_comments_per_post"],
        "scrollTimeout": 40
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"  → {len(items)} risultati")
    for item in items:
        results.append({
            "source": "reddit",
            "query": query,
            "type": item.get("dataType", "post"),
            "id": item.get("id"),
            "text": item.get("body") or item.get("title", ""),
            "title": item.get("title", ""),
            "subreddit": item.get("communityName", ""),
            "url": item.get("url", ""),
            "score": item.get("score", 0),
            "created_at": item.get("createdAt", ""),
            "scraped_date": TODAY
        })

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n[OK] {len(results)} record salvati in {OUTPUT_FILE}")
