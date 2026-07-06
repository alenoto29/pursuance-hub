"""
02_scrape_youtube.py
Scarica commenti YouTube per fornitore via yt-dlp (gratis, no API key).
Step A: ytsearch per keyword → video URLs
Step B: yt-dlp extract_info con getcomments → commenti per video
Output: raw_data/{supplier}/youtube.json

Usage:
    python3 scripts/02_scrape_youtube.py                     # tutti i fornitori
    python3 scripts/02_scrape_youtube.py --supplier enel     # uno solo
    python3 scripts/02_scrape_youtube.py --supplier enel --limit 3  # smoke test (3 video/keyword)
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
import yt_dlp

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--limit", type=int, default=None, help="Max video per keyword (smoke test)")
parser.add_argument("--force", action="store_true")
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
YT_CFG = config["platforms"]["youtube"]

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)


def contains_negative(text, neg_keywords):
    text_lower = text.lower()
    for kw in neg_keywords:
        pattern = r'\b' + re.escape(kw.lower()) + r'\b'
        if re.search(pattern, text_lower):
            return True
    return False


def search_videos(query, max_videos):
    """Cerca video YouTube per keyword, ritorna lista di {url, title, channel}."""
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(f"ytsearch{max_videos}:{query}", download=False)
    entries = result.get("entries") or []
    videos = []
    for e in entries:
        vid_id = e.get("id") or e.get("url", "")
        if not vid_id:
            continue
        videos.append({
            "url": f"https://www.youtube.com/watch?v={vid_id}" if not vid_id.startswith("http") else vid_id,
            "title": e.get("title", ""),
            "channel": e.get("channel") or e.get("uploader", ""),
        })
    return videos


def get_comments(video_url, max_comments):
    """Scarica commenti top-level di un video via yt-dlp."""
    ydl_opts = {
        "getcomments": True,
        "extractor_args": {
            "youtube": {
                # [max_comments, max_parents, max_replies, max_replies_per_thread]
                "max_comments": [str(max_comments), str(max_comments), "0", "0"],
            }
        },
        "skip_download": True,
        "quiet": True,
        "no_warnings": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
        return info.get("comments") or []
    except Exception as e:
        print(f"       [ERR] {e}")
        return []


for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[{display}]")

    out_dir = ROOT / "raw_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "youtube.json"

    if out_file.exists() and not args.force:
        print(f"[SKIP] {out_file} esiste — usa --force per ri-scrapare")
        continue

    neg_kws = supplier_cfg.get("keywords_negative", [])
    max_per_kw = args.limit if args.limit else YT_CFG["max_videos_per_keyword"]
    max_comments = YT_CFG["max_comments_per_video"]

    results = []
    seen_video_urls = set()
    seen_comment_ids = set()

    for kw in supplier_cfg["keywords_positive"]:
        print(f"\n  [search] '{kw}'")
        videos = search_videos(kw, max_per_kw)
        print(f"           → {len(videos)} video trovati")

        for v in videos:
            url = v["url"]
            title = v["title"]

            if url in seen_video_urls:
                continue
            if contains_negative(title, neg_kws):
                print(f"    [skip neg] '{title[:55]}'")
                continue
            seen_video_urls.add(url)

            print(f"    → '{title[:55]}'")
            raw_comments = get_comments(url, max_comments)
            kept = skipped_neg = skipped_date = 0

            for c in raw_comments:
                # top-level only (parent == "root")
                if c.get("parent", "root") != "root":
                    continue

                text = (c.get("text") or "").strip()
                if not text:
                    continue
                if contains_negative(text, neg_kws):
                    skipped_neg += 1
                    continue

                ts = c.get("timestamp")
                pub_date = datetime.fromtimestamp(ts, tz=timezone.utc) if ts else None
                if pub_date and pub_date < CUTOFF:
                    skipped_date += 1
                    continue

                uid = c.get("id") or f"{url}_{text[:60]}"
                if uid in seen_comment_ids:
                    continue
                seen_comment_ids.add(uid)

                results.append({
                    "raw_id": f"yt_{uid}",
                    "raw_text": text,
                    "raw_author": c.get("author", ""),
                    "raw_date": pub_date.isoformat() if pub_date else None,
                    "raw_url": url,
                    "raw_context": {
                        "video_title": title,
                        "channel": v["channel"],
                        "likes": c.get("like_count", 0),
                        "query": kw,
                    },
                    "supplier": supplier_key,
                    "platform": "youtube",
                })
                kept += 1

            print(f"       {kept} tenuti, {skipped_neg} neg_kw, {skipped_date} fuori cutoff")

    print(f"\n  Totale {display}: {len(results)} commenti da {len(seen_video_urls)} video")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  [OK] → {out_file}")

print("\n[DONE] YouTube scraping completato.")
