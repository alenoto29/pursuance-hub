"""
01_scrape_reddit.py
Scrapa Reddit su energia elettrica fisso/variabile via Apify.
Strategia: 3 query di ricerca + scraping diretto di r/bollette e r/finanzapersonale.
Filtra solo contenuti degli ultimi 90 giorni.
Output: raw_data/reddit/reddit_{YYYYMMDD}.json
"""

import json
import os
import sys
from datetime import datetime, timezone, timedelta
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

FORCE = "--force" in sys.argv
if OUTPUT_FILE.exists() and not FORCE:
    print(f"[SKIP] {OUTPUT_FILE} già esistente — usa --force per ri-scrapare")
    sys.exit(0)

MAX_AGE_DAYS = config["reddit"]["max_age_days"]
CUTOFF = datetime.now(timezone.utc) - timedelta(days=MAX_AGE_DAYS)
print(f"[Filter] Solo contenuti dopo {CUTOFF.strftime('%Y-%m-%d')} (ultimi {MAX_AGE_DAYS} giorni)\n")

client = ApifyClient(APIFY_TOKEN)
all_raw = []


def parse_date(created_raw):
    if not created_raw:
        return None
    try:
        if isinstance(created_raw, (int, float)):
            return datetime.fromtimestamp(created_raw, tz=timezone.utc)
        return datetime.fromisoformat(str(created_raw).replace("Z", "+00:00"))
    except Exception:
        return None


def run_search(query, max_posts):
    """Ricerca Reddit per keyword."""
    print(f"  [Search] '{query}'")
    run = client.actor("trudax/reddit-scraper-lite").call(run_input={
        "searches": [query],
        "type": "posts",
        "maxPostCount": max_posts,
        "maxComments": config["reddit"]["max_comments_per_post"],
        "time": config["reddit"]["time_filter"],
        "sort": config["reddit"]["sort"],
        "scrollTimeout": 60
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"           → {len(items)} elementi raw")
    return items


def run_subreddit(url, max_posts):
    """Scrapa i post più recenti di un subreddit direttamente."""
    sub_name = url.rstrip("/").split("/")[-1]
    print(f"  [Sub]    r/{sub_name} (hot + new)")
    # Usa startUrls per il subreddit con sort=new per avere i più recenti
    run = client.actor("trudax/reddit-scraper-lite").call(run_input={
        "startUrls": [
            {"url": url + "new/"},
            {"url": url + "hot/"}
        ],
        "maxPostCount": max_posts,
        "maxComments": config["reddit"]["max_comments_per_post"],
        "scrollTimeout": 60
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"           → {len(items)} elementi raw")
    return items


def filter_and_normalize(items, query_label):
    kept = []
    skipped_old = 0
    skipped_empty = 0
    for item in items:
        text = (item.get("body") or item.get("title") or "").strip()
        if not text:
            skipped_empty += 1
            continue
        post_date = parse_date(item.get("createdAt") or item.get("created_utc"))
        if post_date and post_date < CUTOFF:
            skipped_old += 1
            continue
        kept.append({
            "source": "reddit",
            "query": query_label,
            "type": item.get("dataType", "post"),
            "id": item.get("id"),
            "text": text,
            "title": item.get("title", ""),
            "subreddit": item.get("communityName", ""),
            "url": item.get("url", ""),
            "score": item.get("score", 0),
            "created_at": post_date.isoformat() if post_date else "",
            "scraped_date": TODAY
        })
    print(f"           → tenuti: {len(kept)}, vecchi: {skipped_old}, vuoti: {skipped_empty}")
    return kept


# ── 1. Query di ricerca ────────────────────────────────────────────────────────
print("[STEP 1] Ricerche per keyword")
max_per_query = config["reddit"]["max_posts"] // len(config["search_terms"]["reddit"])
for query in config["search_terms"]["reddit"]:
    items = run_search(query, max_per_query)
    all_raw += filter_and_normalize(items, query)

# ── 2. Subreddit diretti ───────────────────────────────────────────────────────
print("\n[STEP 2] Subreddit diretti")
for sub_url in config["reddit"]["subreddit_urls"]:
    items = run_subreddit(sub_url, config["reddit"]["max_posts"])
    sub_name = sub_url.rstrip("/").split("/")[-1]
    all_raw += filter_and_normalize(items, f"subreddit:{sub_name}")

# ── Dedup per ID ───────────────────────────────────────────────────────────────
seen_ids = set()
results = []
for item in all_raw:
    key = item.get("id") or item.get("text", "")[:100]
    if key not in seen_ids:
        seen_ids.add(key)
        results.append(item)

print(f"\n{'='*50}")
print(f"TOTALE FINALE: {len(results)} record unici")
print(f"  (da {len(all_raw)} prima di dedup)")

if len(results) < 50:
    print(f"\n[WARN] Sotto la soglia di 50 — il topic ha poca presenza su Reddit")
    print(f"        I dati esistenti rimangono validi ma il campione è piccolo.")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[OK] Salvato in {OUTPUT_FILE}")
