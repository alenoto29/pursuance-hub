#!/usr/bin/env python3
"""00_extract_authors.py — da article_urls.json a articles.json.

Input : <run-dir>/.tmp/article_urls.json  [{article_url, publisher, title}]
Output: <run-dir>/.tmp/articles.json       [+ author_name, date, author_page_url]

Estrazione: newspaper4k (primario) -> fallback BS4 su <meta name=author> /
<a rel=author>. author_page_url e best-effort (puo essere None).
Nessun LLM. Rete solo verso gli URL gia scoperti dall'agent.
"""
import argparse
import json
import time
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def extract_author_from_html(html, url):
    """Pura: estrae {author_name, author_page_url} da HTML grezzo. None se assenti."""
    soup = BeautifulSoup(html, "lxml")
    name = None
    meta = soup.find("meta", attrs={"name": "author"})
    if meta and meta.get("content"):
        name = meta["content"].strip()
    if not name:
        a = soup.find("a", attrs={"rel": "author"})
        if a and a.get_text(strip=True):
            name = a.get_text(strip=True)

    page_url = None
    link = soup.find("link", attrs={"rel": "author"})
    if link and link.get("href"):
        page_url = urljoin(url, link["href"])
    if not page_url:
        a = soup.find("a", attrs={"rel": "author"})
        if a and a.get("href"):
            page_url = urljoin(url, a["href"])

    return {"author_name": name, "author_page_url": page_url}


def _newspaper_extract(url):
    """newspaper4k: ritorna (author_name, date, html) o (None, None, html) on partial."""
    from newspaper import Article
    art = Article(url)
    art.download()
    art.parse()
    name = art.authors[0] if art.authors else None
    date = art.publish_date.date().isoformat() if art.publish_date else None
    return name, date, art.html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run = Path(args.run_dir)
    urls = json.loads((run / ".tmp" / "article_urls.json").read_text())

    out = []
    for u in urls:
        url = u["article_url"]
        name = date = page = None
        try:
            name, date, html = _newspaper_extract(url)
            if not name or not page:
                fb = extract_author_from_html(html, url)
                name = name or fb["author_name"]
                page = fb["author_page_url"]
        except Exception as e:
            print(f"  SKIP {url}: {e}")
            continue
        if not name:
            print(f"  SKIP {url}: no author")
            continue
        out.append({
            "article_url": url,
            "title": u.get("title", ""),
            "date": date,
            "publisher": u["publisher"],
            "author_name": name,
            "author_page_url": page,
        })
        time.sleep(1)

    (run / ".tmp" / "articles.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"\n{len(out)} autori estratti -> .tmp/articles.json")


if __name__ == "__main__":
    main()
