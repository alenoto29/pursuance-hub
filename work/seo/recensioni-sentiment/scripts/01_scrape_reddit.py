"""
01_scrape_reddit.py
Scrapa Reddit per fornitore via Apify (trudax/reddit-scraper-lite).
Output: raw_data/{supplier}/reddit.json

Usage:
    python3 scripts/01_scrape_reddit.py                     # tutti i fornitori
    python3 scripts/01_scrape_reddit.py --supplier enel     # uno solo
    python3 scripts/01_scrape_reddit.py --supplier enel --limit 10  # smoke test
"""

import argparse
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

APIFY_TOKEN = os.getenv("APIFY_TOKEN")
if not APIFY_TOKEN:
    sys.exit("ERROR: APIFY_TOKEN mancante in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()), help="Fornitore specifico (default: tutti)")
parser.add_argument("--limit", type=int, default=None, help="Limita post per keyword (smoke test)")
parser.add_argument("--force", action="store_true", help="Ri-scrapa anche se output esiste")
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
REDDIT_CFG = config["platforms"]["reddit"]

client = ApifyClient(APIFY_TOKEN)

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)


def parse_date(raw):
    if not raw:
        return None
    try:
        if isinstance(raw, (int, float)):
            return datetime.fromtimestamp(raw, tz=timezone.utc)
        return datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except Exception:
        return None


def contains_negative(text, neg_keywords):
    text_lower = text.lower()
    for kw in neg_keywords:
        pattern = r'\b' + re.escape(kw.lower()) + r'\b'
        if re.search(pattern, text_lower):
            return True
    return False


def scrape_keyword(query, max_posts):
    print(f"  [search] '{query}'")
    run = client.actor("trudax/reddit-scraper-lite").call(run_input={
        "searches": [query],
        "type": "posts",
        "maxPostCount": max_posts,
        "maxComments": REDDIT_CFG["max_comments_per_post"],
        "time": REDDIT_CFG["time_filter"],
        "sort": REDDIT_CFG["sort"],
        "scrollTimeout": 60,
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"           → {len(items)} raw items")
    return items


MIN_SCORE = REDDIT_CFG.get("min_score", 0)
MIN_BODY = REDDIT_CFG.get("min_body_chars", 0)
EXPERIENCE_PATTERNS = re.compile(
    r"\b(ho\s+\w+|sono\s+(cliente|passato|stato|con)|mi\s+trovo|da\s+\d+\s+(mesi|anni|settimane)|"
    r"bolletta|tariffa|contratto|assistenza|app|fornitore|fornitura|voltura|attivazione|"
    r"contatore|kwh|smc|disservizio|reclamo|rimborso|disdetta|cambiato|cambiare|switch|consigliato)\b",
    re.IGNORECASE,
)


def has_experience_signal(text: str) -> bool:
    return bool(EXPERIENCE_PATTERNS.search(text))


def is_pure_question(text: str) -> bool:
    t = text.strip()
    if not t.endswith("?"):
        return False
    return t.count("?") > t.count(".") + t.count("!")


def normalize(item, supplier_key, query_label, neg_keywords):
    text = (item.get("body") or item.get("title") or "").strip()
    if not text:
        return None

    post_date = parse_date(item.get("createdAt") or item.get("created_utc"))
    if post_date and post_date < CUTOFF:
        return None

    if contains_negative(text, neg_keywords):
        return None

    title = item.get("title", "")
    if contains_negative(title, neg_keywords):
        return None

    score = item.get("score")
    if MIN_SCORE and score is not None and score < MIN_SCORE:
        return None

    body_only = (item.get("body") or "").strip()
    if MIN_BODY and len(body_only) < MIN_BODY and item.get("dataType") != "post":
        return None

    if is_pure_question(text):
        return None

    if not has_experience_signal(text):
        return None

    return {
        "raw_id": item.get("id", ""),
        "raw_text": text,
        "raw_author": item.get("authorName") or item.get("author", ""),
        "raw_date": post_date.isoformat() if post_date else None,
        "raw_url": item.get("url", ""),
        "raw_context": {
            "title": title,
            "subreddit": item.get("communityName", ""),
            "score": item.get("score", 0),
            "type": item.get("dataType", "post"),
            "query": query_label,
        },
        "supplier": supplier_key,
        "platform": "reddit",
    }


for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[{display}]")

    out_dir = ROOT / "raw_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "reddit.json"

    if out_file.exists() and not args.force:
        print(f"[SKIP] {out_file} esiste — usa --force per ri-scrapare")
        continue

    max_posts = args.limit if args.limit else REDDIT_CFG["max_posts_per_keyword"]
    neg_kws = supplier_cfg.get("keywords_negative", [])
    results = []
    seen_ids = set()

    for kw in supplier_cfg["keywords_positive"]:
        items = scrape_keyword(kw, max_posts)
        kept = skipped_date = skipped_neg = skipped_empty = 0
        for item in items:
            norm = normalize(item, supplier_key, kw, neg_kws)
            if norm is None:
                raw_text = (item.get("body") or item.get("title") or "").strip()
                if not raw_text:
                    skipped_empty += 1
                elif contains_negative(raw_text, neg_kws):
                    skipped_neg += 1
                else:
                    skipped_date += 1
                continue
            uid = norm["raw_id"] or norm["raw_text"][:80]
            if uid in seen_ids:
                continue
            seen_ids.add(uid)
            results.append(norm)
            kept += 1
        print(f"           tenuti={kept} data_vecchia={skipped_date} neg_kw={skipped_neg} vuoti={skipped_empty}")

    print(f"\n  Totale {display}: {len(results)} commenti unici")

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  [OK] → {out_file}")

print("\n[DONE] Reddit scraping completato.")
