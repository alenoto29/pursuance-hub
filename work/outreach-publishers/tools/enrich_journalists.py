"""
Journalist enrichment — discovers author pages + scrapes recent articles.

For each journalist with first_name + last_name + domain:
1. Try common author URL patterns (/{author|autore|auteur}/{slug})
2. If found, scrape articles, bio, inferred topics
3. Save enrichment in entities/{market}/{publisher_slug}.json
4. Update data.json + data.js

Run:
    python3 tools/enrich_journalists.py                    # 50 per market, top DR
    python3 tools/enrich_journalists.py --market IT        # only IT
    python3 tools/enrich_journalists.py --limit 20         # 20 per market
    python3 tools/enrich_journalists.py --dry-run          # preview only
    python3 tools/enrich_journalists.py --force            # re-scrape already enriched
"""

import json
import re
import sys
import time
import argparse
import unicodedata
from pathlib import Path
from datetime import datetime
from urllib.parse import urljoin, quote

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: pip3 install requests beautifulsoup4 lxml")
    sys.exit(1)

ROOT = Path(__file__).parent.parent
DATA_JSON = ROOT / "dashboard" / "data.json"
DATA_JS = ROOT / "dashboard" / "data.js"
ENTITIES_DIR = ROOT / "entities"
ENRICHMENT_LOG = ROOT / "tools" / "enrichment_log.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7,fr;q=0.6,es;q=0.5",
}

TIMEOUT = 12
DELAY = 1.5  # seconds between requests per domain


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[-\s]+", "-", text).strip("-")
    return text[:60]


def slugify_underscore(text: str) -> str:
    return slugify(text).replace("-", "_")


# ── Author page discovery ────────────────────────────────────────────

AUTHOR_PATTERNS = [
    # Italian
    "https://{domain}/author/{slug}/",
    "https://{domain}/autore/{slug}/",
    "https://{domain}/autori/{slug}/",
    "https://{domain}/author/{slug}",
    "https://{domain}/autore/{slug}",
    # Spanish
    "https://{domain}/autor/{slug}/",
    "https://{domain}/author/{slug}/",
    "https://{domain}/autor/{slug}",
    "https://{domain}/perfil/{slug}/",
    # French
    "https://{domain}/auteur/{slug}/",
    "https://{domain}/author/{slug}/",
    "https://{domain}/auteur/{slug}",
    "https://{domain}/journaliste/{slug}/",
    # WordPress defaults
    "https://www.{domain}/author/{slug}/",
    "https://www.{domain}/autore/{slug}/",
    "https://www.{domain}/auteur/{slug}/",
    "https://www.{domain}/autor/{slug}/",
]


def try_discover_author_page(domain: str, first_name: str, last_name: str) -> str | None:
    """Try common author URL patterns to find the journalist's page."""
    slug = slugify(f"{first_name} {last_name}")
    if not slug or not domain:
        return None

    # Clean domain
    domain = domain.strip().lower()
    if domain.startswith("www."):
        base_domain = domain[4:]
    else:
        base_domain = domain

    # Build unique URLs to try
    seen = set()
    urls_to_try = []
    for pattern in AUTHOR_PATTERNS:
        url = pattern.format(domain=base_domain, slug=slug)
        if url not in seen:
            seen.add(url)
            urls_to_try.append(url)

    # Also try first name only (common in some publications)
    slug_first = slugify(first_name)
    slug_last = slugify(last_name)
    for prefix in [f"https://{base_domain}", f"https://www.{base_domain}"]:
        for path in ["/author/", "/autore/", "/auteur/", "/autor/"]:
            for s in [f"{slug_first}-{slug_last}", f"{slug_last}-{slug_first}",
                       f"{slug_first}.{slug_last}", slug_last]:
                url = f"{prefix}{path}{s}/"
                if url not in seen:
                    seen.add(url)
                    urls_to_try.append(url)

    for url in urls_to_try[:12]:  # max 12 attempts per journalist
        try:
            resp = requests.head(url, headers=HEADERS, timeout=8,
                                 allow_redirects=True)
            if resp.status_code == 200:
                # Verify it's actually an HTML page (not a redirect to homepage)
                final_url = resp.url
                # Skip if redirected to homepage
                parsed = final_url.rstrip("/").split("/")
                if len(parsed) <= 3:  # just domain
                    continue
                return final_url
        except requests.RequestException:
            continue
        time.sleep(0.3)

    return None


# ── Article scraping ─────────────────────────────────────────────────

def fetch_page(url: str) -> BeautifulSoup | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT,
                            allow_redirects=True)
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, "lxml")
        return None
    except requests.RequestException:
        return None


def extract_articles(soup: BeautifulSoup, base_url: str) -> list[dict]:
    """Extract articles from an author page."""
    articles = []
    seen_urls = set()

    # Strategy 1: <article> tags
    for tag in soup.find_all("article")[:25]:
        title_el = tag.find(["h2", "h3", "h4", "h1"])
        if not title_el:
            title_el = tag.find("a")
        if not title_el:
            continue
        link_el = tag.find("a", href=True)
        if not link_el:
            continue

        title = title_el.get_text(strip=True)
        url = urljoin(base_url, link_el["href"])
        if url in seen_urls or len(title) < 10:
            continue
        seen_urls.add(url)

        date_str = ""
        time_el = tag.find("time")
        if time_el:
            date_str = time_el.get("datetime", "") or time_el.get_text(strip=True)

        articles.append({"title": title[:200], "url": url, "date": date_str[:30]})

    # Strategy 2: heading + link patterns
    if not articles:
        for heading in soup.find_all(["h2", "h3", "h4"])[:25]:
            link = heading.find("a", href=True)
            if not link:
                parent = heading.find_parent("a", href=True)
                if parent:
                    link = parent
            if not link:
                continue

            title = heading.get_text(strip=True)
            url = urljoin(base_url, link["href"])
            if url in seen_urls or len(title) < 10:
                continue
            seen_urls.add(url)

            date_str = ""
            sibling = heading.find_next_sibling()
            if sibling:
                time_el = sibling.find("time") if hasattr(sibling, "find") else None
                if time_el:
                    date_str = time_el.get("datetime", "") or time_el.get_text(strip=True)

            articles.append({"title": title[:200], "url": url, "date": date_str[:30]})

    # Strategy 3: structured data (ld+json)
    if not articles:
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                ld = json.loads(script.string)
                items = ld if isinstance(ld, list) else [ld]
                for item in items:
                    if item.get("@type") in ("Article", "NewsArticle", "BlogPosting"):
                        title = item.get("headline", "")
                        url = item.get("url", "")
                        date = item.get("datePublished", "")
                        if title and url and url not in seen_urls:
                            seen_urls.add(url)
                            articles.append({"title": title[:200], "url": url, "date": date[:30]})
            except (json.JSONDecodeError, TypeError):
                continue

    return articles[:15]


def extract_bio(soup: BeautifulSoup) -> str:
    for selector in [
        {"class_": re.compile(r"bio|about|description|profile|author-desc", re.I)},
        {"class_": re.compile(r"excerpt|summary|intro", re.I)},
    ]:
        el = soup.find(["p", "div", "span"], **selector)
        if el:
            text = el.get_text(strip=True)
            if 20 < len(text) < 1000:
                return text[:500]

    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content"):
        content = meta["content"].strip()
        if 20 < len(content) < 500:
            return content

    return ""


TOPIC_KEYWORDS = {
    # Energy / Utilities
    "energia": "Energia", "energy": "Energy", "énergie": "Énergie",
    "rinnovabil": "Rinnovabili", "renewable": "Renewables", "renouvelable": "Renouvelables",
    "solar": "Solare", "solaire": "Solaire",
    "eolic": "Eolico", "éolien": "Éolien", "wind": "Wind",
    "gas": "Gas", "gaz": "Gaz",
    "bollett": "Bollette", "factur": "Factures/Facturas",
    "tariff": "Tariffe", "tarif": "Tarifs",
    "elettric": "Elettricità", "electric": "Electricity", "électric": "Électricité",
    "nucleare": "Nucleare", "nuclear": "Nuclear", "nucléaire": "Nucléaire",
    "petrolio": "Petrolio", "pétrole": "Pétrole",
    "carburant": "Carburanti",
    "chauffage": "Chauffage", "riscaldamento": "Riscaldamento", "calefacción": "Calefacción",
    # Environment
    "climat": "Clima", "climate": "Climate",
    "ambiente": "Ambiente", "environnement": "Environnement",
    "sostenibil": "Sostenibilità", "durable": "Développement Durable",
    "green": "Green", "vert": "Vert",
    # Economy / Policy
    "econom": "Economia", "économi": "Économie",
    "inflazion": "Inflazione", "inflation": "Inflation",
    "politic": "Politica", "politique": "Politique",
    "immobil": "Immobiliare", "immobilier": "Immobilier",
    # Tech
    "tecnolog": "Tecnologia", "technolog": "Technologie",
    "digital": "Digitale", "numérique": "Numérique",
    "intelligen": "AI",
    # Consumer / Savings
    "consum": "Consumi", "consomma": "Consommation",
    "risparmio": "Risparmio", "ahorr": "Ahorro", "économis": "Économies",
    "bonus": "Bonus", "incentiv": "Incentivi",
    "arera": "ARERA",
    "bono social": "Bono Social",
    # Specific sectors
    "telecom": "Telecomunicazioni",
    "assicuraz": "Assicurazioni", "seguro": "Seguros", "assurance": "Assurances",
    "mutua": "Mutuelle",
    "déménage": "Déménagement", "trasloc": "Traslochi", "mudanz": "Mudanzas",
}


def infer_topics(articles: list[dict]) -> list[str]:
    all_text = " ".join(a["title"].lower() for a in articles)
    found = {}
    for kw, topic in TOPIC_KEYWORDS.items():
        count = all_text.count(kw)
        if count > 0:
            found[topic] = count
    return [t for t, _ in sorted(found.items(), key=lambda x: -x[1])]


# ── Selection ────────────────────────────────────────────────────────

def select_journalists(data: dict, market: str, limit: int, force: bool) -> list[dict]:
    """Select top journalists by DR for a market. Skip already enriched unless force."""
    candidates = [
        j for j in data["journalists"]
        if j["market"] == market
        and j["first_name"] and j["last_name"]
        and j["domain"]
    ]

    if not force:
        candidates = [
            j for j in candidates
            if not j.get("enrichment") or j["enrichment"].get("status") in ("seed", None)
        ]

    # Sort: those with author_page first, then by DR desc
    candidates.sort(key=lambda j: (
        0 if j.get("author_page") else 1,
        -j["dr"],
    ))

    return candidates[:limit]


# ── Main enrichment loop ─────────────────────────────────────────────

def enrich_batch(journalists: list[dict], dry_run: bool = False) -> dict:
    """Enrich a batch of journalists. Returns stats."""
    stats = {"discovered": 0, "scraped": 0, "articles_found": 0, "failed": 0, "skipped": 0}
    last_domain = ""

    for i, j in enumerate(journalists):
        name = f"{j['first_name']} {j['last_name']}"
        market = j["market"]
        domain = j["domain"]

        print(f"\n[{i+1}/{len(journalists)}] {name} @ {j['publisher']} ({domain}, DR {j['dr']})")

        # Rate limit per domain
        if domain == last_domain:
            time.sleep(DELAY)
        last_domain = domain

        # Step 1: Find author page
        author_url = j.get("author_page", "")
        if not author_url:
            if dry_run:
                print(f"  [DRY] Would try to discover author page on {domain}")
                stats["skipped"] += 1
                continue

            print(f"  Discovering author page...")
            author_url = try_discover_author_page(domain, j["first_name"], j["last_name"])
            if author_url:
                print(f"  ✓ Found: {author_url[:80]}")
                stats["discovered"] += 1
                j["author_page"] = author_url
            else:
                print(f"  ✗ No author page found")
                j["enrichment"] = {
                    "status": "no_author_page",
                    "last_attempted": datetime.now().strftime("%Y-%m-%d"),
                }
                stats["failed"] += 1
                continue

        # Step 2: Scrape author page
        if dry_run:
            print(f"  [DRY] Would scrape: {author_url[:80]}")
            stats["skipped"] += 1
            continue

        print(f"  Scraping: {author_url[:80]}...")
        soup = fetch_page(author_url)
        if not soup:
            print(f"  ✗ Fetch failed")
            j["enrichment"] = {
                "status": "fetch_failed",
                "author_page": author_url,
                "last_attempted": datetime.now().strftime("%Y-%m-%d"),
            }
            stats["failed"] += 1
            continue

        articles = extract_articles(soup, author_url)
        bio = extract_bio(soup)
        topics = infer_topics(articles)

        j["enrichment"] = {
            "status": "complete" if articles else "partial",
            "last_scraped": datetime.now().strftime("%Y-%m-%d"),
            "author_page": author_url,
            "bio": bio,
            "recent_articles": articles,
            "inferred_topics": topics,
            "article_count": len(articles),
        }

        stats["scraped"] += 1
        stats["articles_found"] += len(articles)

        if articles:
            print(f"  ✓ {len(articles)} articles, {len(topics)} topics")
            for a in articles[:3]:
                print(f"    • {a['title'][:70]}")
        else:
            print(f"  ~ Page found but no articles extracted")

        # Save entity file per publisher
        pub_slug = slugify_underscore(j["publisher"])
        entity = _load_or_create_entity(market, pub_slug, j)
        jid = j["email"] or slugify_underscore(name)
        entity["journalists"][jid] = {
            "first_name": j["first_name"],
            "last_name": j["last_name"],
            "email": j.get("email", ""),
            "email_type": j.get("email_type", ""),
            "email_status": j.get("email_status", ""),
            "job_title": j.get("job_title", ""),
            "linkedin": j.get("linkedin", ""),
            "linkedin_status": j.get("linkedin_status", ""),
            "author_page": author_url,
            "twitter": j.get("twitter", ""),
            "phone": j.get("phone", ""),
            "topics_from_csv": j.get("topics", []),
            "main_topic": j.get("main_topic", ""),
            "reports_sent": j.get("reports_sent", []),
            "reports_count": j.get("reports_count", 0),
            "last_contacted": j.get("last_contacted", ""),
            "region": j.get("region", ""),
            "campaigns": j.get("campaigns", []),
            "response_status": j.get("response_status", ""),
            "priority": j.get("priority", ""),
            "notes": j.get("notes", ""),
            "contacted_by": j.get("contacted_by", ""),
            "weeks_since_contact": j.get("weeks_since_contact", 0),
            "contact_count": j.get("contact_count", 0),
            "linkedin_conversation": j.get("linkedin_conversation", ""),
            "authority": j.get("authority", ""),
            "enrichment": j["enrichment"],
        }
        _save_entity(market, pub_slug, entity)

    return stats


def _load_or_create_entity(market: str, slug: str, j: dict) -> dict:
    path = ENTITIES_DIR / market / f"{slug}.json"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "_meta": {
            "publisher": j["publisher"],
            "domain": j["domain"],
            "dr": j["dr"],
            "market": market,
            "slug": slug,
        },
        "journalists": {},
    }


def _save_entity(market: str, slug: str, entity: dict):
    entity["_meta"]["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    path = ENTITIES_DIR / market / f"{slug}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entity, f, ensure_ascii=False, indent=2)


def save_data(data: dict):
    """Write updated data.json + data.js."""
    with open(DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    js = "// Auto-generated — DO NOT EDIT\n"
    js += f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    js += "window.DASHBOARD_DATA = "
    js += json.dumps(data, ensure_ascii=False, indent=None)
    js += ";\n"
    DATA_JS.write_text(js, encoding="utf-8")


# ── CLI ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Enrich journalists: discover author pages + scrape articles")
    parser.add_argument("--market", choices=["IT", "ES", "FR"], default="",
                        help="Only enrich this market")
    parser.add_argument("--limit", type=int, default=50,
                        help="Max journalists per market (default: 50)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview what would be scraped")
    parser.add_argument("--force", action="store_true",
                        help="Re-scrape already enriched journalists")
    args = parser.parse_args()

    print(f"Loading {DATA_JSON}...")
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    markets = [args.market] if args.market else ["IT", "ES", "FR"]
    total_stats = {"discovered": 0, "scraped": 0, "articles_found": 0, "failed": 0, "skipped": 0}

    for market in markets:
        selected = select_journalists(data, market, args.limit, args.force)
        print(f"\n{'═'*60}")
        print(f"  {market}: {len(selected)} journalists selected (limit {args.limit})")
        print(f"{'═'*60}")

        if not selected:
            print("  No candidates found")
            continue

        stats = enrich_batch(selected, args.dry_run)
        for k in total_stats:
            total_stats[k] += stats[k]

    if not args.dry_run and (total_stats["scraped"] > 0 or total_stats["discovered"] > 0):
        print(f"\nSaving updated data...")
        save_data(data)

    # Save log
    ENRICHMENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    log = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "markets": markets,
        "limit": args.limit,
        "dry_run": args.dry_run,
        "stats": total_stats,
    }
    with open(ENRICHMENT_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

    print(f"\n{'═'*60}")
    print(f"  {'[DRY RUN] ' if args.dry_run else ''}RESULTS")
    print(f"{'═'*60}")
    print(f"  Author pages discovered: {total_stats['discovered']}")
    print(f"  Pages scraped:           {total_stats['scraped']}")
    print(f"  Articles found:          {total_stats['articles_found']}")
    print(f"  Failed/no page:          {total_stats['failed']}")
    if args.dry_run:
        print(f"  Skipped (dry run):       {total_stats['skipped']}")


if __name__ == "__main__":
    main()
