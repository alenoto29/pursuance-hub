#!/usr/bin/env python3
"""SERP ranking tracker for papernest.it on google.it.

Reads keywords.txt, queries each via Serper.dev (gl=it, hl=it), captures the
top-20 organic results plus papernest.it's true rank (to 100), and writes an
immutable dated snapshot to data/runs/<today>.json. Re-running on the same day
overwrites that day's file (last run wins). After writing the snapshot it
regenerates data/dashboard_data.js so dashboard.html works over file://.

Usage:  python3 run.py
Key:    put SERPER_API_KEY in serper.env (see serper.env.example).
"""
import datetime
import json
import os
import sys
import time
from urllib.parse import urlparse

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
KEYWORDS_FILE = os.path.join(HERE, "keywords.txt")
ENV_FILE = os.path.join(HERE, "serper.env")
RUNS_DIR = os.path.join(HERE, "data", "runs")
DASHBOARD_DATA = os.path.join(HERE, "data", "dashboard_data.js")
DASHBOARD_HTML = os.path.join(HERE, "dashboard_ranking.html")
STANDALONE_HTML = os.path.join(HERE, "ranking-report-standalone.html")
DATA_SCRIPT_TAG = '<script src="data/dashboard_data.js"></script>'

SERPER_URL = "https://google.serper.dev/search"
GL, HL = "it", "it"                 # IT geo hardcoded
PER_PAGE = 10                       # Serper returns ~10 organic per page (1 credit)
MIN_PAGES = 2                       # always fetch >=2 pages so top-20 is populated
MAX_PAGES = 10                      # paginate up to rank 100 to find papernest
TOP_N = 20                          # how many organic results we persist
RANK_LIMIT = 100                    # track papernest true rank up to here
COST_PER_CREDIT = 0.0003            # ~$0.30/1k credits; 1 credit per page fetched
RETRIES = 3
RETRY_STATUS = {402, 429, 500, 502, 503, 504}


def load_keywords():
    if not os.path.exists(KEYWORDS_FILE):
        sys.exit(f"ERROR: {KEYWORDS_FILE} not found. Add one keyword per line.")
    kws = []
    with open(KEYWORDS_FILE, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s and not s.startswith("#"):
                kws.append(s)
    if not kws:
        sys.exit(f"ERROR: {KEYWORDS_FILE} has no usable keywords. Nothing to do.")
    return kws


def load_api_key():
    if not os.path.exists(ENV_FILE):
        sys.exit(
            f"ERROR: {ENV_FILE} not found. Copy serper.env.example to serper.env "
            "and set SERPER_API_KEY (get one at https://serper.dev)."
        )
    key = None
    with open(ENV_FILE, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("SERPER_API_KEY="):
                key = s.split("=", 1)[1].strip()
    if not key or key == "your_key_here":
        sys.exit(f"ERROR: SERPER_API_KEY missing/placeholder in {ENV_FILE}.")
    return key


def domain_of(url):
    try:
        host = urlparse(url).netloc.lower()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


def is_papernest(domain):
    return domain == "papernest.it" or domain.endswith(".papernest.it")


def fetch_page(keyword, key, page):
    """Fetch one SERP page. Returns the organic list. Raises on persistent failure."""
    headers = {"X-API-KEY": key, "Content-Type": "application/json"}
    payload = {"q": keyword, "gl": GL, "hl": HL, "page": page}
    last_err = None
    for attempt in range(RETRIES):
        try:
            r = requests.post(SERPER_URL, headers=headers, json=payload, timeout=30)
            if r.status_code == 200:
                return r.json().get("organic", [])
            last_err = f"HTTP {r.status_code}"
            if r.status_code not in RETRY_STATUS:
                raise RuntimeError(last_err)
        except requests.RequestException as e:
            last_err = str(e)
        time.sleep(2 ** attempt)
    raise RuntimeError(last_err or "unknown error")


def query_serper(keyword, key):
    """Paginate google.it until papernest is found (true rank to 100) or pages
    run out. Serper resets `position` to 1..10 per page, so absolute rank =
    (page-1)*10 + position. Always fetches >=MIN_PAGES so top-20 is populated;
    stops early once papernest is located to save credits. Returns
    (organic_with_abs_pos, credits_used)."""
    organic, credits, papernest_found = [], 0, False
    for page in range(1, MAX_PAGES + 1):
        items = fetch_page(keyword, key, page)
        credits += 1
        for item in items:
            local = item.get("position")
            if local is None:
                continue
            abs_pos = (page - 1) * PER_PAGE + local
            url = item.get("link", "")
            organic.append({"position": abs_pos, "link": url,
                            "title": item.get("title", "")})
            if is_papernest(domain_of(url)):
                papernest_found = True
        if not items:                       # exhausted results
            break
        if papernest_found and page >= MIN_PAGES:
            break
    return organic, credits


def process_keyword(keyword, key):
    try:
        organic, credits = query_serper(keyword, key)
    except RuntimeError as e:
        return {"keyword": keyword, "error": str(e), "results": [],
                "papernest_rank": None, "on_page_1": False, "credits": 0}

    results, papernest_rank, papernest_url = [], None, None
    for item in organic:
        pos = item["position"]
        url = item["link"]
        dom = domain_of(url)
        if pos > RANK_LIMIT:
            continue
        if papernest_rank is None and is_papernest(dom):
            papernest_rank = pos
            papernest_url = url
        if pos <= TOP_N:
            results.append({"pos": pos, "domain": dom, "url": url,
                            "title": item["title"]})

    return {
        "keyword": keyword,
        "results": results,
        "papernest_rank": papernest_rank,
        "papernest_url": papernest_url,
        "on_page_1": papernest_rank is not None and papernest_rank <= 10,
        "credits": credits,
    }


def regenerate_dashboard_data():
    """Aggregate every snapshot into data/dashboard_data.js for file:// use."""
    snapshots = []
    for name in sorted(os.listdir(RUNS_DIR)):
        if name.endswith(".json"):
            with open(os.path.join(RUNS_DIR, name), encoding="utf-8") as f:
                snapshots.append(json.load(f))
    with open(DASHBOARD_DATA, "w", encoding="utf-8") as f:
        f.write("window.SERP_DATA = ")
        json.dump(snapshots, f, ensure_ascii=False)
        f.write(";\n")
    build_standalone(snapshots)


def build_standalone(snapshots):
    """Write a single self-contained HTML with data inlined — no server, no
    python needed. Shareable: the recipient just opens the file."""
    with open(DASHBOARD_HTML, encoding="utf-8") as f:
        html = f.read()
    inline = "<script>window.SERP_DATA = " + json.dumps(
        snapshots, ensure_ascii=False) + ";</script>"
    if DATA_SCRIPT_TAG in html:
        html = html.replace(DATA_SCRIPT_TAG, inline)
    with open(STANDALONE_HTML, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    keywords = load_keywords()
    key = load_api_key()
    today = datetime.date.today().isoformat()

    lo = len(keywords) * MIN_PAGES * COST_PER_CREDIT
    hi = len(keywords) * MAX_PAGES * COST_PER_CREDIT
    print(f"SERP run {today}: {len(keywords)} keywords, "
          f"est. cost ${lo:.2f}-${hi:.2f} (Serper, {MIN_PAGES}-{MAX_PAGES} "
          f"pages/kw depending on how deep papernest sits).")

    entries = []
    for i, kw in enumerate(keywords, 1):
        entry = process_keyword(kw, key)
        rank = entry.get("error") or entry["papernest_rank"] or "not found"
        print(f"  [{i}/{len(keywords)}] {kw} -> papernest: {rank} "
              f"({entry.get('credits', 0)} cr)")
        entries.append(entry)

    os.makedirs(RUNS_DIR, exist_ok=True)
    out = os.path.join(RUNS_DIR, f"{today}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"date": today, "keywords": entries}, f,
                  ensure_ascii=False, indent=2)

    regenerate_dashboard_data()

    on_p1 = sum(1 for e in entries if e["on_page_1"])
    not_found = sum(1 for e in entries
                    if e["papernest_rank"] is None and "error" not in e)
    errors = sum(1 for e in entries if "error" in e)
    credits = sum(e.get("credits", 0) for e in entries)
    print(f"Wrote {out}")
    print(f"Summary: {on_p1} on page 1, {not_found} not found, {errors} errors. "
          f"{credits} credits (~${credits * COST_PER_CREDIT:.2f}). "
          f"Dashboard data refreshed.")
    print(f"Shareable file: {STANDALONE_HTML}")


if __name__ == "__main__":
    main()
