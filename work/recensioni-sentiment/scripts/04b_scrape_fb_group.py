"""
04b_scrape_fb_group.py
Scrapa post da gruppi Facebook pubblici via apify/facebook-groups-scraper,
poi filtra per menzione fornitori (match testo post).

Output:
  raw_data/fb_groups/{group_slug}_posts.json         (tutti i post raw)
  raw_data/fb_groups/{group_slug}_filtered.json      (solo post con match supplier)
  .tmp/fb_group_run_{group_slug}.json                (runId per ripresa)

Step successivo: 04c alimenta apify/facebook-comments-scraper con gli URL
presenti in _filtered.json.

Usage:
  python3 scripts/04b_scrape_fb_group.py --group-url https://www.facebook.com/groups/646911158703981/ --max-posts 500
  python3 scripts/04b_scrape_fb_group.py --resume <runId>
"""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from apify_client import ApifyClient
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

TOKEN = os.getenv("FACEBOOK_API_KEY") or os.getenv("APIFY_TOKEN")
if not TOKEN:
    sys.exit("ERROR: FACEBOOK_API_KEY o APIFY_TOKEN mancante in .env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--group-url", help="URL gruppo FB (es. https://www.facebook.com/groups/646911158703981/)")
parser.add_argument("--max-posts", type=int, default=500)
parser.add_argument("--resume", help="runId esistente da cui recuperare dataset")
parser.add_argument("--extra-keywords", nargs="*", default=[],
                    help="Keyword extra per filtro (oltre ai fornitori in config)")
args = parser.parse_args()

client = ApifyClient(TOKEN)


def group_slug(url: str) -> str:
    path = urlparse(url).path.strip("/")
    return path.split("/")[-1] if path else "unknown"


def run_scrape(group_url: str, max_posts: int) -> str:
    print(f"[RUN] facebook-groups-scraper → {group_url} (max {max_posts})")
    run = client.actor("apify/facebook-groups-scraper").start(
        run_input={
            "startUrls": [{"url": group_url}],
            "resultsLimit": max_posts,
        },
    )
    run_id = run["id"]
    print(f"[RUN] runId={run_id} status={run['status']}")
    return run_id


def wait_run(run_id: str, timeout: int = 1800) -> dict:
    start = time.time()
    while time.time() - start < timeout:
        r = client.run(run_id).get()
        status = r["status"]
        elapsed = int(time.time() - start)
        print(f"[WAIT] t={elapsed}s status={status} stats={r.get('stats', {}).get('inputBodyLen', '?')}")
        if status in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED_OUT"):
            return r
        time.sleep(15)
    raise TimeoutError(f"Run {run_id} non concluso in {timeout}s")


def fetch_items(dataset_id: str) -> list:
    return list(client.dataset(dataset_id).iterate_items())


def build_keyword_set() -> dict:
    """Costruisce mapping supplier → regex compilata (match case-insensitive)."""
    per_supplier = {}
    for key, cfg in config["suppliers"].items():
        kws = cfg.get("keywords_positive", []) + [cfg["display_name"]]
        # normalizza: solo parole chiave "distintive" (nome fornitore, non frasi generiche)
        tokens = set()
        for kw in kws:
            # prendi solo token > 3 chars che includono il nome del fornitore
            for t in kw.split():
                if len(t) > 3 and t.lower() not in ("bolletta", "offerta", "recensione", "opinioni", "contratto", "mercato", "cambiare", "assistenza", "clienti", "libero"):
                    tokens.add(t.lower())
        per_supplier[key] = tokens
    # aggiungi extra keywords come "altro"
    if args.extra_keywords:
        per_supplier["_extra"] = {k.lower() for k in args.extra_keywords}
    return per_supplier


def filter_posts(items: list, kw_map: dict) -> tuple[list, dict]:
    filtered = []
    counts = {k: 0 for k in kw_map}
    counts["_none"] = 0
    for p in items:
        text = (p.get("text") or "") + " " + (p.get("title") or "")
        # include attachments text + ocrText
        for att in p.get("attachments") or []:
            text += " " + (att.get("ocrText") or "")
        text_l = text.lower()
        matched = []
        for supplier, tokens in kw_map.items():
            if any(tok in text_l for tok in tokens):
                matched.append(supplier)
                counts[supplier] += 1
        if matched:
            filtered.append({
                "post_url": p.get("url"),
                "post_id": p.get("legacyId") or p.get("id"),
                "text": (p.get("text") or "")[:500],
                "date": p.get("time"),
                "author": (p.get("user") or {}).get("name"),
                "top_reactions": p.get("topReactionsCount"),
                "comments_count_raw": p.get("commentsCount"),
                "matched_suppliers": matched,
                "ocr_snippet": (p.get("attachments") or [{}])[0].get("ocrText", "")[:300] if p.get("attachments") else "",
            })
        else:
            counts["_none"] += 1
    return filtered, counts


def main():
    group_url = args.group_url
    if not group_url and not args.resume:
        sys.exit("ERROR: servire --group-url o --resume")

    out_dir = ROOT / "raw_data" / "fb_groups"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)

    if args.resume:
        run_id = args.resume
        print(f"[RESUME] runId={run_id}")
    else:
        run_id = run_scrape(group_url, args.max_posts)
        (tmp_dir / f"fb_group_run.json").write_text(json.dumps({"runId": run_id, "groupUrl": group_url}))

    run = wait_run(run_id)
    if run["status"] != "SUCCEEDED":
        sys.exit(f"[ERR] run status={run['status']}")

    items = fetch_items(run["defaultDatasetId"])
    slug = group_slug(group_url or run.get("options", {}).get("startUrls", [{}])[0].get("url", ""))
    raw_file = out_dir / f"{slug}_posts.json"
    raw_file.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {len(items)} post raw → {raw_file}")

    kw_map = build_keyword_set()
    print(f"[KW] supplier tokens: { {k: sorted(v) for k, v in kw_map.items()} }")

    filtered, counts = filter_posts(items, kw_map)
    filt_file = out_dir / f"{slug}_filtered.json"
    filt_file.write_text(json.dumps(filtered, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {len(filtered)} post match → {filt_file}")
    print(f"[STATS] per supplier: {json.dumps(counts, indent=2)}")

    # stats costi Apify
    stats = run.get("stats", {})
    cu = stats.get("computeUnits") or 0
    print(f"[COST] computeUnits={cu:.4f} (~${cu * 0.2:.3f} @ FREE tier price)")


if __name__ == "__main__":
    main()
