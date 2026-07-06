"""
04_scrape_facebook.py
Scrapa commenti Facebook dalla pagina ufficiale di ogni fornitore
via Apify (apify/facebook-comments-scraper).

Il campo `facebook_page_url` per-fornitore è letto da config.json.
Verifica manualmente che gli URL siano corretti prima di runnare.

Output:
  raw_data/{supplier}/facebook.json

Usage:
  python3 scripts/04_scrape_facebook.py
  python3 scripts/04_scrape_facebook.py --supplier enel
  python3 scripts/04_scrape_facebook.py --max-comments 200
"""

import argparse
import json
import os
import sys
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

APIFY_TOKEN = os.getenv("APIFY_TOKEN")
if not APIFY_TOKEN:
    sys.exit("ERROR: APIFY_TOKEN mancante in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--max-comments", type=int, default=300,
                    help="Max commenti totali per fornitore (default: 300)")
args = parser.parse_args()

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)

fb_cfg = config["platforms"]["facebook"]
MAX_POSTS = fb_cfg.get("max_posts_per_keyword", 20)
MAX_COMMENTS_PER_POST = fb_cfg.get("max_comments_per_post", 50)

client = ApifyClient(APIFY_TOKEN)

for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[FB] {display}")

    fb_url = supplier_cfg.get("facebook_page_url")
    if not fb_url:
        print(f"  [SKIP] Nessuna facebook_page_url in config per {supplier_key}")
        continue

    out_dir = ROOT / "raw_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "facebook.json"

    if out_file.exists():
        print(f"  [SKIP] {out_file} già esistente — elimina per ri-scrapare")
        continue

    print(f"  Page: {fb_url}")
    print(f"  Max commenti: {args.max_comments}")

    try:
        run = client.actor("apify/facebook-comments-scraper").call(
            run_input={
                "startUrls": [{"url": fb_url}],
                "maxComments": args.max_comments,
                "maxReplies": 0,  # solo top-level
                "proxyConfiguration": {"useApifyProxy": True, "apifyProxyGroups": ["RESIDENTIAL"]},
            },
            timeout_secs=600,
        )
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
        print(f"  → {len(items)} commenti raw")
    except Exception as e:
        print(f"  [ERR] {e}")
        continue

    kw_negative = [kw.lower() for kw in supplier_cfg.get("keywords_negative", [])]

    results = []
    seen_ids = set()

    for item in items:
        comment_id = str(item.get("commentId") or item.get("id") or "")
        if comment_id in seen_ids:
            continue
        seen_ids.add(comment_id)

        text = (item.get("text") or item.get("comment") or "").strip()
        if not text:
            continue

        # Salta commenti che contengono keyword negative (es. "Enel X")
        text_lower = text.lower()
        if any(neg in text_lower for neg in kw_negative):
            continue

        author = (
            item.get("profileName")
            or item.get("authorName")
            or item.get("name")
            or ""
        )
        raw_date = (
            item.get("date")
            or item.get("datetime")
            or item.get("timestamp")
            or ""
        )
        post_url = (
            item.get("postUrl")
            or item.get("url")
            or fb_url
        )
        post_title = item.get("postText") or item.get("pageTitle") or display

        results.append({
            "raw_id": f"fb_{comment_id}",
            "raw_text": text,
            "raw_author": author,
            "raw_date": str(raw_date),
            "raw_url": post_url,
            "raw_context": {"title": post_title[:200]},
            "platform": "facebook",
        })

    out_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  [OK] {len(results)} commenti → {out_file}")

print("\n[DONE] Scraping Facebook completato.")
