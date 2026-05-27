#!/usr/bin/env python3
"""Deep email recovery for not_found rows in email_finder_with_regions.csv.

Methods (in order):
  1. Re-scrape with extended paths + realistic UA
  2. Wayback Machine snapshot of /contatti or /chi-siamo
  3. WHOIS registrant email
  4. Pattern inference (redazione@, info@) + MX DNS validation
"""

import csv
import re
import socket
import ssl
import sys
import time
from urllib.parse import urlparse, urljoin

import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    import whois as whois_lib
except ImportError:
    whois_lib = None

try:
    import dns.resolver
except ImportError:
    dns = None


INPUT = "work/team-kit/skills/pr-email-finder/output/email_finder_with_regions.csv"
OUTPUT = "work/team-kit/skills/pr-email-finder/output/email_finder_recovered_deep.csv"

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

# Email che NON vogliamo (tecnico, pubblicità, abuse, privacy)
BLACKLIST_PREFIXES = {
    "abuse", "postmaster", "hostmaster", "webmaster", "noreply", "no-reply",
    "donotreply", "privacy", "dpo", "gdpr", "pubblicita", "advertising",
    "marketing", "commerciale", "amministrazione", "billing",
}

# Path da provare in ordine di preferenza
PATHS_TO_TRY = [
    "/contatti", "/contatti/", "/contatto", "/contact",
    "/chi-siamo", "/chi-siamo/", "/redazione", "/redazione/",
    "/about", "/about-us", "/staff", "/staff/",
    "/privacy", "/privacy-policy",  # spesso contiene email DPO/redazione
    "/note-legali", "/cookie-policy",
    "/",  # homepage fallback
]


def classify_email(email):
    """Classifica email: redazionale, neutra, tecnica/blacklist."""
    local = email.split("@")[0].lower()
    if any(local.startswith(b) or local == b for b in BLACKLIST_PREFIXES):
        return "blacklist"
    if any(k in local for k in ["redazione", "redaz", "editor", "news", "notizie", "press"]):
        return "redazionale"
    if local in ("info", "contact", "contatti", "contatto", "segreteria", "direzione"):
        return "neutra"
    return "altro"


def pick_best_email(emails, domain):
    """Da lista di email candidate, scegli la migliore.

    Priorità: redazionale > neutra > altro. Stesso dominio preferito.
    """
    if not emails:
        return None
    domain_clean = domain.replace("www.", "").lower()
    scored = []
    for e in emails:
        e = e.lower().strip()
        cls = classify_email(e)
        if cls == "blacklist":
            continue
        prio = {"redazionale": 0, "neutra": 1, "altro": 2}[cls]
        same_domain = 0 if domain_clean in e else 1
        scored.append((prio, same_domain, e))
    if not scored:
        return None
    scored.sort()
    return scored[0][2]


def extract_emails(text):
    if not text:
        return []
    raw = EMAIL_RE.findall(text)
    # filtra falsi positivi
    out = []
    for e in raw:
        if e.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")):
            continue
        if "example.com" in e or "domain.com" in e or "yoursite" in e:
            continue
        out.append(e)
    return out


def fetch(url, timeout=8):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, verify=False, allow_redirects=True)
        if r.status_code == 200:
            return r.text
    except Exception:
        pass
    return None


def method_rescrape(domain):
    """Re-scrape sito con path estesi e UA realistico."""
    base = domain.rstrip("/")
    parsed = urlparse(base)
    netloc = parsed.netloc or parsed.path
    found_emails = []
    for path in PATHS_TO_TRY:
        url = urljoin(base + "/", path.lstrip("/"))
        html = fetch(url)
        if not html:
            continue
        emails = extract_emails(html)
        # cerca anche mailto: nel raw
        mailtos = re.findall(r"mailto:([^\"'>\s?]+)", html, re.IGNORECASE)
        emails.extend(mailtos)
        # decode entity HTML &#64; etc
        decoded = html.replace("&#64;", "@").replace("(at)", "@").replace("[at]", "@").replace(" @ ", "@")
        emails.extend(extract_emails(decoded))
        if emails:
            found_emails.extend(emails)
            # se troviamo già su /contatti o /redazione → stop subito
            if path in ("/contatti", "/contatti/", "/redazione", "/redazione/", "/chi-siamo", "/chi-siamo/"):
                break
        time.sleep(0.3)
    return list(set(found_emails))


def method_wayback(domain):
    """Cerca snapshot Wayback Machine di pagina contatti."""
    base = domain.rstrip("/")
    found = []
    for path in ["/contatti", "/chi-siamo", "/redazione"]:
        target = base + path
        api = f"https://archive.org/wayback/available?url={target}"
        try:
            r = requests.get(api, headers=HEADERS, timeout=10)
            if r.status_code != 200:
                continue
            data = r.json()
            snap = data.get("archived_snapshots", {}).get("closest", {})
            if not snap or not snap.get("available"):
                continue
            snap_url = snap.get("url")
            if not snap_url:
                continue
            html = fetch(snap_url, timeout=15)
            if html:
                emails = extract_emails(html)
                # filtra: non vogliamo email archive.org
                emails = [e for e in emails if "archive.org" not in e and "web.archive" not in e]
                found.extend(emails)
                if found:
                    break
        except Exception:
            continue
        time.sleep(0.5)
    return list(set(found))


def method_whois(domain):
    """Estrai email da WHOIS record."""
    if not whois_lib:
        return []
    parsed = urlparse(domain)
    netloc = parsed.netloc or parsed.path
    netloc = netloc.replace("www.", "")
    try:
        w = whois_lib.whois(netloc)
        emails = w.emails if hasattr(w, "emails") else None
        if isinstance(emails, str):
            emails = [emails]
        if not emails:
            return []
        # filtra registrar email (godaddy, register.it, aruba)
        filtered = []
        for e in emails:
            e_low = e.lower()
            if any(reg in e_low for reg in ["aruba", "godaddy", "register.it", "namecheap",
                                              "ovh", "ionos", "gandi", "tucows", "enom",
                                              "epik", "porkbun", "dynadot", "markmonitor"]):
                continue
            filtered.append(e)
        return filtered
    except Exception:
        return []


def method_dns_mx_check(domain_clean):
    """Verifica MX record per validare che dominio possa ricevere email."""
    if not dns:
        return True  # assume valid se DNS lib mancante
    try:
        answers = dns.resolver.resolve(domain_clean, "MX", lifetime=5)
        return len(answers) > 0
    except Exception:
        return False


def method_inference(domain):
    """Genera email pattern comuni + valida MX."""
    parsed = urlparse(domain)
    netloc = parsed.netloc or parsed.path
    netloc = netloc.replace("www.", "").lower()
    if not netloc:
        return []
    has_mx = method_dns_mx_check(netloc)
    if not has_mx:
        return []
    # genera SOLO redazione@ — più affidabile per testate
    return [f"redazione@{netloc}"]


def recover_one(row):
    domain = row["dominio"]
    nome = row["giornale"]
    regione = row["regione"]
    print(f"\n[*] {nome} ({regione}) — {domain}", flush=True)

    # Method 1: re-scrape
    print("  [1] re-scrape...", end=" ", flush=True)
    emails = method_rescrape(domain)
    best = pick_best_email(emails, domain)
    if best:
        print(f"OK → {best}")
        return best, "rescrape", "trovata su path esteso", classify_email(best)
    print("none")

    # Method 2: wayback
    print("  [2] wayback...", end=" ", flush=True)
    emails = method_wayback(domain)
    best = pick_best_email(emails, domain)
    if best:
        print(f"OK → {best}")
        return best, "wayback", "snapshot archive.org", classify_email(best)
    print("none")

    # Method 3: whois
    print("  [3] whois...", end=" ", flush=True)
    emails = method_whois(domain)
    best = pick_best_email(emails, domain)
    if best:
        print(f"OK → {best}")
        return best, "whois", "registrant email", classify_email(best)
    print("none")

    # Method 4: inference + MX check
    print("  [4] inference+MX...", end=" ", flush=True)
    emails = method_inference(domain)
    if emails:
        e = emails[0]
        print(f"OK → {e}")
        return e, "inference", "pattern redazione@ + MX valido", "inferita"
    print("none")

    print("  [X] tutti falliti")
    return None, "none", "5 metodi falliti", None


def main():
    # Leggi tutte le righe
    with open(INPUT, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    not_found = [r for r in rows if r["tipo"] == "not_found"]
    print(f"Trovate {len(not_found)} righe not_found")

    # Priorità regione: Liguria, Friuli, Marche, Trentino, Toscana
    priority = {"Liguria": 0, "Friuli Venezia Giulia": 1, "Marche": 2, "Trentino Alto Adige": 3, "Toscana": 4}
    not_found.sort(key=lambda r: priority.get(r["regione"], 99))

    results = []
    for row in not_found:
        email, metodo, note, cls = recover_one(row)
        new_row = {
            "dominio": row["dominio"],
            "giornale": row["giornale"],
            "regione": row["regione"],
            "mail_trovata": email or "",
            "tipo": cls if email else "not_found_after_deep",
            "metodo_recovery": metodo,
            "note": note,
        }
        results.append(new_row)
        time.sleep(0.5)

    # Scrivi output
    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "dominio", "giornale", "regione", "mail_trovata", "tipo", "metodo_recovery", "note"
        ])
        writer.writeheader()
        writer.writerows(results)

    # Stats
    recovered = sum(1 for r in results if r["mail_trovata"])
    print(f"\n=== STATS ===")
    print(f"Recovered: {recovered}/{len(results)}")
    print(f"Output: {OUTPUT}")
    methods = {}
    for r in results:
        m = r["metodo_recovery"]
        methods[m] = methods.get(m, 0) + 1
    for m, n in sorted(methods.items(), key=lambda x: -x[1]):
        print(f"  {m}: {n}")


if __name__ == "__main__":
    main()
