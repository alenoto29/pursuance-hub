"""
12_scrape_curated_urls.py
Scrapa Reddit + YouTube partendo da URL curati (CSV da Kimi/DeepSeek).
Usa Apify startUrls (no search) per Reddit + yt-dlp per YouTube.

Input:
  external_scraping/url_curation_*.csv   (1+ file)
Filtra: relevance ∈ {high, mid} (skip low senza verifica)

Output (append-mode — non sovrascrive):
  raw_data/{supplier}/reddit_urls.json
  raw_data/{supplier}/youtube_urls.json

Usage:
  python3 scripts/12_scrape_curated_urls.py                    # tutti i CSV in external_scraping/
  python3 scripts/12_scrape_curated_urls.py --supplier sorgenia
  python3 scripts/12_scrape_curated_urls.py --skip-yt          # solo Reddit
  python3 scripts/12_scrape_curated_urls.py --skip-reddit      # solo YT
  python3 scripts/12_scrape_curated_urls.py --include-low      # include relevance=low
"""

import argparse
import csv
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

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--csv", default=None, help="path specifico CSV (default: tutti url_curation_*.csv)")
parser.add_argument("--skip-yt", action="store_true")
parser.add_argument("--skip-reddit", action="store_true")
parser.add_argument("--include-low", action="store_true")
parser.add_argument("--max-comments-reddit", type=int, default=20)
parser.add_argument("--max-comments-yt", type=int, default=50)
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
EXTERNAL_DIR = ROOT / "external_scraping"


def load_curation_rows():
    """Merge tutti i CSV url_curation_*.csv (kimi, deepseek, ecc.). Dedup su url."""
    csv_files = (
        [Path(args.csv)] if args.csv
        else sorted(EXTERNAL_DIR.glob("url_curation_*.csv"))
    )
    rows = []
    seen_urls = set()
    for fp in csv_files:
        if not fp.exists():
            print(f"[WARN] {fp} non esiste, skip")
            continue
        with fp.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                url = (r.get("url") or "").strip()
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)
                rows.append(r)
        print(f"  Caricato {fp.name}: {len([r for r in rows])} totale dopo dedup")
    return rows


def parse_iso(s):
    if not s:
        return None
    try:
        s = s.replace("Z", "+00:00")
        return datetime.fromisoformat(s)
    except Exception:
        return None


# ════════════════════════════════════════════════════════
# REDDIT via Apify startUrls
# ════════════════════════════════════════════════════════

def scrape_reddit_urls(urls, max_comments):
    if not APIFY_TOKEN:
        print("[ERR] APIFY_TOKEN mancante, skip Reddit")
        return []
    client = ApifyClient(APIFY_TOKEN)
    print(f"  [Apify] {len(urls)} URL Reddit, maxComments={max_comments}")
    run = client.actor("trudax/reddit-scraper-lite").call(run_input={
        "startUrls": [{"url": u} for u in urls],
        "type": "comments",
        "maxComments": max_comments,
        "maxPostCount": 1,
        "scrollTimeout": 60,
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"  [Apify] → {len(items)} raw items")
    return items


def normalize_reddit(item, supplier_key, source_url, source_title):
    text = (item.get("body") or item.get("title") or "").strip()
    if not text:
        return None
    post_date = parse_iso(item.get("createdAt") or item.get("created_utc"))
    if post_date and post_date < CUTOFF:
        return None
    return {
        "raw_id": item.get("id", ""),
        "raw_text": text,
        "raw_author": item.get("authorName") or item.get("author", ""),
        "raw_date": post_date.isoformat() if post_date else None,
        "raw_url": item.get("url", ""),
        "raw_context": {
            "title": item.get("title", "") or source_title,
            "subreddit": item.get("communityName", ""),
            "score": item.get("score", 0),
            "type": item.get("dataType", "comment"),
            "query": f"curated_url:{source_url}",
        },
        "supplier": supplier_key,
        "platform": "reddit",
    }


# ════════════════════════════════════════════════════════
# YOUTUBE via yt-dlp
# ════════════════════════════════════════════════════════

def scrape_yt_url(url, max_comments):
    try:
        import yt_dlp
    except ImportError:
        print("[ERR] yt_dlp non installato, skip YT")
        return None, []
    ydl_opts = {
        "getcomments": True,
        "extractor_args": {
            "youtube": {
                "max_comments": [str(max_comments), str(max_comments), "0", "0"],
            }
        },
        "skip_download": True,
        "quiet": True,
        "no_warnings": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        return info.get("title", ""), info.get("comments") or []
    except Exception as e:
        print(f"       [YT-ERR] {url}: {e}")
        return None, []


def normalize_yt(comment, supplier_key, video_url, video_title):
    text = (comment.get("text") or "").strip()
    if not text:
        return None
    ts = comment.get("timestamp")
    pub_date = datetime.fromtimestamp(ts, tz=timezone.utc) if ts else None
    if pub_date and pub_date < CUTOFF:
        return None
    return {
        "raw_id": comment.get("id", ""),
        "raw_text": text,
        "raw_author": comment.get("author", ""),
        "raw_date": pub_date.isoformat() if pub_date else None,
        "raw_url": f"{video_url}&lc={comment.get('id', '')}",
        "raw_context": {
            "video_title": video_title,
            "video_url": video_url,
            "query": f"curated_url:{video_url}",
        },
        "supplier": supplier_key,
        "platform": "youtube",
    }


# ════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════

def main():
    rows = load_curation_rows()
    if not rows:
        sys.exit("[ERR] Nessun URL caricato.")

    if args.supplier:
        rows = [r for r in rows if r["supplier"] == args.supplier]
        print(f"  Filtro --supplier {args.supplier}: {len(rows)} URL")

    if not args.include_low:
        rows = [r for r in rows if r.get("relevance", "").lower() in ("high", "mid")]
        print(f"  Filtro relevance high+mid: {len(rows)} URL")

    # Group by supplier + source
    grouped = {}
    for r in rows:
        s = r["supplier"]
        st = r["source_type"]
        grouped.setdefault((s, st), []).append(r)

    # Reddit batch (per supplier)
    if not args.skip_reddit:
        for (supplier, source_type), urls in sorted(grouped.items()):
            if source_type != "reddit":
                continue
            print(f"\n{'='*55}\n[{supplier}] Reddit URLs: {len(urls)}")
            url_list = [r["url"] for r in urls]
            items = scrape_reddit_urls(url_list, args.max_comments_reddit)
            normalized = []
            for it in items:
                # match URL back: look for parent post URL hint
                src_url = it.get("postUrl") or ""
                src_title = it.get("postTitle") or ""
                # fallback: use first url from input
                if not src_url and url_list:
                    src_url = url_list[0]
                norm = normalize_reddit(it, supplier, src_url, src_title)
                if norm:
                    normalized.append(norm)
            print(f"  → {len(normalized)} normalizzati")

            out = ROOT / "raw_data" / supplier / "reddit_urls.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            existing = []
            if out.exists():
                existing = json.loads(out.read_text(encoding="utf-8"))
            seen_ids = {x.get("raw_id") for x in existing if x.get("raw_id")}
            merged = existing + [n for n in normalized if n["raw_id"] not in seen_ids]
            out.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"  [OK] → {out} ({len(merged)} totali, +{len(merged)-len(existing)} nuovi)")

    # YouTube (per URL singolo)
    if not args.skip_yt:
        for (supplier, source_type), urls in sorted(grouped.items()):
            if source_type != "youtube":
                continue
            print(f"\n{'='*55}\n[{supplier}] YouTube URLs: {len(urls)}")
            normalized = []
            for r in urls:
                video_url = r["url"]
                title, comments = scrape_yt_url(video_url, args.max_comments_yt)
                if title is None:
                    continue
                kept_count = 0
                for c in comments:
                    norm = normalize_yt(c, supplier, video_url, title or r.get("title", ""))
                    if norm:
                        normalized.append(norm)
                        kept_count += 1
                print(f"  {video_url}: {kept_count} commenti")

            out = ROOT / "raw_data" / supplier / "youtube_urls.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            existing = []
            if out.exists():
                existing = json.loads(out.read_text(encoding="utf-8"))
            seen_ids = {x.get("raw_id") for x in existing if x.get("raw_id")}
            merged = existing + [n for n in normalized if n["raw_id"] not in seen_ids]
            out.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"  [OK] → {out} ({len(merged)} totali, +{len(merged)-len(existing)} nuovi)")


if __name__ == "__main__":
    main()
