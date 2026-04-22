"""
01b_scrape_reddit_iren.py
Reddit boost per Iren con subreddit territoriali (Iren = nord Italia).
Usa FACEBOOK_API_KEY come token Apify (APIFY_TOKEN principale esaurito).

Output: raw_data/iren/reddit.json
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from apify_client import ApifyClient

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

TOKEN = os.getenv("FACEBOOK_API_KEY") or os.getenv("APIFY_TOKEN")
if not TOKEN:
    sys.exit("ERROR: token Apify mancante")

with open(ROOT / "config.json") as f:
    config = json.load(f)

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
cfg_iren = config["suppliers"]["iren"]

# Query focus: brand-name + territoriale
QUERIES = [
    "Iren Mercato",
    "Iren luce gas",
    "Iren bolletta",
    "Iren Torino",
    "Iren Genova",
    "Iren Parma",
    "Iren Emilia",
    "Iren conviene",
    "Iren opinioni",
    "passato a Iren",
    "Iren assistenza",
    "IrenLuceGas",
]

client = ApifyClient(TOKEN)


def parse_date(raw):
    if not raw:
        return None
    try:
        if isinstance(raw, (int, float)):
            return datetime.fromtimestamp(raw, tz=timezone.utc)
        return datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except Exception:
        return None


def contains_negative(text):
    text_lower = text.lower()
    for kw in cfg_iren["keywords_negative"]:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', text_lower):
            return True
    return False


all_comments = []
seen_ids = set()

for q in QUERIES:
    print(f"\n[Q] {q}")
    try:
        run = client.actor("trudax/reddit-scraper-lite").call(run_input={
            "searches": [q],
            "type": "posts",
            "maxPostCount": 20,
            "maxComments": 50,
            "time": "all",
            "sort": "relevance",
            "scrollTimeout": 60,
        }, timeout_secs=600)
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
        print(f"  → {len(items)} item raw")

        kept_q = 0
        for it in items:
            # Apify trudax restituisce post E commenti mischiati
            text = (it.get("body") or it.get("selftext") or it.get("title") or "").strip()
            if not text:
                continue
            if contains_negative(text):
                continue

            pub = parse_date(it.get("createdAt") or it.get("created_utc") or it.get("createdDate"))
            if pub and pub < CUTOFF:
                continue

            uid = it.get("id") or it.get("commentId") or f"{text[:60]}"
            rid = f"reddit_{uid}"
            if rid in seen_ids:
                continue
            seen_ids.add(rid)

            all_comments.append({
                "raw_id": rid,
                "raw_text": text,
                "raw_author": it.get("username") or it.get("author") or "",
                "raw_date": pub.isoformat() if pub else None,
                "raw_url": it.get("url") or it.get("postUrl") or "",
                "raw_context": {
                    "title": it.get("title", "")[:200],
                    "subreddit": it.get("subredditName") or it.get("subreddit") or "",
                    "query": q,
                },
                "supplier": "iren",
                "platform": "reddit",
            })
            kept_q += 1
        print(f"  → {kept_q} nuovi kept")
    except Exception as e:
        print(f"  [ERR] {e}")

out = ROOT / "raw_data" / "iren" / "reddit.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(all_comments, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n[OK] {len(all_comments)} commenti → {out}")
