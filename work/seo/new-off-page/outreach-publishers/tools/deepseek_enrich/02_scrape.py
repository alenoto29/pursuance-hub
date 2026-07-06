"""Scrape author pages for every target (free, no API cost).

Per target: use known author_page or discover it, scrape recent articles + bio.
If scraping yields nothing, fall back to the April articles already saved in
entities/*.json so DeepSeek still has source text to work with.

Resumable: one file per target in .tmp/dse/scraped/. Re-running skips done files.
Domain-aware throttle so we never hammer one publisher.

    python3 tools/deepseek_enrich/02_scrape.py                 # all targets
    python3 tools/deepseek_enrich/02_scrape.py --limit 10       # test
    python3 tools/deepseek_enrich/02_scrape.py --workers 6
    python3 tools/deepseek_enrich/02_scrape.py --force          # re-scrape done
"""
from __future__ import annotations
import argparse
import json
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

from _lib import (TARGETS_FILE, SCRAPED_DIR, ENTITIES_DIR, atomic_write_json,
                  safe_name, log_error, try_discover_author_page, fetch_page,
                  extract_articles, extract_bio, slugify)

DELAY = 1.5                       # seconds between hits on the same domain
_domain_last: dict[str, float] = defaultdict(float)
_domain_locks: dict[str, threading.Lock] = defaultdict(threading.Lock)

# DuckDuckGo free web search — rate-limit sensitive, so spaced globally.
WEB_DELAY = 0.8
_web_lock = threading.Lock()
_web_last = [0.0]
REGION = {"IT": "it-it", "ES": "es-es", "FR": "fr-fr", "UK": "uk-en", "PT": "pt-pt"}


def web_search(name: str, publisher: str, market: str, n: int = 6) -> list[dict]:
    """Free DuckDuckGo search for the journalist across the whole web.
    Returns [{title, snippet, url}]. Globally throttled, never raises."""
    try:
        from ddgs import DDGS
    except Exception:                                       # noqa: BLE001
        return []
    with _web_lock:
        wait = WEB_DELAY - (time.monotonic() - _web_last[0])
        if wait > 0:
            time.sleep(wait)
        _web_last[0] = time.monotonic()
    q = f'{name} {publisher} giornalista OR periodista OR journaliste'
    try:
        hits = DDGS().text(q, max_results=n, region=REGION.get(market, "wt-wt"))
    except Exception:                                       # noqa: BLE001
        return []
    out = []
    for h in hits or []:
        out.append({"title": (h.get("title") or "")[:160],
                    "snippet": (h.get("body") or "")[:300],
                    "url": h.get("href") or h.get("url") or ""})
    return out


def harvest_socials(web_results: list[dict]) -> dict:
    """Pull a linkedin/twitter URL out of web results if present."""
    soc = {}
    for r in web_results:
        u = (r.get("url") or "").lower()
        if "linkedin.com/in/" in u and "linkedin" not in soc:
            soc["linkedin"] = r["url"]
        if ("twitter.com/" in u or "x.com/" in u) and "twitter" not in soc:
            soc["twitter"] = r["url"]
    return soc


def _april_fallback() -> dict:
    """Index April-scraped articles/bio from entities/*.json by journalist id
    (email lowercased, else name-slug)."""
    idx = {}
    for path in ENTITIES_DIR.rglob("*.json"):
        try:
            ent = json.loads(path.read_text(encoding="utf-8"))
        except Exception:                                   # noqa: BLE001
            continue
        for jid, j in (ent.get("journalists") or {}).items():
            enr = j.get("enrichment") or {}
            arts = enr.get("recent_articles") or []
            if not arts:
                continue
            email = (j.get("email") or "").strip().lower()
            key = email or jid
            idx[key] = {"articles": arts, "bio": enr.get("bio", "")}
    return idx


def _throttle(domain: str):
    with _domain_locks[domain]:
        wait = DELAY - (time.monotonic() - _domain_last[domain])
        if wait > 0:
            time.sleep(wait)
        _domain_last[domain] = time.monotonic()


def scrape_one(t: dict, fallback: dict, force: bool) -> str:
    out_path = SCRAPED_DIR / f"{safe_name(t['id'])}.json"
    if out_path.exists() and not force:
        return "skip"

    domain = (t.get("domain") or "").lower()
    rec = {"id": t["id"], "name": f"{t['first_name']} {t['last_name']}",
           "publisher": t.get("publisher"), "domain": domain,
           "market": t.get("market"), "dr": t.get("dr"),
           "topics_csv": t.get("topics") or [], "main_topic": t.get("main_topic"),
           "scraped_at": datetime.now(timezone.utc).isoformat()[:19],
           "author_page": "", "bio": "", "articles": [], "source": "",
           "web_results": [], "linkedin": "", "twitter": ""}

    try:
        author = (t.get("author_page") or "").strip()
        if not author:
            _throttle(domain)
            author = try_discover_author_page(domain, t["first_name"], t["last_name"]) or ""

        if author:
            _throttle(domain)
            soup = fetch_page(author)
            if soup:
                rec["author_page"] = author
                rec["articles"] = extract_articles(soup, author)
                rec["bio"] = extract_bio(soup)
                rec["source"] = "scrape" if rec["articles"] else "scrape_empty"

        # Free web search across the whole web (not just the publisher domain)
        rec["web_results"] = web_search(rec["name"], rec.get("publisher") or "",
                                        rec.get("market") or "")
        soc = harvest_socials(rec["web_results"])
        rec["linkedin"], rec["twitter"] = soc.get("linkedin", ""), soc.get("twitter", "")

        if not rec["articles"]:                             # fallback to April data
            fb = fallback.get(t["id"])
            if fb and fb["articles"]:
                rec["articles"] = fb["articles"]
                rec["bio"] = rec["bio"] or fb.get("bio", "")
                rec["source"] = "april_entities"

        if not rec["source"] and rec["web_results"]:
            rec["source"] = "web"

        atomic_write_json(out_path, rec)
        has_source = bool(rec["articles"] or rec["web_results"])
        return "ok" if has_source else "empty"
    except Exception as e:                                  # noqa: BLE001
        log_error("scrape", t["id"], type(e).__name__, str(e)[:120])
        atomic_write_json(out_path, rec)                    # write empty so we don't retry forever
        return "fail"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    targets = json.loads(TARGETS_FILE.read_text(encoding="utf-8"))
    if args.limit:
        targets = targets[:args.limit]
    SCRAPED_DIR.mkdir(parents=True, exist_ok=True)

    fallback = _april_fallback()
    print(f"targets={len(targets)} workers={args.workers} april_fallback_index={len(fallback)}")

    stats = defaultdict(int)
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(scrape_one, t, fallback, args.force): t for t in targets}
        for fut in as_completed(futs):
            stats[fut.result()] += 1
            done += 1
            if done % 25 == 0:
                ts = datetime.now(timezone.utc).isoformat()[:19]
                print(f"[{ts}] {done}/{len(targets)} {dict(stats)}", flush=True)

    print(f"\nDONE scrape: {dict(stats)}")
    print(f"  ok={stats['ok']} (articles found)  empty={stats['empty']} (no source)  "
          f"skip={stats['skip']}  fail={stats['fail']}")


if __name__ == "__main__":
    main()
