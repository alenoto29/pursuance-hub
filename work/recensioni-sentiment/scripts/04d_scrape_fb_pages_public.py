"""
04d_scrape_fb_pages_public.py
Scrape pagine FB pubbliche ufficiali fornitori SENZA cookie.
Usa apify/facebook-comments-scraper con viewOption=RANKED_THREADED
per bias verso commenti "top" (tendono positivi su brand pages).

Page candidate multiple per fornitore (fallback se primaria privata).

Output: raw_data/{supplier}/facebook_pages.json (merged da tutte le pagine)

Usage:
  python3 scripts/04d_scrape_fb_pages_public.py
  python3 scripts/04d_scrape_fb_pages_public.py --supplier plenitude
  python3 scripts/04d_scrape_fb_pages_public.py --max-comments 500
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

TOKEN = os.getenv("FACEBOOK_API_KEY") or os.getenv("APIFY_TOKEN")
if not TOKEN:
    sys.exit("ERROR: FACEBOOK_API_KEY o APIFY_TOKEN mancante")

# Candidate pages per fornitore (ordine: primaria → fallback).
# Pagine testate: eniplenitude OK. EnelEnergia + irenmercato privati da Apify.
# Aggiunta varianti note brand che spesso sono public.
PAGES = {
    "enel": [
        "https://www.facebook.com/EnelEnergia",
        "https://www.facebook.com/enel",
        "https://www.facebook.com/EnelItalia",
    ],
    "plenitude": [
        "https://www.facebook.com/eniplenitude",
        "https://www.facebook.com/plenitudegroup",
    ],
    "iren": [
        "https://www.facebook.com/irenmercato",
        "https://www.facebook.com/GruppoIren",
        "https://www.facebook.com/irenluceegas",
    ],
}

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(PAGES.keys()))
parser.add_argument("--max-comments", type=int, default=300,
                    help="Max commenti per pagina (default 300)")
parser.add_argument("--view", choices=["RANKED_THREADED", "RECENT_ACTIVITY", "RANKED_UNFILTERED"],
                    default="RANKED_THREADED")
args = parser.parse_args()

client = ApifyClient(TOKEN)
suppliers = [args.supplier] if args.supplier else list(PAGES.keys())


def scrape_page(url: str, max_comments: int) -> list:
    print(f"  [RUN] {url} (max {max_comments}, view={args.view})")
    try:
        run = client.actor("apify/facebook-comments-scraper").start(run_input={
            "startUrls": [{"url": url}],
            "resultsLimit": max_comments,
            "includeNestedComments": False,
            "viewOption": args.view,
        })
        run_id = run["id"]
        start = time.time()
        while True:
            r = client.run(run_id).get()
            status = r["status"]
            elapsed = int(time.time() - start)
            if elapsed % 30 == 0 or status != "RUNNING":
                print(f"    t={elapsed}s status={status}")
            if status in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED_OUT"):
                break
            if elapsed > 900:
                print(f"    [ERR] timeout")
                return []
            time.sleep(15)
        if status != "SUCCEEDED":
            print(f"    [ERR] {status} — probabile pagina privata / blocco")
            return []
        items = list(client.dataset(r["defaultDatasetId"]).iterate_items())
        cu = r.get("stats", {}).get("computeUnits", 0)
        print(f"    [OK] {len(items)} commenti, CU={cu:.4f} (~${cu*0.2:.3f})")
        return items
    except Exception as e:
        print(f"    [ERR] {e}")
        return []


for supplier in suppliers:
    print(f"\n{'='*55}\n[{supplier.upper()}]")
    out_dir = ROOT / "raw_data" / supplier
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "facebook_pages.json"

    all_items = []
    seen_ids = set()

    for url in PAGES[supplier]:
        items = scrape_page(url, args.max_comments)
        for c in items:
            cid = str(c.get("commentId") or c.get("id") or "")
            if cid and cid not in seen_ids:
                seen_ids.add(cid)
                all_items.append(c)
        if all_items:
            # Se già molti commenti, stop — risparmiamo credits
            if len(all_items) >= args.max_comments:
                print(f"  [STOP] raggiunti {len(all_items)} unici, basta")
                break

    # Normalizza
    normalized = []
    for c in all_items:
        text = (c.get("text") or c.get("comment") or "").strip()
        if not text:
            continue
        normalized.append({
            "raw_id": f"fbpage_{c.get('commentId') or c.get('id')}",
            "raw_text": text,
            "raw_author": (c.get("profileName") or c.get("authorName") or c.get("name") or ""),
            "raw_date": str(c.get("date") or c.get("datetime") or c.get("timestamp") or ""),
            "raw_url": c.get("postUrl") or c.get("facebookUrl") or "",
            "raw_context": {"title": f"FB page: {supplier}"},
            "platform": "facebook_page",
        })

    out_file.write_text(json.dumps(normalized, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {supplier}: {len(normalized)} commenti → {out_file}")

print("\n[DONE] FB pages public scrape.")
print("Prossimo: python3 scripts/06_clean.py")
