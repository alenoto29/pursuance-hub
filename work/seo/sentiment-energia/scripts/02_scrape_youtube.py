"""
02_scrape_youtube.py
Cerca video italiani su energia elettrica e scarica i commenti via YouTube Data API v3.
Output: raw_data/youtube/youtube_{YYYYMMDD}.json
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

YT_API_KEY = os.getenv("YOUTUBE_API_KEY")
if not YT_API_KEY:
    sys.exit("ERROR: YOUTUBE_API_KEY mancante in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

OUTPUT_DIR = ROOT / "raw_data" / "youtube"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime.now().strftime("%Y%m%d")
OUTPUT_FILE = OUTPUT_DIR / f"youtube_{TODAY}.json"

FORCE = "--force" in sys.argv
if OUTPUT_FILE.exists() and not FORCE:
    print(f"[SKIP] {OUTPUT_FILE} già esistente — usa --force per ri-scrapare")
    sys.exit(0)

YT_BASE = "https://www.googleapis.com/youtube/v3"


def search_videos(query, max_results=5):
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "relevanceLanguage": "it",
        "maxResults": max_results,
        "publishedAfter": config["youtube"]["published_after"],
        "key": YT_API_KEY
    }
    r = requests.get(f"{YT_BASE}/search", params=params, timeout=10)
    r.raise_for_status()
    return r.json().get("items", [])


def get_comments(video_id, max_comments=100):
    comments = []
    params = {
        "part": "snippet",
        "videoId": video_id,
        "maxResults": min(max_comments, 100),
        "textFormat": "plainText",
        "order": "relevance",
        "key": YT_API_KEY
    }
    while len(comments) < max_comments:
        r = requests.get(f"{YT_BASE}/commentThreads", params=params, timeout=10)
        if r.status_code == 403:
            print(f"     [skip] commenti disabilitati")
            break
        r.raise_for_status()
        data = r.json()
        for item in data.get("items", []):
            c = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "text": c["textOriginal"],
                "author": c["authorDisplayName"],
                "likes": c["likeCount"],
                "published_at": c["publishedAt"]
            })
        next_page = data.get("nextPageToken")
        if not next_page or len(comments) >= max_comments:
            break
        params["pageToken"] = next_page
    return comments


results = []
seen_video_ids = set()

for query in config["search_terms"]["youtube"]:
    max_per_query = config["youtube"]["max_videos"] // len(config["search_terms"]["youtube"]) + 1
    print(f"\n[YouTube] '{query}'")
    videos = search_videos(query, max_results=max_per_query)
    for video in videos:
        video_id = video["id"]["videoId"]
        if video_id in seen_video_ids:
            continue
        seen_video_ids.add(video_id)
        title = video["snippet"]["title"]
        channel = video["snippet"]["channelTitle"]
        print(f"  → '{title[:60]}' ({channel})")
        comments = get_comments(video_id, max_comments=config["youtube"]["max_comments_per_video"])
        print(f"     {len(comments)} commenti")
        for c in comments:
            results.append({
                "source": "youtube",
                "query": query,
                "video_id": video_id,
                "video_title": title,
                "channel": channel,
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "text": c["text"],
                "author": c["author"],
                "likes": c["likes"],
                "published_at": c["published_at"],
                "scraped_date": TODAY
            })

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n[OK] {len(results)} commenti da {len(seen_video_ids)} video salvati in {OUTPUT_FILE}")
