"""
04c_scrape_fb_comments.py
Feed apify/facebook-comments-scraper con URL post filtrati da 04b.

Input:  raw_data/fb_groups/{group}_strict.json (o custom via --input)
Output: raw_data/fb_groups/{group}_comments_raw.json
        raw_data/{supplier}/facebook_group.json   (per pipeline 06_clean)

Usage:
  python3 scripts/04c_scrape_fb_comments.py --input raw_data/fb_groups/646911158703981_strict.json
  python3 scripts/04c_scrape_fb_comments.py --input ... --max-per-post 30
"""

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

TOKEN = os.getenv("FACEBOOK_API_KEY") or os.getenv("APIFY_TOKEN")
if not TOKEN:
    sys.exit("ERROR: FACEBOOK_API_KEY o APIFY_TOKEN mancante in .env")

parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True, help="JSON con post filtrati (da 04b)")
parser.add_argument("--max-per-post", type=int, default=50)
parser.add_argument("--max-replies", type=int, default=0, help="0 = solo top-level")
args = parser.parse_args()

posts = json.load(open(args.input))
print(f"[IN] {len(posts)} post da {args.input}")

# mapping post_url → supplier(s)
url_to_suppliers = {}
for p in posts:
    url = p["post_url"]
    if not url:
        continue
    url_to_suppliers[url] = p.get("matched_strict") or p.get("matched_suppliers") or []

urls = list(url_to_suppliers.keys())
print(f"[URLS] {len(urls)} post URLs unici")

client = ApifyClient(TOKEN)

start_urls = [{"url": u} for u in urls]
run_input = {
    "startUrls": start_urls,
    "resultsLimit": args.max_per_post,
    "includeNestedComments": args.max_replies > 0,
}

print(f"[RUN] facebook-comments-scraper su {len(urls)} post, max {args.max_per_post}/post")
run = client.actor("apify/facebook-comments-scraper").start(run_input=run_input)
run_id = run["id"]
print(f"[RUN] runId={run_id}")

# poll
start = time.time()
while True:
    r = client.run(run_id).get()
    status = r["status"]
    elapsed = int(time.time() - start)
    print(f"[WAIT] t={elapsed}s status={status}")
    if status in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED_OUT"):
        break
    if elapsed > 2400:
        sys.exit(f"[ERR] timeout dopo {elapsed}s, runId={run_id}")
    time.sleep(20)

if status != "SUCCEEDED":
    sys.exit(f"[ERR] status={status}")

items = list(client.dataset(r["defaultDatasetId"]).iterate_items())
print(f"[OK] {len(items)} commenti raw")

# salva raw
group_slug = Path(args.input).stem.replace("_strict", "").replace("_filtered", "")
out_raw = ROOT / "raw_data" / "fb_groups" / f"{group_slug}_comments_raw.json"
out_raw.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[OK] raw → {out_raw}")

# raggruppa per supplier in base al post sorgente
by_supplier = defaultdict(list)
for c in items:
    post_url = c.get("postUrl") or c.get("facebookUrl") or c.get("pageUrl")
    suppliers = url_to_suppliers.get(post_url, [])
    text = (c.get("text") or c.get("comment") or "").strip()
    if not text:
        continue
    norm = {
        "raw_id": f"fbgroup_{c.get('commentId') or c.get('id')}",
        "raw_text": text,
        "raw_author": (c.get("profileName") or c.get("authorName") or c.get("name") or ""),
        "raw_date": str(c.get("date") or c.get("datetime") or c.get("timestamp") or ""),
        "raw_url": post_url,
        "raw_context": {"title": f"FB group: truffeelettriche"},
        "platform": "facebook_group",
    }
    for s in suppliers:
        by_supplier[s].append(norm)

for supplier, comments in by_supplier.items():
    out_dir = ROOT / "raw_data" / supplier
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "facebook_group.json"
    out_file.write_text(json.dumps(comments, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {supplier}: {len(comments)} commenti → {out_file}")

stats = r.get("stats", {})
cu = stats.get("computeUnits") or 0
print(f"[COST] computeUnits={cu:.4f} (~${cu * 0.2:.3f})")
print("[DONE] Ora rilancia: python3 scripts/06_clean.py")
