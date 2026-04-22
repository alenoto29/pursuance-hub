"""
02b_scrape_youtube_positive.py
Booster commenti YouTube con query positive-bias (non sovrascrive youtube.json).
Scrive raw_data/{supplier}/youtube_positive.json — 06_clean.py lo merge auto.

Usage:
  python3 scripts/02b_scrape_youtube_positive.py
  python3 scripts/02b_scrape_youtube_positive.py --supplier plenitude
  python3 scripts/02b_scrape_youtube_positive.py --videos-per-kw 8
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

POSITIVE_SUFFIXES = [
    "conviene", "ottimo", "soddisfatto", "consiglio", "esperienza positiva",
    "migliore offerta", "risparmio con", "contento di", "promosso",
    "buona assistenza", "tariffa conveniente"
]

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--videos-per-kw", type=int, default=5)
parser.add_argument("--max-comments-per-video", type=int, default=50)
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)


def contains_negative(text, neg_keywords):
    text_lower = text.lower()
    for kw in neg_keywords:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', text_lower):
            return True
    return False


def search_videos(query, n):
    ydl_opts = {"extract_flat": True, "quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(f"ytsearch{n}:{query}", download=False)
    entries = result.get("entries") or []
    out = []
    for e in entries:
        vid_id = e.get("id") or e.get("url", "")
        if not vid_id:
            continue
        out.append({
            "url": f"https://www.youtube.com/watch?v={vid_id}" if not vid_id.startswith("http") else vid_id,
            "title": e.get("title", ""),
            "channel": e.get("channel") or e.get("uploader", ""),
        })
    return out


def get_comments(url, max_c):
    ydl_opts = {
        "getcomments": True,
        "extractor_args": {"youtube": {"max_comments": [str(max_c), str(max_c), "0", "0"]}},
        "skip_download": True,
        "quiet": True,
        "no_warnings": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        return info.get("comments") or []
    except Exception as e:
        print(f"       [ERR] {e}")
        return []


for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}\n[{display}] positive booster")

    out_dir = ROOT / "raw_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "youtube_positive.json"

    # Dedup: escludi comment_ids già presenti in youtube.json
    existing_ids = set()
    existing_file = out_dir / "youtube.json"
    if existing_file.exists():
        for c in json.loads(existing_file.read_text()):
            existing_ids.add(c.get("raw_id"))
        print(f"  (dedup vs {len(existing_ids)} commenti esistenti in youtube.json)")

    neg_kws = supplier_cfg.get("keywords_negative", [])
    brand = supplier_cfg["display_name"]

    # Costruisci query positive-bias
    queries = [f"{brand} {suffix}" for suffix in POSITIVE_SUFFIXES]
    queries += [f"recensione positiva {brand}", f"perché {brand} conviene"]

    results = []
    seen_videos = set()
    seen_ids = set()

    for kw in queries:
        print(f"\n  [search] '{kw}'")
        videos = search_videos(kw, args.videos_per_kw)
        print(f"           → {len(videos)} video")

        for v in videos:
            url, title = v["url"], v["title"]
            if url in seen_videos:
                continue
            if contains_negative(title, neg_kws):
                continue
            seen_videos.add(url)

            raw = get_comments(url, args.max_comments_per_video)
            kept = 0
            for c in raw:
                if c.get("parent", "root") != "root":
                    continue
                text = (c.get("text") or "").strip()
                if not text:
                    continue
                if contains_negative(text, neg_kws):
                    continue
                ts = c.get("timestamp")
                pub = datetime.fromtimestamp(ts, tz=timezone.utc) if ts else None
                if pub and pub < CUTOFF:
                    continue
                uid = c.get("id") or f"{url}_{text[:60]}"
                rid = f"yt_{uid}"
                if rid in existing_ids or uid in seen_ids:
                    continue
                seen_ids.add(uid)
                results.append({
                    "raw_id": rid,
                    "raw_text": text,
                    "raw_author": c.get("author", ""),
                    "raw_date": pub.isoformat() if pub else None,
                    "raw_url": url,
                    "raw_context": {"video_title": title, "channel": v["channel"],
                                    "likes": c.get("like_count", 0), "query": kw, "bias": "positive"},
                    "supplier": supplier_key,
                    "platform": "youtube",
                })
                kept += 1
            print(f"    '{title[:55]}': {kept} nuovi")

    out_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n  [OK] {len(results)} commenti positive-bias → {out_file}")

print("\n[DONE] YouTube positive booster. Poi: python3 scripts/06_clean.py")
