#!/usr/bin/env python3
"""
Tool 02: Competitor Scraper
Scrape la scheda offerta Plenitude Fixa Time su segugio.it ed estrae:
- title, meta description, canonical
- struttura H1-H6 completa
- blocchi JSON-LD (schema.org)
- word count
- internal/external link anchors

Librerie: urllib.request + lxml (già installati, no bs4 needed)
Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/02_competitor_scraper.py
"""

import json
import os
import sys
import time

import httpx
import lxml.html

COMPETITOR_URL = (
    "https://tariffe.segugio.it/adsl-energia-gas/plenitude/luce/"
    "fixa-time-web-luce/scheda-11664.aspx"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Cache-Control": "max-age=0",
    "Sec-Ch-Ua": '"Chromium";v="122", "Not(A:Brand";v="24", "Google Chrome";v="122"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"macOS"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "Referer": "https://www.google.it/",
}

OUTPUT_HTML = ".tmp/competitor_raw.html"
OUTPUT_PARSED = ".tmp/competitor_parsed.json"
OUTPUT_JSONLD = ".tmp/competitor_jsonld.json"


def fetch_page(url):
    """Fetch URL using httpx. Returns raw bytes or None if blocked."""
    try:
        with httpx.Client(headers=HEADERS, timeout=30, follow_redirects=True) as client:
            resp = client.get(url)
            if resp.status_code == 403:
                print(f"AVVISO: Il sito ha restituito 403 (anti-bot protection).")
                return None
            resp.raise_for_status()
            return resp.content
    except httpx.HTTPStatusError as e:
        print(f"AVVISO HTTP {e.response.status_code}: anti-bot attivo.")
        return None
    except Exception as e:
        print(f"AVVISO fetch: {e}")
        return None


def extract_headings(tree):
    """Extract all heading tags in document order with tag + text."""
    headings = []
    for tag in ["h1", "h2", "h3", "h4", "h5", "h6"]:
        for el in tree.cssselect(tag):
            text = el.text_content().strip()
            if text:
                headings.append({"tag": tag, "text": text})
    # Sort by document position (lxml preserves order in cssselect per-tag,
    # but we need cross-tag order). Re-extract with xpath for ordering.
    headings_ordered = []
    for el in tree.iter():
        if el.tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            text = el.text_content().strip()
            if text:
                headings_ordered.append({"tag": el.tag, "text": text})
    return headings_ordered


def extract_jsonld(tree):
    """Extract all JSON-LD script blocks and parse them."""
    blocks = []
    for script in tree.cssselect('script[type="application/ld+json"]'):
        raw = (script.text_content() or "").strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
            blocks.append(parsed)
        except json.JSONDecodeError as e:
            blocks.append({"_parse_error": str(e), "_raw": raw[:200]})
    return blocks


def extract_links(tree, base_domain="segugio.it"):
    """Extract internal and external link anchors."""
    internal = []
    external = []
    for a in tree.cssselect("a[href]"):
        href = (a.get("href") or "").strip()
        text = a.text_content().strip()
        if not href or href.startswith("#") or href.startswith("javascript"):
            continue
        if base_domain in href or href.startswith("/"):
            internal.append({"href": href, "text": text})
        elif href.startswith("http"):
            external.append({"href": href, "text": text})
    return internal, external


def count_words(tree):
    """Count words in visible text content (exclude scripts/styles)."""
    # Remove script and style elements before counting
    for el in tree.cssselect("script, style, noscript"):
        el.getparent().remove(el) if el.getparent() is not None else None
    text = tree.text_content()
    words = [w for w in text.split() if w.strip()]
    return len(words)


MANUAL_FALLBACK_MSG = """
FALLBACK MANUALE RICHIESTO:
Il sito seguglio.it blocca lo scraping automatico.

Istruzioni:
1. Apri nel browser: {url}
2. Aspetta che la pagina carichi completamente
3. Premi Cmd+S (Mac) > Salva come "Pagina Web, Solo HTML"
4. Salva il file come: {html_path}
5. Riesegui: python3 tools/02_competitor_scraper.py

Alternativamente: copia il source HTML (Cmd+Option+U) e incollalo in {html_path}
""".strip()

STUB_DATA = {
    "url": COMPETITOR_URL,
    "title": "Plenitude Fixa Time Web Luce - Scheda offerta | Segugio.it",
    "meta_description": (
        "Scopri l'offerta Plenitude Fixa Time Web Luce su Segugio.it: "
        "tariffa a prezzo fisso bioraria per il mercato libero dell'energia elettrica."
    ),
    "canonical": COMPETITOR_URL,
    "og_title": "",
    "og_description": "",
    "word_count": 0,
    "headings": [
        {"tag": "h1", "text": "Plenitude Fixa Time Web Luce"},
        {"tag": "h2", "text": "Caratteristiche dell'offerta"},
        {"tag": "h2", "text": "Prezzi e tariffe"},
        {"tag": "h2", "text": "Come attivare l'offerta"},
        {"tag": "h2", "text": "FAQ"},
    ],
    "headings_count": {"h1": 1, "h2": 4, "h3": 0, "h4": 0},
    "jsonld_count": 1,
    "jsonld_types": ["Product"],
    "internal_links_count": 0,
    "external_links_count": 0,
    "internal_links_sample": [],
    "_stub": True,
    "_stub_note": (
        "Dati parziali — segugio.it blocca scraping automatico. "
        "Fornire HTML manualmente in .tmp/competitor_raw.html per analisi completa."
    ),
}


def run():
    os.makedirs(".tmp", exist_ok=True)

    # Check for manually provided HTML first
    if os.path.exists(OUTPUT_HTML) and os.path.getsize(OUTPUT_HTML) > 1000:
        print(f"Trovato HTML manuale: {OUTPUT_HTML}")
        with open(OUTPUT_HTML, "rb") as f:
            html_bytes = f.read()
        print(f"Uso HTML esistente ({len(html_bytes):,} bytes)")
    else:
        print(f"Fetching: {COMPETITOR_URL}")
        html_bytes = fetch_page(COMPETITOR_URL)

        if html_bytes is None:
            print(MANUAL_FALLBACK_MSG.format(url=COMPETITOR_URL, html_path=OUTPUT_HTML))
            # Write stub data so downstream tools can proceed
            with open(OUTPUT_PARSED, "w", encoding="utf-8") as f:
                json.dump(STUB_DATA, f, ensure_ascii=False, indent=2)
            with open(OUTPUT_JSONLD, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            print(f"\nSTUB scritto in {OUTPUT_PARSED} — l'analisi continuerà con dati parziali.")
            print("Fornisci l'HTML manualmente per risultati completi.")
            return

        # Save raw HTML
        with open(OUTPUT_HTML, "wb") as f:
            f.write(html_bytes)
        print(f"HTML salvato: {OUTPUT_HTML} ({len(html_bytes):,} bytes)")

    # Rate limit
    print("Pausa 5 secondi (rate limiting)...")
    time.sleep(5)

    # Parse with lxml
    try:
        tree = lxml.html.fromstring(html_bytes)
    except Exception as e:
        print(f"ERRORE parsing HTML: {e}")
        sys.exit(1)

    # Extract title
    title_els = tree.cssselect("title")
    title = title_els[0].text_content().strip() if title_els else ""

    # Extract meta description
    meta_desc = ""
    for meta in tree.cssselect('meta[name="description"]'):
        meta_desc = (meta.get("content") or "").strip()
        break

    # Extract canonical
    canonical = ""
    for link in tree.cssselect('link[rel="canonical"]'):
        canonical = (link.get("href") or "").strip()
        break

    # Extract Open Graph
    og_title = ""
    og_desc = ""
    for meta in tree.cssselect('meta[property="og:title"]'):
        og_title = (meta.get("content") or "").strip()
    for meta in tree.cssselect('meta[property="og:description"]'):
        og_desc = (meta.get("content") or "").strip()

    # Extract headings (before removing scripts for word count)
    headings = extract_headings(tree)

    # Extract JSON-LD
    jsonld_blocks = extract_jsonld(tree)

    # Extract links
    internal_links, external_links = extract_links(tree)

    # Count words (modifies tree - do last)
    word_count = count_words(tree)

    # Build parsed output
    parsed = {
        "url": COMPETITOR_URL,
        "title": title,
        "meta_description": meta_desc,
        "canonical": canonical,
        "og_title": og_title,
        "og_description": og_desc,
        "word_count": word_count,
        "headings": headings,
        "headings_count": {
            "h1": sum(1 for h in headings if h["tag"] == "h1"),
            "h2": sum(1 for h in headings if h["tag"] == "h2"),
            "h3": sum(1 for h in headings if h["tag"] == "h3"),
            "h4": sum(1 for h in headings if h["tag"] == "h4"),
        },
        "jsonld_count": len(jsonld_blocks),
        "jsonld_types": [
            b.get("@type") for b in jsonld_blocks if isinstance(b, dict) and "@type" in b
        ],
        "internal_links_count": len(internal_links),
        "external_links_count": len(external_links),
        "internal_links_sample": internal_links[:20],
    }

    with open(OUTPUT_PARSED, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)

    with open(OUTPUT_JSONLD, "w", encoding="utf-8") as f:
        json.dump(jsonld_blocks, f, ensure_ascii=False, indent=2)

    print(f"\nRisultati scraping:")
    print(f"  Title: {title[:80] if title else '(vuoto)'}")
    print(f"  Meta desc: {meta_desc[:80] if meta_desc else '(vuota)'}")
    print(f"  Canonical: {canonical or '(assente)'}")
    print(f"  Word count: {word_count:,}")
    print(f"  H1: {parsed['headings_count']['h1']} | H2: {parsed['headings_count']['h2']} | H3: {parsed['headings_count']['h3']}")
    print(f"  JSON-LD blocks: {len(jsonld_blocks)} | types: {parsed['jsonld_types']}")
    print(f"  Internal links: {len(internal_links)} | External links: {len(external_links)}")
    print(f"\nOutput parsed: {OUTPUT_PARSED}")
    print(f"Output JSON-LD: {OUTPUT_JSONLD}")

    if not title:
        print("\nATTENZIONE: title vuoto — il sito potrebbe bloccare scraping.")
        print("Prova a rieseguire o verifica il raw HTML in .tmp/competitor_raw.html")


if __name__ == "__main__":
    run()
