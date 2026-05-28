"""Step 09b — Fetch HTML live for each madre URL + extract body_outlinks.

Input:  data/luce-gas__*_map_v3.json  (inventory /luce-gas/*)
Output: data/cache_html/{md5}.html     (raw HTML cache, gitignored)
        data/body_outlinks_v2.json     = {"<madre_url>": ["<target_url>", ...]}

Strategy (spec F1 / Q12):
1. Derive madri = unique parent_url() for each /luce-gas/* page + HP
2. Fetch HTML with requests, thread pool 4 workers, 1 req/sec global rate limit
3. Cache on disk; skip re-fetch if < 7 days old (unless --force)
4. Parse: decode \\uXXXX unicode escapes → replace \\\" and \\/ → regex href → BS4 merge
5. Canonicalize all URLs via _sf_lib.canonicalize()

Note: uses requests (not aiohttp) because papernest.it blocks aiohttp TLS fingerprint.
"""
import argparse
import hashlib
import json
import re
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from _sf_lib import canonicalize, is_papernest
from _v2_lib import parent_url

ENTITY_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
CACHE_DIR = DATA_DIR / "cache_html"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
}
MAX_WORKERS = 4
RATE_PER_SEC = 1.0        # max 1 req/sec globally
CACHE_TTL_DAYS = 7
RETRY_MAX = 3
RETRY_BACKOFF = [1, 2, 4]  # seconds

HREF_RE = re.compile(r'href="(https?://www\.papernest\.it/[^"]+)"')
UNICODE_ESC_RE = re.compile(r'\\u([0-9a-fA-F]{4})')


# ─── Helpers ─────────────────────────────────────────────────────────────────

def url_to_cache_path(url: str) -> Path:
    h = hashlib.md5(url.encode()).hexdigest()
    return CACHE_DIR / f"{h}.html"


def descape(html: str) -> str:
    """Decode JSON-encoded unicode in HTML body (spec step 1).

    Handles: \\uXXXX unicode escapes (e.g. \\u003c → <), then \\" → ", \\/ → /
    """
    # Step 1: decode \\uXXXX unicode escapes
    html = UNICODE_ESC_RE.sub(lambda m: chr(int(m.group(1), 16)), html)
    # Step 2: unescape HTML entities and remaining JSON escapes
    return (
        html
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&amp;", "&")
        .replace("&quot;", '"')
        .replace('\\"', '"')
        .replace("\\/", "/")
    )


def extract_outlinks(html_raw: str) -> set[str]:
    """Parse links: regex on de-escaped HTML + BS4 fallback. Returns canonical papernest URLs."""
    html_de = descape(html_raw)

    # Regex pass on de-escaped HTML
    regex_links = set(HREF_RE.findall(html_de))

    # BS4 pass on de-escaped HTML
    try:
        soup = BeautifulSoup(html_de, "lxml")
        bs4_links: set[str] = set()
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if not href or href.startswith("#"):
                continue
            if href.startswith("/"):
                href = "https://www.papernest.it" + href
            if href.startswith("https://www.papernest.it/"):
                bs4_links.add(href)
    except Exception:
        bs4_links = set()

    merged = regex_links | bs4_links
    canonical: set[str] = set()
    for u in merged:
        try:
            c = canonicalize(u)
            if is_papernest(c):
                canonical.add(c)
        except Exception:
            pass
    return canonical


def is_cache_fresh(cache_path: Path) -> bool:
    if not cache_path.exists():
        return False
    mtime = datetime.fromtimestamp(cache_path.stat().st_mtime)
    return datetime.now() - mtime < timedelta(days=CACHE_TTL_DAYS)


# ─── Rate limiter (thread-safe) ───────────────────────────────────────────────

class RateLimiter:
    def __init__(self, rate: float = 1.0):
        self._rate = rate
        self._lock = threading.Lock()
        self._last = 0.0

    def acquire(self):
        with self._lock:
            now = time.monotonic()
            wait = (1.0 / self._rate) - (now - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()


# ─── Fetch single URL ─────────────────────────────────────────────────────────

def fetch_url(
    session: requests.Session,
    limiter: RateLimiter,
    url: str,
    force: bool,
) -> tuple[str, str | None, str | None]:
    """Return (url, html_or_None, error_or_None)."""
    cache_path = url_to_cache_path(url)

    if not force and is_cache_fresh(cache_path):
        html = cache_path.read_text(encoding="utf-8", errors="replace")
        return url, html, None

    limiter.acquire()

    for attempt in range(RETRY_MAX):
        try:
            resp = session.get(url, timeout=20)
            if resp.status_code in (429, 500, 502, 503, 504):
                if attempt < RETRY_MAX - 1:
                    time.sleep(RETRY_BACKOFF[attempt])
                    continue
                return url, None, f"HTTP {resp.status_code} after retries"
            if resp.status_code == 404:
                return url, None, "HTTP 404"
            html = resp.text
            cache_path.write_text(html, encoding="utf-8")
            return url, html, None
        except requests.exceptions.Timeout:
            if attempt < RETRY_MAX - 1:
                time.sleep(RETRY_BACKOFF[attempt])
                continue
            return url, None, "timeout after retries"
        except Exception as e:
            if attempt < RETRY_MAX - 1:
                time.sleep(RETRY_BACKOFF[attempt])
                continue
            return url, None, str(e)

    return url, None, "unknown error"  # unreachable


# ─── Derive madri ─────────────────────────────────────────────────────────────

def derive_madri() -> list[str]:
    """Collect unique parent_url() for all /luce-gas/* pages + HP."""
    luce_gas_maps = sorted(DATA_DIR.glob("luce-gas__*_map_v3.json"))
    root_map = DATA_DIR / "luce-gas___root_map_v3.json"
    map_files = luce_gas_maps + ([root_map] if root_map.exists() else [])

    madri: set[str] = {"https://www.papernest.it/"}  # HP always included
    for map_path in map_files:
        d = json.loads(map_path.read_text())
        for page in d["pages"]:
            pu = parent_url(page["url"])
            if pu and "papernest.it/luce-gas/" in pu:
                madri.add(pu)
    return sorted(madri)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Fetch madre HTML + extract body_outlinks")
    parser.add_argument("--force", action="store_true", help="Re-fetch even if cache is fresh")
    args = parser.parse_args()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    madri = derive_madri()
    total = len(madri)
    print(f"  madri to fetch: {total}")

    session = requests.Session()
    session.headers.update(HEADERS)
    limiter = RateLimiter(rate=RATE_PER_SEC)

    results: dict[str, list[str]] = {}
    errors: list[tuple[str, str]] = []
    done_count = 0
    lock = threading.Lock()

    def task(url):
        return fetch_url(session, limiter, url, args.force)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(task, url): url for url in madri}
        for future in as_completed(futures):
            url, html, err = future.result()
            with lock:
                done_count += 1
                n = done_count
            if err:
                errors.append((url, err))
                print(f"  [{n}/{total}] ERR  {url}: {err}")
            else:
                links = extract_outlinks(html)
                results[url] = sorted(links)
                print(f"  [{n}/{total}] OK   {url} ({len(links)} outlinks)")

    # Stats
    failed = len(errors)
    fail_pct = 100 * failed / total if total else 0
    print(f"\n  fetched: {total - failed}/{total} ({fail_pct:.1f}% failed)")
    if errors:
        for url, err in errors[:10]:
            print(f"    ERR {url}: {err}")

    if fail_pct > 5:
        print(f"\n  STOP: failure rate {fail_pct:.1f}% > 5%. Check connectivity.")
        sys.exit(1)

    out_path = DATA_DIR / "body_outlinks_v2.json"
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"  -> {out_path}  ({out_path.stat().st_size // 1024} KB)")
    print("OK")


if __name__ == "__main__":
    main()
