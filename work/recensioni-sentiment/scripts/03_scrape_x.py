"""
03_scrape_x.py
Scrapa tweet italiani sui fornitori energia via twscrape (guest API, gratis).

Credenziali X in .env:
  X_USERNAME, X_EMAIL, X_PASSWORD

Output:
  raw_data/{supplier}/x.json

Usage:
  python3 scripts/03_scrape_x.py
  python3 scripts/03_scrape_x.py --supplier enel
"""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import twscrape

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

X_USERNAME = os.getenv("X_USERNAME")
X_EMAIL = os.getenv("X_EMAIL")
X_PASSWORD = os.getenv("X_PASSWORD")

if not all([X_USERNAME, X_EMAIL, X_PASSWORD]):
    sys.exit("ERROR: X_USERNAME, X_EMAIL, X_PASSWORD mancanti in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
args = parser.parse_args()

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)

x_cfg = config["platforms"]["x"]
MAX_PER_KW = x_cfg.get("max_results_per_keyword", 100)
CUTOFF_DATE = config["meta"]["cutoff_date"]  # "2024-04-19"


async def scrape_supplier(supplier_key, supplier_cfg, api):
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[X] {display}")

    out_dir = ROOT / "raw_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "x.json"

    if out_file.exists():
        print(f"  [SKIP] {out_file} già esistente — elimina per ri-scrapare")
        return

    kw_positive = supplier_cfg["keywords_positive"]
    kw_negative = supplier_cfg.get("keywords_negative", [])

    # Costruisci esclusioni: -"Enel X" -"Enel Green Power"
    neg_part = " ".join(f'-"{kw}"' for kw in kw_negative) if kw_negative else ""

    results = []
    seen_ids = set()

    for kw in kw_positive:
        query = f'"{kw}" lang:it since:{CUTOFF_DATE}'
        if neg_part:
            query += f" {neg_part}"

        print(f"  Query: {query[:90]}")
        count = 0

        try:
            async for tweet in api.search(query, limit=MAX_PER_KW):
                tweet_id = str(tweet.id)
                if tweet_id in seen_ids:
                    continue
                seen_ids.add(tweet_id)

                results.append({
                    "raw_id": f"x_{tweet_id}",
                    "raw_text": tweet.rawContent or "",
                    "raw_author": tweet.user.username if tweet.user else "",
                    "raw_date": tweet.date.isoformat() if tweet.date else "",
                    "raw_url": tweet.url or "",
                    "raw_context": {"query": kw},
                    "platform": "x",
                })
                count += 1
        except Exception as e:
            print(f"    [ERR] {e}")
            continue

        print(f"    → {count} tweet")

    out_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  [OK] {len(results)} tweet → {out_file}")


async def main():
    api = twscrape.API()
    X_AUTH_TOKEN = os.getenv("X_AUTH_TOKEN")
    X_CT0 = os.getenv("X_CT0")
    cookies = f"auth_token={X_AUTH_TOKEN}; ct0={X_CT0}" if X_AUTH_TOKEN and X_CT0 else None
    await api.pool.add_account(
        username=X_USERNAME,
        password=X_PASSWORD,
        email=X_EMAIL,
        email_password=X_PASSWORD,
        cookies=cookies,
    )
    await api.pool.login_all()

    for supplier_key, supplier_cfg in suppliers_to_run.items():
        await scrape_supplier(supplier_key, supplier_cfg, api)

    print("\n[DONE] Scraping X completato.")


asyncio.run(main())
