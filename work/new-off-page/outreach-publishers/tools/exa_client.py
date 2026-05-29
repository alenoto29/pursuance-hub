"""
Exa API wrapper for enrich_exa.py pipeline.

Features:
- search_and_contents neural calls for journalist profile + articles + publisher pages
- Cost tracking with hard cap (abort if exceeded)
- Retry with exponential backoff on 429/5xx (max 3 attempts)
- Structured response parsing (linkedin, twitter, bio, articles, editorial team URL)

Usage:
    from exa_client import ExaClient
    exa = ExaClient(api_key=os.environ["EXA_API_KEY"], max_cost=12.0)
    result = exa.search_profile(first_name, last_name, publisher_name)
    print(exa.cost_total)
"""

import os
import re
import time
from datetime import datetime, timedelta
from typing import Any

try:
    from exa_py import Exa
except ImportError:
    raise SystemExit("ERROR: pip install -r tools/requirements.txt (missing exa-py)")


class BudgetExceededError(Exception):
    pass


class ExaClient:
    def __init__(self, api_key: str, max_cost: float = 12.0):
        if not api_key:
            raise ValueError("EXA_API_KEY missing")
        self._exa = Exa(api_key=api_key)
        self.max_cost = max_cost
        self.cost_total = 0.0
        self.call_count = 0

    def _call_with_retry(self, fn, *args, **kwargs):
        """Retry Exa API call with exp backoff on transient errors."""
        delays = [1, 3, 8]
        last_err = None
        for attempt, delay in enumerate(delays, 1):
            try:
                return fn(*args, **kwargs)
            except Exception as e:
                msg = str(e).lower()
                transient = any(code in msg for code in ("429", "500", "502", "503", "504", "timeout"))
                if not transient or attempt == len(delays):
                    raise
                last_err = e
                time.sleep(delay)
        raise last_err if last_err else RuntimeError("unknown retry failure")

    def _track_cost(self, response) -> float:
        """Extract cost from Exa response + update total. Abort if budget exceeded."""
        cost = 0.0
        cd = getattr(response, "cost_dollars", None) or (response.get("costDollars") if isinstance(response, dict) else None)
        if cd:
            if isinstance(cd, dict):
                cost = float(cd.get("total", 0) or 0)
            else:
                cost = float(getattr(cd, "total", 0) or 0)
        self.cost_total += cost
        self.call_count += 1
        if self.cost_total > self.max_cost:
            raise BudgetExceededError(
                f"Exa budget exceeded: ${self.cost_total:.2f} > ${self.max_cost:.2f} cap (after {self.call_count} calls)"
            )
        return cost

    # ---- Search methods ----

    def search_profile(self, first_name: str, last_name: str, publisher_name: str, market: str = "IT") -> dict:
        """Search for journalist profile info (linkedin, twitter, bio)."""
        lang_hint = {"IT": "giornalista biografia", "ES": "periodista biografía", "FR": "journaliste biographie"}.get(market, "journalist biography")
        query = f'"{first_name} {last_name}" {publisher_name} {lang_hint} linkedin'
        resp = self._call_with_retry(
            self._exa.search_and_contents,
            query=query,
            type="neural",
            num_results=10,
            text={"max_characters": 2000},
        )
        self._track_cost(resp)
        return self._normalize_response(resp, query)

    def search_articles(self, first_name: str, last_name: str, domain: str) -> dict:
        """Search recent articles on publisher domain (last 6 months)."""
        if not domain:
            return {"results": [], "query": None}
        start_date = (datetime.utcnow() - timedelta(days=183)).strftime("%Y-%m-%dT00:00:00.000Z")
        clean_domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
        query = f'"{first_name} {last_name}"'
        resp = self._call_with_retry(
            self._exa.search_and_contents,
            query=query,
            type="neural",
            num_results=20,
            include_domains=[clean_domain],
            start_published_date=start_date,
            text={"max_characters": 500},
        )
        self._track_cost(resp)
        return self._normalize_response(resp, query)

    def search_publisher(self, publisher_name: str, domain: str) -> dict:
        """Search publisher editorial team page + social handles."""
        if not domain:
            return {"results": [], "query": None}
        clean_domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
        query = f'{publisher_name} redazione editorial team staff about'
        resp = self._call_with_retry(
            self._exa.search_and_contents,
            query=query,
            type="neural",
            num_results=10,
            include_domains=[clean_domain],
            text={"max_characters": 1500},
        )
        self._track_cost(resp)
        return self._normalize_response(resp, query)

    # ---- Response normalization ----

    @staticmethod
    def _normalize_response(resp, query: str) -> dict:
        """Convert Exa SDK response to plain dict."""
        results = getattr(resp, "results", None) or (resp.get("results") if isinstance(resp, dict) else []) or []
        out = []
        for r in results:
            if hasattr(r, "__dict__"):
                item = {
                    "url": getattr(r, "url", None),
                    "title": getattr(r, "title", None) or "",
                    "text": getattr(r, "text", None) or "",
                    "author": getattr(r, "author", None),
                    "published_date": getattr(r, "published_date", None) or getattr(r, "publishedDate", None),
                    "score": getattr(r, "score", None),
                }
            else:
                item = {
                    "url": r.get("url"),
                    "title": r.get("title") or "",
                    "text": r.get("text") or "",
                    "author": r.get("author"),
                    "published_date": r.get("publishedDate") or r.get("published_date"),
                    "score": r.get("score"),
                }
            out.append(item)
        return {"query": query, "results": out}


# ---- Extractors (stateless, reusable) ----

LINKEDIN_RE = re.compile(r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/in/[\w\-]+", re.I)
TWITTER_RE = re.compile(r"https?://(?:twitter\.com|x\.com)/([\w_]{2,30})", re.I)
YEARS_EXP_RE = [
    re.compile(r"(?:dal|since|depuis|desde)\s+(\d{4})", re.I),
    re.compile(r"(\d{1,2})\s*(?:ann[io]|years?|ans|años)\s+(?:di|of|d['e]|en|de)?\s*(?:esperienz|experien|expérien)", re.I),
]
EDITORIAL_URL_PATTERNS = ["/redazione", "/team", "/staff", "/about", "/chi-siamo", "/qui-sommes", "/quienes-somos", "/contacts", "/equipe", "/masthead"]


def extract_linkedin(results: list[dict]) -> str | None:
    for r in results:
        for field in (r.get("url"), r.get("text", "")):
            if not field:
                continue
            m = LINKEDIN_RE.search(field)
            if m:
                return m.group(0).rstrip("/.,")
    return None


def extract_twitter(results: list[dict]) -> str | None:
    for r in results:
        for field in (r.get("url"), r.get("text", "")):
            if not field:
                continue
            m = TWITTER_RE.search(field)
            if m:
                handle = m.group(1)
                if handle.lower() not in ("share", "intent", "home", "search"):
                    return handle
    return None


def extract_bio(results: list[dict], first_name: str, last_name: str) -> str | None:
    """Pick best bio snippet (longest text that mentions the journalist name)."""
    name_full = f"{first_name} {last_name}".lower()
    candidates = []
    for r in results:
        text = (r.get("text") or "").strip()
        if len(text) < 80:
            continue
        if name_full in text.lower() or last_name.lower() in text.lower():
            candidates.append(text)
    if not candidates:
        return None
    bio = max(candidates, key=len)[:1500]
    return re.sub(r"\s+", " ", bio).strip()


def extract_years_exp(bio: str | None) -> int | None:
    if not bio:
        return None
    current_year = datetime.utcnow().year
    for pattern in YEARS_EXP_RE:
        m = pattern.search(bio)
        if not m:
            continue
        val = int(m.group(1))
        if val > 100:
            years = current_year - val
            if 1 <= years <= 60:
                return years
        elif 1 <= val <= 60:
            return val
    return None


def extract_articles_meta(results: list[dict]) -> tuple[str | None, int]:
    """Return (last_article_date, articles_count_6m). Date ISO format."""
    dates = []
    for r in results:
        d = r.get("published_date")
        if d:
            dates.append(d[:10])
    count = len(results)
    last = max(dates) if dates else None
    return last, count


def extract_expertise_tags(titles: list[str], topic_keywords: dict[str, str], max_tags: int = 8) -> list[str]:
    all_text = " ".join(t.lower() for t in titles if t)
    found = {}
    for kw, topic in topic_keywords.items():
        count = all_text.count(kw)
        if count > 0:
            found[topic] = found.get(topic, 0) + count
    ranked = [t for t, _ in sorted(found.items(), key=lambda x: -x[1])]
    return ranked[:max_tags]


def extract_editorial_team_url(results: list[dict], publisher_domain: str) -> str | None:
    """Find URL matching editorial/team patterns on publisher domain."""
    clean = publisher_domain.replace("www.", "").lower().strip("/") if publisher_domain else ""
    for r in results:
        url = (r.get("url") or "").lower()
        if not url or (clean and clean not in url):
            continue
        for pattern in EDITORIAL_URL_PATTERNS:
            if pattern in url:
                return r.get("url")
    return None
