"""
Scraper entità giornalisti — author page enrichment.

Per ogni giornalista con author_page nel database:
1. Scrape la pagina autore
2. Estrae: bio, articoli recenti (titolo, data, URL), topic reali
3. Salva in entities/{market}/{publisher_slug}.json (1 file per publisher)
4. Rigenera data.json con i dati arricchiti

Input:  dashboard/data.json (database normalizzato)
Output: entities/{market}/{publisher}.json (1 per publisher, persistente)
        dashboard/data.json (aggiornato con enrichment)
        dashboard/data.js   (aggiornato per la dashboard)

Run:    python3 work/seo/outreach-publishers/tools/scrape_entities.py
        python3 work/seo/outreach-publishers/tools/scrape_entities.py --market IT
        python3 work/seo/outreach-publishers/tools/scrape_entities.py --dry-run
"""

import json
import re
import sys
import time
import argparse
import unicodedata
from pathlib import Path
from datetime import datetime
from urllib.parse import urljoin, urlparse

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

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
}

REQUEST_TIMEOUT = 15
DELAY_BETWEEN_REQUESTS = 2  # seconds — be polite


def slugify(text: str) -> str:
    """Convert text to filesystem-safe slug."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[-\s]+", "_", text).strip("_")
    return text[:60]


def load_entity_file(market: str, publisher_slug: str) -> dict:
    """Load existing entity file or return empty structure."""
    path = ENTITIES_DIR / market / f"{publisher_slug}.json"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "_meta": {
            "publisher": "",
            "domain": "",
            "dr": 0,
            "market": market,
            "slug": publisher_slug,
            "created": datetime.now().strftime("%Y-%m-%d"),
            "last_updated": "",
        },
        "journalists": {},
    }


def save_entity_file(market: str, publisher_slug: str, entity: dict):
    """Save entity file."""
    entity["_meta"]["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    path = ENTITIES_DIR / market / f"{publisher_slug}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entity, f, ensure_ascii=False, indent=2)


def fetch_page(url: str) -> BeautifulSoup | None:
    """Fetch a URL and return parsed BeautifulSoup, or None on failure."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, "lxml")
        else:
            print(f"    HTTP {resp.status_code}")
            return None
    except requests.RequestException as e:
        print(f"    Error: {e}")
        return None


def extract_articles_generic(soup: BeautifulSoup, base_url: str) -> list[dict]:
    """Generic article extractor — works on most author pages.
    Looks for article-like elements with title + link + optional date."""
    articles = []
    seen_urls = set()

    # Strategy 1: <article> tags
    for article_tag in soup.find_all("article")[:20]:
        title_el = article_tag.find(["h2", "h3", "h4", "a"])
        if not title_el:
            continue
        link_el = article_tag.find("a", href=True)
        if not link_el:
            continue

        title = title_el.get_text(strip=True)
        url = urljoin(base_url, link_el["href"])
        if url in seen_urls or len(title) < 10:
            continue
        seen_urls.add(url)

        # Try to find date
        date_str = ""
        time_el = article_tag.find("time")
        if time_el:
            date_str = time_el.get("datetime", "") or time_el.get_text(strip=True)

        articles.append({"title": title[:200], "url": url, "date": date_str[:20]})

    # Strategy 2: If no <article> tags, look for heading + link patterns
    if not articles:
        for heading in soup.find_all(["h2", "h3", "h4"])[:20]:
            link = heading.find("a", href=True)
            if not link:
                link_parent = heading.find_parent("a", href=True)
                if link_parent:
                    link = link_parent
            if not link:
                continue

            title = heading.get_text(strip=True)
            url = urljoin(base_url, link["href"])
            if url in seen_urls or len(title) < 10:
                continue
            seen_urls.add(url)
            articles.append({"title": title[:200], "url": url, "date": ""})

    # Strategy 3: link lists in divs with class containing "article"/"post"/"story"
    if not articles:
        for container in soup.find_all(["div", "section", "ul"], class_=re.compile(r"article|post|story|list", re.I)):
            for link in container.find_all("a", href=True)[:15]:
                title = link.get_text(strip=True)
                url = urljoin(base_url, link["href"])
                if url in seen_urls or len(title) < 15 or len(title) > 200:
                    continue
                # Filter out nav/footer links
                if any(skip in url.lower() for skip in ["/tag/", "/category/", "/author/", "#", "javascript:"]):
                    continue
                seen_urls.add(url)
                articles.append({"title": title[:200], "url": url, "date": ""})

    return articles[:10]  # max 10 articles


def extract_bio(soup: BeautifulSoup) -> str:
    """Try to extract a bio/description from author page."""
    # Look for common bio containers
    for selector in [
        {"class_": re.compile(r"bio|about|description|profile|author-desc", re.I)},
        {"class_": re.compile(r"excerpt|summary|intro", re.I)},
    ]:
        el = soup.find(["p", "div", "span"], **selector)
        if el:
            text = el.get_text(strip=True)
            if 20 < len(text) < 1000:
                return text[:500]

    # Look for meta description
    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content"):
        content = meta["content"].strip()
        if 20 < len(content) < 500:
            return content

    return ""


def extract_topics_from_articles(articles: list[dict]) -> list[str]:
    """Infer topics from article titles using keyword matching."""
    topic_keywords = {
        "energia": "Energia",
        "energy": "Energy",
        "rinnovabil": "Rinnovabili",
        "renewable": "Renewable",
        "solar": "Solare",
        "eolic": "Eolico",
        "gas": "Gas",
        "bollett": "Bollette",
        "tariff": "Tariffe",
        "elettric": "Elettricità",
        "electric": "Electricity",
        "climat": "Climate",
        "ambiente": "Ambiente",
        "sostenibil": "Sostenibilità",
        "green": "Green",
        "nucleare": "Nucleare",
        "nuclear": "Nuclear",
        "petrolio": "Petrolio",
        "carburant": "Carburanti",
        "bonus": "Bonus",
        "incentiv": "Incentivi",
        "arera": "ARERA",
        "consum": "Consumi",
        "risparmio": "Risparmio",
        "inflazion": "Inflazione",
        "econom": "Economia",
        "politic": "Politica",
        "immobil": "Immobiliare",
        "tecnolog": "Tecnologia",
        "intelligen": "AI",
        " ai ": "AI",
        "digital": "Digitale",
    }

    found = {}
    all_titles = " ".join(a["title"].lower() for a in articles)

    for kw, topic in topic_keywords.items():
        count = all_titles.count(kw)
        if count > 0:
            found[topic] = count

    # Sort by frequency
    return [t for t, _ in sorted(found.items(), key=lambda x: -x[1])]


def scrape_journalist(journalist: dict) -> dict:
    """Scrape a journalist's author page and return enrichment data."""
    url = journalist.get("author_page", "")
    if not url:
        return {"status": "no_author_page"}

    print(f"  Scraping: {url[:80]}...")
    soup = fetch_page(url)
    if not soup:
        return {"status": "fetch_failed", "last_attempted": datetime.now().strftime("%Y-%m-%d")}

    articles = extract_articles_generic(soup, url)
    bio = extract_bio(soup)
    inferred_topics = extract_topics_from_articles(articles)

    status = "complete" if articles else "partial"

    return {
        "status": status,
        "last_scraped": datetime.now().strftime("%Y-%m-%d"),
        "bio": bio,
        "recent_articles": articles,
        "inferred_topics": inferred_topics,
        "article_count": len(articles),
        "source_url": url,
    }


def build_all_entities(data: dict, market_filter: str = "", dry_run: bool = False):
    """Main loop: scrape author pages, build entity files per publisher."""
    journalists = data["journalists"]

    # Group by market + publisher
    pub_groups = {}
    for j in journalists:
        if market_filter and j["market"] != market_filter:
            continue
        key = (j["market"], j["publisher"])
        if key not in pub_groups:
            pub_groups[key] = {
                "publisher": j["publisher"],
                "domain": j["domain"],
                "dr": j["dr"],
                "market": j["market"],
                "journalists": [],
            }
        pub_groups[key]["journalists"].append(j)

    total_scraped = 0
    total_skipped = 0
    total_failed = 0

    for (market, publisher), group in sorted(pub_groups.items()):
        slug = slugify(publisher)
        if not slug:
            continue

        # Load existing entity file
        entity = load_entity_file(market, slug)
        entity["_meta"]["publisher"] = publisher
        entity["_meta"]["domain"] = group["domain"]
        entity["_meta"]["dr"] = group["dr"]
        entity["_meta"]["market"] = market

        has_scrapable = any(j.get("author_page") for j in group["journalists"])
        updated = False

        for j in group["journalists"]:
            name = f"{j['first_name']} {j['last_name']}".strip()
            email = j.get("email", "")
            jid = email or slugify(name)
            if not jid:
                continue

            # Initialize journalist entry if not exists
            if jid not in entity["journalists"]:
                entity["journalists"][jid] = {
                    "first_name": j["first_name"],
                    "last_name": j["last_name"],
                    "email": email,
                    "email_type": j.get("email_type", ""),
                    "email_status": j.get("email_status", ""),
                    "job_title": j.get("job_title", ""),
                    "linkedin": j.get("linkedin", ""),
                    "author_page": j.get("author_page", ""),
                    "twitter": j.get("twitter", ""),
                    "phone": j.get("phone", ""),
                    "topics_from_csv": j.get("topics", []),
                    "reports_sent": j.get("reports_sent", []),
                    "reports_count": j.get("reports_count", 0),
                    "last_contacted": j.get("last_contacted", ""),
                    "notes": j.get("notes", ""),
                    "enrichment": {"status": "seed"},
                }
                updated = True

            # Scrape if has author page and not recently scraped
            existing_enrichment = entity["journalists"][jid].get("enrichment", {})
            already_scraped = existing_enrichment.get("last_scraped", "")

            if j.get("author_page") and not already_scraped:
                if dry_run:
                    print(f"  [DRY RUN] Would scrape: {name} @ {publisher} → {j['author_page'][:60]}")
                    total_skipped += 1
                else:
                    enrichment = scrape_journalist(j)
                    entity["journalists"][jid]["enrichment"] = enrichment
                    updated = True
                    total_scraped += 1

                    if enrichment.get("status") == "fetch_failed":
                        total_failed += 1

                    time.sleep(DELAY_BETWEEN_REQUESTS)

        # Save entity file (always — even without scraping, to persist base data)
        if updated or not (ENTITIES_DIR / market / f"{slug}.json").exists():
            save_entity_file(market, slug, entity)

    return total_scraped, total_skipped, total_failed


def merge_enrichment_into_data(data: dict) -> dict:
    """Merge entity enrichment data back into the main data.json."""
    for j in data["journalists"]:
        market = j["market"]
        slug = slugify(j["publisher"])
        entity_path = ENTITIES_DIR / market / f"{slug}.json"

        if not entity_path.exists():
            continue

        with open(entity_path, "r", encoding="utf-8") as f:
            entity = json.load(f)

        email = j.get("email", "")
        name_slug = slugify(f"{j['first_name']} {j['last_name']}")
        jid = email or name_slug

        if jid in entity.get("journalists", {}):
            enrichment = entity["journalists"][jid].get("enrichment", {})
            if enrichment.get("status") in ("complete", "partial"):
                j["enrichment"] = enrichment

    return data


def main():
    parser = argparse.ArgumentParser(description="Scrape journalist author pages for entity enrichment")
    parser.add_argument("--market", choices=["IT", "ES", "FR"], default="", help="Only scrape this market")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be scraped without scraping")
    parser.add_argument("--entities-only", action="store_true", help="Only create entity files from existing data, no scraping")
    parser.add_argument("--merge-only", action="store_true", help="Only merge existing enrichment into data.json")
    args = parser.parse_args()

    print(f"Loading {DATA_JSON}...")
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    if args.merge_only:
        print("Merging enrichment into data.json...")
        data = merge_enrichment_into_data(data)
        # Write data.json
        with open(DATA_JSON, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        # Write data.js
        js = "// Auto-generated by normalize_csv.py — DO NOT EDIT\n"
        js += f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        js += "window.DASHBOARD_DATA = "
        js += json.dumps(data, ensure_ascii=False, indent=None)
        js += ";\n"
        DATA_JS.write_text(js, encoding="utf-8")
        print("✅ Merge complete")
        return

    has_author_page = sum(1 for j in data["journalists"]
                         if j.get("author_page") and (not args.market or j["market"] == args.market))

    print(f"Journalists with author pages{f' ({args.market})' if args.market else ''}: {has_author_page}")

    if args.entities_only:
        print("\n--- Creating entity files (no scraping) ---")
        build_all_entities(data, args.market, dry_run=True)
        # Still save the base entity files
        pub_groups = {}
        for j in data["journalists"]:
            if args.market and j["market"] != args.market:
                continue
            key = (j["market"], j["publisher"])
            if key not in pub_groups:
                pub_groups[key] = []
            pub_groups[key].append(j)

        count = 0
        for (market, publisher), jlist in pub_groups.items():
            slug = slugify(publisher)
            if not slug:
                continue
            entity = load_entity_file(market, slug)
            entity["_meta"]["publisher"] = publisher
            entity["_meta"]["domain"] = jlist[0]["domain"]
            entity["_meta"]["dr"] = jlist[0]["dr"]
            entity["_meta"]["market"] = market

            for j in jlist:
                email = j.get("email", "")
                jid = email or slugify(f"{j['first_name']} {j['last_name']}")
                if not jid or jid in entity["journalists"]:
                    continue
                entity["journalists"][jid] = {
                    "first_name": j["first_name"],
                    "last_name": j["last_name"],
                    "email": email,
                    "email_type": j.get("email_type", ""),
                    "email_status": j.get("email_status", ""),
                    "job_title": j.get("job_title", ""),
                    "linkedin": j.get("linkedin", ""),
                    "author_page": j.get("author_page", ""),
                    "twitter": j.get("twitter", ""),
                    "phone": j.get("phone", ""),
                    "topics_from_csv": j.get("topics", []),
                    "reports_sent": j.get("reports_sent", []),
                    "reports_count": j.get("reports_count", 0),
                    "last_contacted": j.get("last_contacted", ""),
                    "notes": j.get("notes", ""),
                    "enrichment": {"status": "seed"},
                }

            save_entity_file(market, slug, entity)
            count += 1

        print(f"\n✅ Created {count} entity files")
        return

    if args.dry_run:
        print("\n--- DRY RUN ---")

    scraped, skipped, failed = build_all_entities(data, args.market, args.dry_run)

    if not args.dry_run and scraped > 0:
        print(f"\nMerging enrichment into data.json...")
        data = merge_enrichment_into_data(data)
        with open(DATA_JSON, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        js = "// Auto-generated — DO NOT EDIT\n"
        js += f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        js += "window.DASHBOARD_DATA = "
        js += json.dumps(data, ensure_ascii=False, indent=None)
        js += ";\n"
        DATA_JS.write_text(js, encoding="utf-8")

    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Results:")
    print(f"  Scraped:  {scraped}")
    print(f"  Skipped:  {skipped}")
    print(f"  Failed:   {failed}")

    # Count entity files
    entity_count = sum(1 for p in ENTITIES_DIR.rglob("*.json"))
    print(f"  Entity files: {entity_count}")


if __name__ == "__main__":
    main()
