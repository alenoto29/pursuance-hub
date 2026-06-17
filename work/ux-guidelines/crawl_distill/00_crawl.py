"""00 — bounded incremental crawl of the 3 approved UX sources.

Seed -> 1-hop same-domain links -> fetch (skip URLs already in .crawl_cache/).
Cache key = SHA1(url). Each cache file: {url, text, content_hash}. text = crawl4ai
markdown (clean prose for distill). Re-run = ~0 fetches (D6).

  python3 00_crawl.py            # incremental (serve cache, fetch only new)
  python3 00_crawl.py --no-cache # bypass cache, refetch everything

Writes .tmp/harvest_log.json: urls_in, fetched, cache_hits, skipped_bounds, dropped.
Requires: crawl4ai + playwright chromium (see ../CLAUDE.md). Import-only is not enough.
"""
import argparse
import asyncio
import json
from urllib.parse import urljoin, urlparse

from config import (CACHE_DIR, TMP, SEEDS, PER_SITE_CAP, SAME_DOMAIN_ONLY,
                    cache_path, content_hash)


def _domain(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


async def _fetch(crawler, url):
    """Return (text, raw_html) or (None, None) on failure."""
    from crawl4ai import CacheMode
    try:
        res = await crawler.arun(url=url, cache_mode=CacheMode.BYPASS)
        if res and res.success:
            text = (getattr(res, "markdown", None) or res.cleaned_html or res.html or "")
            if text:
                return str(text), (res.html or "")
    except Exception:
        pass
    return None, None


def _extract_links(html: str, base: str):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html or "", "lxml")
    out = []
    for a in soup.find_all("a", href=True):
        u = urljoin(base, a["href"]).split("#")[0].rstrip("/")
        if u.startswith("http"):
            out.append(u)
    return out


async def crawl(use_cache: bool):
    from crawl4ai import AsyncWebCrawler
    log = {"urls_in": 0, "fetched": 0, "cache_hits": 0, "skipped_bounds": 0, "dropped": []}
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    async with AsyncWebCrawler(verbose=False) as crawler:
        for seed in SEEDS:
            seed_dom = _domain(seed)
            # hop 0: seed page (always needed to discover links; cache-served if present)
            seed_text, seed_html = await _serve_or_fetch(crawler, seed, use_cache, log)
            if seed_html is None and seed_text is None:
                log["dropped"].append({"url": seed, "reason": "seed fetch failed"})
                continue

            # hop 1: same-domain links off the seed, capped
            links = _extract_links(seed_html or "", seed)
            if SAME_DOMAIN_ONLY:
                links = [u for u in links if _domain(u) == seed_dom]
            seen, queue = {seed}, []
            for u in links:
                if u not in seen:
                    seen.add(u); queue.append(u)
            if len(queue) > PER_SITE_CAP:
                log["skipped_bounds"] += len(queue) - PER_SITE_CAP
                queue = queue[:PER_SITE_CAP]

            for u in queue:
                await _serve_or_fetch(crawler, u, use_cache, log)

    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "harvest_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"crawl done: in={log['urls_in']} fetched={log['fetched']} "
          f"cache_hits={log['cache_hits']} skipped_bounds={log['skipped_bounds']} "
          f"dropped={len(log['dropped'])}")
    return log


async def _serve_or_fetch(crawler, url, use_cache, log):
    """Return (text, html). Serve text from cache; html only when freshly fetched."""
    log["urls_in"] += 1
    cp = cache_path(url)
    if use_cache and cp.exists():
        log["cache_hits"] += 1
        data = json.loads(cp.read_text(encoding="utf-8"))
        return data.get("text"), None          # cached: no html (links already followed once)
    text, html = await _fetch(crawler, url)
    if text is None:
        log["dropped"].append({"url": url, "reason": "fetch failed"})
        return None, None
    log["fetched"] += 1
    cp.write_text(json.dumps({"url": url, "text": text, "content_hash": content_hash(text)},
                             ensure_ascii=False), encoding="utf-8")
    return text, html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-cache", action="store_true", help="bypass disk cache, refetch all")
    args = ap.parse_args()
    asyncio.run(crawl(use_cache=not args.no_cache))


if __name__ == "__main__":
    main()
