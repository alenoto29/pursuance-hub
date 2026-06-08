#!/usr/bin/env python3
"""01_crawl_emails.py — email reali dal DOM. MAI pattern-predicted.

Input : <run-dir>/.tmp/approved.json   (subset di articles.json approvato al gate umano)
Output: <run-dir>/.tmp/enriched.json   (+ email, email_source_url; 'not_found' se assente)

Per ogni giornalista: GET author_page_url -> estrai email dal DOM. Se nessuna ->
GET pagina /contatti del publisher (fallback redazione). Email scritta SOLO se
trovata nel DOM e RFC-valida. Nessun pattern, nessuna invenzione.
"""
import argparse
import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
GENERIC_LOCAL = ("redazione", "info", "contatti", "contact", "redaccion", "info", "presse")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; papernest-outreach-research/1.0)"}


def extract_emails(html):
    """Pura: tutte le email RFC-like nel DOM (mailto + testo). Lista dedup, ordine d'apparizione."""
    soup = BeautifulSoup(html, "lxml")
    found = []
    for a in soup.select("a[href^=mailto]"):
        addr = a["href"].replace("mailto:", "").split("?")[0].strip()
        if addr and addr not in found:
            found.append(addr)
    for m in EMAIL_RE.findall(soup.get_text(" ")):
        if m not in found:
            found.append(m)
    return [e for e in found if is_real_email(e)]


def is_real_email(email):
    """Pura: validazione RFC-like minima (un solo @, dominio con punto, no spazi)."""
    return bool(EMAIL_RE.fullmatch(email or ""))


def pick_best_email(emails, publisher):
    """Pura: personale > generica. None se lista vuota."""
    if not emails:
        return None
    personal = [e for e in emails if e.split("@")[0].lower() not in GENERIC_LOCAL]
    return personal[0] if personal else emails[0]


def _fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            return r.text
    except Exception as e:
        print(f"  fetch fail {url}: {e}")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run = Path(args.run_dir)
    approved = json.loads((run / ".tmp" / "approved.json").read_text())

    out = []
    for j in approved:
        email = "not_found"
        source = ""
        page = j.get("author_page_url")
        if page:
            html = _fetch(page)
            if html:
                best = pick_best_email(extract_emails(html), j["publisher"])
                if best:
                    email, source = best, page
        if email == "not_found":
            contatti = f"https://{j['publisher']}/contatti"
            html = _fetch(contatti)
            if html:
                best = pick_best_email(extract_emails(html), j["publisher"])
                if best:
                    email, source = best, contatti
        out.append({**j, "email": email, "email_source_url": source})
        time.sleep(1)

    (run / ".tmp" / "enriched.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    real = sum(1 for o in out if o["email"] != "not_found")
    print(f"\n{real}/{len(out)} email reali trovate -> .tmp/enriched.json")


if __name__ == "__main__":
    main()
