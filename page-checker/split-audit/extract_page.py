#!/usr/bin/env python3
"""Estrae da un HTML papernest.it il contenuto auditabile (testo, heading, link, tabelle).
Self-contained per la pipeline split-audit. Esclude script/style/nav/footer e ppn-cta.

Uso: python3 extract_page.py <source.html> <output.json> <page_url>
"""
import json
import re
import sys
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def normalize_space(value):
    return re.sub(r"\s+", " ", value or "").strip()


def extract(source_path, page_url):
    with open(source_path, encoding="utf-8") as source:
        soup = BeautifulSoup(source.read(), "html.parser")

    h1 = soup.find("h1")
    article = h1.find_parent("article") if h1 else soup.find("article")
    if article is None:
        raise SystemExit("Article container not found")

    for tag in article.find_all(["script", "style", "nav", "footer"]):
        tag.decompose()
    for tag in article.find_all(lambda node: node.name and node.name.startswith("ppn-cta")):
        tag.decompose()

    headings = []
    sections = []
    current_h2 = "Introduzione"
    current_parts = []
    for tag in article.find_all(["h1", "h2", "h3", "h4", "p", "li", "summary"]):
        text = normalize_space(tag.get_text(" ", strip=True))
        if not text:
            continue
        if tag.name in {"h1", "h2", "h3", "h4"}:
            headings.append({"level": tag.name, "text": text})
        if tag.name == "h2":
            if current_parts:
                sections.append({"heading": current_h2, "text": "\n".join(current_parts)})
            current_h2 = text
            current_parts = []
        elif tag.name not in {"h1", "h3", "h4", "summary"}:
            current_parts.append(text)
    if current_parts:
        sections.append({"heading": current_h2, "text": "\n".join(current_parts)})

    links = []
    current_h2 = "Introduzione"
    for tag in article.find_all(["h2", "a"]):
        if tag.name == "h2":
            current_h2 = normalize_space(tag.get_text(" ", strip=True))
            continue
        href = tag.get("href", "")
        absolute = urljoin(page_url, href)
        if "papernest.it" not in absolute or href.startswith(("tel:", "mailto:")):
            continue
        links.append({
            "anchor": normalize_space(tag.get_text(" ", strip=True)),
            "href": absolute.split("#", 1)[0].split("?", 1)[0],
            "section": current_h2,
            "rel": tag.get("rel", []),
        })

    tables = []
    for table in article.find_all("table"):
        parent_classes = []
        for parent in table.parents:
            parent_classes.extend(parent.get("class", []))
            if parent is article:
                break
        tables.append({
            "text": normalize_space(table.get_text(" ", strip=True))[:500],
            "has_table_container_wrapper": any("table-container" in cls for cls in parent_classes),
        })

    paragraphs = [
        normalize_space(tag.get_text(" ", strip=True))
        for tag in article.find_all("p")
        if normalize_space(tag.get_text(" ", strip=True))
    ]
    return {
        "h1": normalize_space(h1.get_text(" ", strip=True)) if h1 else "",
        "url": page_url,
        "headings": headings,
        "sections": sections,
        "paragraphs": paragraphs,
        "text": "\n".join(paragraphs),
        "links": links,
        "tables": tables,
        "word_count": sum(len(re.findall(r"\b\w+\b", p)) for p in paragraphs),
    }


def main():
    source_path, output_path, page_url = sys.argv[1:4]
    result = extract(source_path, page_url)
    with open(output_path, "w", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
    print(f"extracted: {len(result['headings'])} headings, "
          f"{len(result['sections'])} sections, {len(result['links'])} links, "
          f"{result['word_count']} words")


if __name__ == "__main__":
    main()
