"""
02_scrape_youtube.py
Cerca video italiani su energia elettrica e scarica i commenti via Apify YouTube Scraper.
Output: raw_data/youtube/youtube_{YYYYMMDD}.json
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

OUTPUT_DIR = ROOT / "raw_data" / "youtube"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime.now().strftime("%Y%m%d")
OUTPUT_FILE = OUTPUT_DIR / f"youtube_{TODAY}.json"

if OUTPUT_FILE.exists():
    print(f"[SKIP] {OUTPUT_FILE} già esistente — eliminare per ri-scrapare")
    sys.exit(0)

client = ApifyClient(APIFY_TOKEN)
results = []

for query in config["search_terms"]["youtube"]:
    print(f"[YouTube] Searching: '{query}'")
    run = client.actor("streamers/youtube-scraper").call(run_input={
        "searchKeywords": query,
        "maxResults": config["youtube"]["max_videos"] // len(config["search_terms"]["youtube"]) + 1,
        "maxComments": config["youtube"]["max_comments_per_video"],
        "language": "it",
        "dateFilter": "year"
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"  → {len(items)} video")
    for video in items:
        video_title = video.get("title", "")
        video_url = video.get("url", "")
        channel = video.get("channelName", "")
        comments = video.get("comments", [])
        print(f"     '{video_title[:50]}' — {len(comments)} commenti")
        for c in comments:
            text = c.get("text", "").strip()
            if not text:
                continue
            results.append({
                "source": "youtube",
                "query": query,
                "video_title": video_title,
                "channel": channel,
                "video_url": video_url,
                "text": text,
                "author": c.get("authorText", ""),
                "likes": c.get("likesCount", 0),
                "published_at": c.get("publishedTimeText", ""),
                "scraped_date": TODAY
            })

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n[OK] {len(results)} commenti salvati in {OUTPUT_FILE}")
