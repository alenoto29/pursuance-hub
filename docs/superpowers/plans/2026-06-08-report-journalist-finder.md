# report-journalist-finder Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Skill standalone cross-market (IT/ES/FR) che, dato un report + topic + angolo, scopre giornalisti in-target via WebSearch e ne scrapa l'email solo se 100% reale, producendo un CSV per outreach.

**Architecture:** L'agent (SKILL.md) fa la parte LLM — legge il report, genera `query_plan.json`, esegue `WebSearch` per scoprire URL articoli. Tre script Python deterministici fanno il resto: `00_extract_authors.py` (newspaper4k → autori), gate umano, `01_crawl_emails.py` (requests+BS4 → email reali dal DOM), `02_write_csv.py` (dedup + QA gates + CSV). Nessuna API key, nessun pattern-prediction email.

**Tech Stack:** Python 3.9+, newspaper4k, requests, beautifulsoup4, lxml. Test deterministici via `run_tests.py` (convenzione PR engine, zero rete/LLM nei test).

**Spec:** `docs/superpowers/specs/2026-06-08-report-journalist-finder-design.md`
**ADR:** `vault/decisions/2026-06-08_report-journalist-finder-real-emails-only.md`

---

## File Structure

```
work/team-kit/skills/report-journalist-finder/
  SKILL.md                       # spec agent-facing (Intent/Gotchas/Runtime Rules/Workflow)
  requirements.txt               # newspaper4k, requests, beautifulsoup4, lxml
  tools/
    00_extract_authors.py        # newspaper4k + BS4 fallback → articles.json
    01_crawl_emails.py           # requests+BS4 → enriched.json (email reali o not_found)
    02_write_csv.py              # dedup + QA gates → CSV
  references/
    seed_publishers.json         # publisher default per market IT/ES/FR
    email_rules.md               # doc anti-hallucination per il team
  tests/
    run_tests.py                 # test deterministici funzioni pure
    fixtures/
      author_page_with_email.html
      author_page_no_email.html
      article_meta_author.html
  runs/                          # GITIGNORED — output/checkpoint per run
```

**Responsabilità per file:**
- `00_extract_authors.py` — da `article_urls.json` (URL scoperti dall'agent) a `articles.json` (autore + author_page_url). Funzione pura testabile: `extract_author_from_html(html, url)`.
- `01_crawl_emails.py` — da `approved.json` (subset post-gate) a `enriched.json`. Funzioni pure: `extract_emails(html)`, `pick_best_email(emails, publisher)`, `is_real_email(email)`.
- `02_write_csv.py` — da `enriched.json` a CSV. Funzioni pure: `dedup_journalists(rows)`, `qa_gates(rows)`.

**Run directory**: ogni script prende `--run-dir <path>` che punta a `runs/[MARKET]_[TOPIC]_[DATE]/`. Legge/scrive `.tmp/` e `OUTPUT/` lì dentro.

---

## Task 1: Scaffold skill + gitignore + requirements

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/requirements.txt`
- Create: `work/team-kit/skills/report-journalist-finder/.gitignore`
- Modify: `.gitignore` (root) — aggiungi runs/ pattern

- [ ] **Step 1: Create requirements.txt**

Create `work/team-kit/skills/report-journalist-finder/requirements.txt`:

```
newspaper4k>=0.9.3
requests>=2.31
beautifulsoup4>=4.12
lxml>=5.0
```

- [ ] **Step 2: Create skill-local .gitignore**

Create `work/team-kit/skills/report-journalist-finder/.gitignore`:

```
runs/
__pycache__/
*.pyc
```

- [ ] **Step 3: Verify deps install (newspaper4k missing)**

Run: `python3 -c "import newspaper" 2>&1 | head -1`
Expected: `ModuleNotFoundError: No module named 'newspaper'` (conferma che va installato)

Run: `python3 -m venv /tmp/rjf-venv && /tmp/rjf-venv/bin/pip install -q -r work/team-kit/skills/report-journalist-finder/requirements.txt && /tmp/rjf-venv/bin/python -c "import newspaper, bs4, requests; print('deps OK')"`
Expected: `deps OK`

- [ ] **Step 4: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/requirements.txt work/team-kit/skills/report-journalist-finder/.gitignore
git commit -m "add: scaffold report-journalist-finder skill (requirements + gitignore)"
```

---

## Task 2: seed_publishers.json (default per market)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/references/seed_publishers.json`

- [ ] **Step 1: Create seed_publishers.json**

Create the file with default in-target publishers per market:

```json
{
  "IT": [
    "corriere.it", "ilsole24ore.com", "repubblica.it", "lastampa.it",
    "qualenergia.it", "money.it", "wired.it", "ilpost.it",
    "huffingtonpost.it", "ansa.it", "startmag.it", "canaleenergia.com"
  ],
  "ES": [
    "elpais.com", "cincodias.elpais.com", "elconfidencial.com",
    "eleconomista.es", "expansion.com", "energynews.es",
    "energias-renovables.com", "elperiodicodelaenergia.com"
  ],
  "FR": [
    "lemonde.fr", "lefigaro.fr", "lesechos.fr",
    "lexpansion.lexpress.fr", "revolution-energetique.com",
    "actu-environnement.com", "connaissancedesenergies.org", "latribune.fr"
  ]
}
```

- [ ] **Step 2: Verify valid JSON**

Run: `python3 -c "import json; d=json.load(open('work/team-kit/skills/report-journalist-finder/references/seed_publishers.json')); print(sorted(d.keys()), sum(len(v) for v in d.values()), 'publishers')"`
Expected: `['ES', 'FR', 'IT'] 28 publishers`

- [ ] **Step 3: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/references/seed_publishers.json
git commit -m "add: seed publishers per market (IT/ES/FR) for report-journalist-finder"
```

---

## Task 3: 00_extract_authors.py — author extraction (TDD)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/tools/00_extract_authors.py`
- Create: `work/team-kit/skills/report-journalist-finder/tests/fixtures/article_meta_author.html`
- Test: `work/team-kit/skills/report-journalist-finder/tests/run_tests.py` (creato qui, esteso dopo)

- [ ] **Step 1: Create test fixture**

Create `tests/fixtures/article_meta_author.html`:

```html
<!DOCTYPE html>
<html><head>
<meta name="author" content="Federico Fubini">
<link rel="author" href="https://www.corriere.it/autori/federico-fubini/">
</head><body>
<a rel="author" href="/autori/federico-fubini/">Federico Fubini</a>
<p>Articolo sul caro bollette.</p>
</body></html>
```

- [ ] **Step 2: Write the failing test**

Create `tests/run_tests.py`:

```python
#!/usr/bin/env python3
"""run_tests.py — test deterministici report-journalist-finder. Zero rete, zero LLM.

    python3 run_tests.py    # exit 0 = tutti pass
"""
import importlib.util
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
FIX = Path(__file__).resolve().parent / "fixtures"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


extract = load("extract", TOOLS / "00_extract_authors.py")

PASS, FAIL = 0, 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}")


# --- 00_extract_authors.extract_author_from_html ---
print("00_extract_authors")
html = (FIX / "article_meta_author.html").read_text()
res = extract.extract_author_from_html(html, "https://www.corriere.it/economia/art.html")
check("author name from meta", res["author_name"] == "Federico Fubini")
check("author_page_url absolutized", res["author_page_url"] == "https://www.corriere.it/autori/federico-fubini/")

res2 = extract.extract_author_from_html("<html><head></head><body>no author</body></html>", "https://x.it/a")
check("no author -> None name", res2["author_name"] is None)
check("no author_page -> None", res2["author_page_url"] is None)

print(f"\n{PASS} pass, {FAIL} fail")
sys.exit(1 if FAIL else 0)
```

- [ ] **Step 3: Run test to verify it fails**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: FAIL — `No module named` / `extract_author_from_html` non esiste (file 00 non ancora creato)

- [ ] **Step 4: Write 00_extract_authors.py**

Create `tools/00_extract_authors.py`:

```python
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
```

- [ ] **Step 5: Run test to verify it passes**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: PASS su tutti i 4 check di `00_extract_authors`

- [ ] **Step 6: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/tools/00_extract_authors.py work/team-kit/skills/report-journalist-finder/tests/
git commit -m "add: 00_extract_authors.py + tests (author extraction newspaper4k+BS4)"
```

---

## Task 4: 01_crawl_emails.py — real-email scraping (TDD)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/tools/01_crawl_emails.py`
- Create: `tests/fixtures/author_page_with_email.html`
- Create: `tests/fixtures/author_page_no_email.html`
- Modify: `tests/run_tests.py` (estendi)

- [ ] **Step 1: Create fixtures**

Create `tests/fixtures/author_page_with_email.html`:

```html
<!DOCTYPE html>
<html><body>
<div class="bio">Federico Fubini, giornalista economico.
Contatti: <a href="mailto:ffubini@rcs.it">ffubini@rcs.it</a></div>
<footer>Redazione generale: redazione@corriere.it</footer>
</body></html>
```

Create `tests/fixtures/author_page_no_email.html`:

```html
<!DOCTYPE html>
<html><body>
<div class="bio">Giornalista senza email pubblicata.</div>
</body></html>
```

- [ ] **Step 2: Write the failing tests (append to run_tests.py)**

In `tests/run_tests.py`, add after the `00_extract_authors` block (before the final print):

```python
# --- 01_crawl_emails ---
print("01_crawl_emails")
crawl = load("crawl", TOOLS / "01_crawl_emails.py")

html_ok = (FIX / "author_page_with_email.html").read_text()
emails = crawl.extract_emails(html_ok)
check("finds personal email", "ffubini@rcs.it" in emails)
check("finds generic email", "redazione@corriere.it" in emails)

html_none = (FIX / "author_page_no_email.html").read_text()
check("no email -> empty list", crawl.extract_emails(html_none) == [])

check("is_real rejects fake", crawl.is_real_email("not-an-email") is False)
check("is_real accepts valid", crawl.is_real_email("ffubini@rcs.it") is True)

best = crawl.pick_best_email(["redazione@corriere.it", "ffubini@rcs.it"], "corriere.it")
check("personal beats generic", best == "ffubini@rcs.it")
check("only generic -> returns generic", crawl.pick_best_email(["redazione@money.it"], "money.it") == "redazione@money.it")
check("empty -> None", crawl.pick_best_email([], "x.it") is None)
```

Note: il `load("crawl", ...)` deve stare DOPO `extract = load(...)` in cima — qui è inline nel blocco per chiarezza; spostarlo in cima accanto agli altri `load()` se preferito.

- [ ] **Step 3: Run test to verify it fails**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: FAIL — `01_crawl_emails.py` non esiste

- [ ] **Step 4: Write 01_crawl_emails.py**

Create `tools/01_crawl_emails.py`:

```python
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
```

- [ ] **Step 5: Move the `crawl = load(...)` line to top with other loads**

In `tests/run_tests.py`, ensure near the top (after `extract = load(...)`):

```python
crawl = load("crawl", TOOLS / "01_crawl_emails.py")
```

And remove the inline `crawl = load(...)` from the 01 block.

- [ ] **Step 6: Run test to verify it passes**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: PASS su tutti i check (00 + 01)

- [ ] **Step 7: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/tools/01_crawl_emails.py work/team-kit/skills/report-journalist-finder/tests/
git commit -m "add: 01_crawl_emails.py + tests (real-email DOM scraping, no patterns)"
```

---

## Task 5: 02_write_csv.py — dedup + QA gates + CSV (TDD)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/tools/02_write_csv.py`
- Modify: `tests/run_tests.py` (estendi)

- [ ] **Step 1: Write the failing tests (append to run_tests.py, before final print)**

Add to `tests/run_tests.py`:

```python
# --- 02_write_csv ---
print("02_write_csv")
wr = load("wr", TOOLS / "02_write_csv.py")

rows = [
    {"author_name": "Mario Rossi", "publisher": "corriere.it", "email": "m.rossi@rcs.it",
     "email_source_url": "https://corriere.it/autori/mario-rossi", "article_url": "https://corriere.it/a1"},
    {"author_name": "Mario Rossi", "publisher": "corriere.it", "email": "m.rossi@rcs.it",
     "email_source_url": "https://corriere.it/autori/mario-rossi", "article_url": "https://corriere.it/a2"},
    {"author_name": "Lucia Bianchi", "publisher": "money.it", "email": "not_found",
     "email_source_url": "", "article_url": "https://money.it/b1"},
]
deduped = wr.dedup_journalists(rows)
check("dedup by name+publisher", len(deduped) == 2)

ok, errors = wr.qa_gates(deduped, market="IT")
check("valid rows pass QA", ok is True and errors == [])

bad = [{"author_name": "X", "publisher": "y.it", "email": "x@y.it",
        "email_source_url": "", "article_url": "https://y.it/a"}]
ok2, err2 = wr.qa_gates(bad, market="IT")
check("email without source_url fails QA", ok2 is False)

bad_market_rows = deduped
ok3, err3 = wr.qa_gates(bad_market_rows, market="DE")
check("invalid market fails QA", ok3 is False)

no_proof = [{"author_name": "X", "publisher": "y.it", "email": "not_found",
             "email_source_url": "", "article_url": ""}]
ok4, err4 = wr.qa_gates(no_proof, market="IT")
check("missing articolo_prova fails QA", ok4 is False)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: FAIL — `02_write_csv.py` non esiste

- [ ] **Step 3: Write 02_write_csv.py**

Create `tools/02_write_csv.py`:

```python
#!/usr/bin/env python3
"""02_write_csv.py — dedup + QA gates + scrittura CSV finale.

Input : <run-dir>/.tmp/enriched.json
Output: <run-dir>/OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv

QA gates (exit 1 su violazione, CSV non scritto):
  - email != not_found  =>  email_source_url non vuoto (consistenza, anti-hallucination)
  - articolo_prova presente per ogni riga
  - nessun duplicato author_name+publisher
  - market in {IT, ES, FR}
"""
import argparse
import csv
import json
import sys
from pathlib import Path

VALID_MARKETS = {"IT", "ES", "FR"}
COLUMNS = ["giornalista", "publisher", "email", "email_source_url",
           "articolo_prova", "topic", "angolo", "market", "note"]


def dedup_journalists(rows):
    """Pura: 1 riga per author_name+publisher (tiene la prima occorrenza)."""
    seen = set()
    out = []
    for r in rows:
        key = (r["author_name"].strip().lower(), r["publisher"].strip().lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def qa_gates(rows, market):
    """Pura: (ok, errors). Non scrive niente."""
    errors = []
    if market not in VALID_MARKETS:
        errors.append(f"market invalido: {market}")
    seen = set()
    for r in rows:
        who = f"{r.get('author_name')}@{r.get('publisher')}"
        if r.get("email", "not_found") != "not_found" and not r.get("email_source_url"):
            errors.append(f"{who}: email senza email_source_url (anti-hallucination)")
        if not r.get("article_url"):
            errors.append(f"{who}: articolo_prova mancante")
        key = (str(r.get("author_name")).lower(), str(r.get("publisher")).lower())
        if key in seen:
            errors.append(f"{who}: duplicato")
        seen.add(key)
    return (len(errors) == 0, errors)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--angle", required=True)
    ap.add_argument("--market", required=True)
    ap.add_argument("--date", required=True, help="YYYY-MM-DD per nome file (riproducibile)")
    args = ap.parse_args()
    run = Path(args.run_dir)
    rows = json.loads((run / ".tmp" / "enriched.json").read_text())
    rows = dedup_journalists(rows)

    ok, errors = qa_gates(rows, args.market)
    if not ok:
        print("QA FAIL:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    out_dir = run / "OUTPUT"
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_topic = args.topic.lower().replace(" ", "-")
    path = out_dir / f"journalists_{args.market}_{safe_topic}_{args.date}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([
                r.get("author_name", ""), r.get("publisher", ""),
                r.get("email", "not_found"), r.get("email_source_url", ""),
                r.get("article_url", ""), args.topic, args.angle, args.market,
                r.get("note", ""),
            ])
    real = sum(1 for r in rows if r.get("email", "not_found") != "not_found")
    print(f"QA PASS. {len(rows)} righe ({real} con email reale) -> {path}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: PASS su tutti i check (00 + 01 + 02), output finale `N pass, 0 fail`, exit 0

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/tools/02_write_csv.py work/team-kit/skills/report-journalist-finder/tests/run_tests.py
git commit -m "add: 02_write_csv.py + tests (dedup + QA gates + CSV output)"
```

---

## Task 6: references/email_rules.md (doc anti-hallucination per team)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/references/email_rules.md`

- [ ] **Step 1: Write email_rules.md**

Create the file:

```markdown
# email_rules — solo email 100% reali

Questa skill scrive in CSV SOLO email realmente presenti nel DOM di una pagina
(author page o pagina contatti). Mai email dedotte da pattern. ADR:
`vault/decisions/2026-06-08_report-journalist-finder-real-emails-only.md`.

## Regole ferree

1. **Mai inventare / mai pattern**: niente `nome.cognome@dominio` dedotto. Se l'email
   non è scraped dal DOM → `email = "not_found"`.
2. **email_source_url obbligatorio**: ogni email reale ha l'URL da cui è stata estratta
   (la prova). Il QA gate (`02_write_csv.py`) blocca email senza source_url.
3. **Personale > generica**: se la pagina ha sia `m.rossi@rcs.it` che `redazione@corriere.it`,
   si scrive la personale. La generica (redazione/info/contatti) è fallback.
4. **not_found resta nel CSV**: una riga senza email è un target valido — il team cerca
   l'email a mano (LinkedIn). Non si scarta.

## Yield atteso

Basso. Le testate big (corriere, lemonde, elpais) raramente pubblicano l'email autore.
Il valore è la lista curata in-target + le poche email reali. Normale avere molti `not_found`.
```

- [ ] **Step 2: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/references/email_rules.md
git commit -m "add: email_rules.md (anti-hallucination doc for off-page team)"
```

---

## Task 7: SKILL.md (spec agent-facing)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/SKILL.md`

- [ ] **Step 1: Write SKILL.md**

Create the file following repo skill anatomy (Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates):

```markdown
---
name: report-journalist-finder
description: "Dato un report off-page + topic + angolo + market (IT/ES/FR), scopre giornalisti in-target via WebSearch e ne scrapa l'email SOLO se 100% reale (presente nel DOM di author page/contatti, mai pattern). Output CSV per outreach diretto. Strumento standalone del team off-page, distinto dalla Suite outreach. Attivare quando il team dice 'trova giornalisti per questo report' e fornisce report + topic + angolo + market."
---

# report-journalist-finder

Standalone, cross-market (IT/ES/FR). Input = un Report + topic + angolo → scopre giornalisti
in-target → scrapa email reali → CSV. Solo email tier A (scraped). Costo zero, nessuna API key.

## Intent
- Obiettivo: un CSV di giornalisti in-target per il report, con email 100% reali (o not_found).
- Ottimizza: precision + email reale. Sacrifica recall.
- Successo: il team apre il CSV, ha una lista curata + le email vere trovate, parte con l'outreach.
- Fallimento: email inventate/pattern, righe senza articolo-prova, market non valido.

## Gotchas
- **MAI pattern email** (`nome.cognome@dominio`): solo email scraped dal DOM. Altrimenti not_found.
  Vedi `references/email_rules.md` + ADR 2026-06-08.
- **WebSearch è tool agent, non Python**: la discovery URL la fai TU (agent), non uno script.
  Gli script Python partono da `article_urls.json` che TU scrivi.
- **author_page_url best-effort**: newspaper4k non sempre lo trova. Se manca, `01_crawl_emails.py`
  prova la pagina /contatti come fallback.
- **Yield basso atteso**: molte righe not_found è normale (testate big nascondono le email).
- **Gate umano obbligatorio** prima del crawling email: non sprecare richieste su non-approvati.
- **Freelance multi-testata**: 1 riga sola, publisher = testata articolo più on-topic.
- **runs/ è gitignored**: i dati di run non vanno committati.

## Runtime Rules
1. Leggi il report (`<run-dir>/INPUT/report.md`) PRIMA di generare query.
2. Carica `references/seed_publishers.json` per il market richiesto → seed query.
3. Genera `<run-dir>/.tmp/query_plan.json` (topic, angolo, market, language, topic_core,
   topic_expansion, queries [10-15, ~60% site: sui seed + ~40% open], seed_publishers).
4. Esegui `WebSearch` per ogni query → raccogli URL articoli on-topic. Scrivi
   `<run-dir>/.tmp/article_urls.json` [{article_url, publisher, title}].
5. Lancia `python3 tools/00_extract_authors.py --run-dir <run-dir>` → articles.json.
6. **STOP — gate umano**: mostra giornalisti unici (nome, publisher, articolo-prova).
   Chiedi quali approvare. Scrivi gli approvati in `<run-dir>/.tmp/approved.json`.
7. Lancia `python3 tools/01_crawl_emails.py --run-dir <run-dir>` → enriched.json.
8. Lancia `python3 tools/02_write_csv.py --run-dir <run-dir> --topic <T> --angle <A>
   --market <M> --date <YYYY-MM-DD>`. QA gate exit 0 obbligatorio.

## Test Prompt
1. "Trova giornalisti IT per questo report sul caro bollette" → query_plan + discovery +
   gate + email reali + CSV, QA PASS.
2. "Giornalista con email sulla author page" → email reale + email_source_url popolato.
3. "Giornalista senza email pubblicata" → not_found, riga comunque nel CSV.
4. "Market spagnolo" → query in spagnolo, seed ES, CSV market=ES.
5. "Email non trovata da nessuna parte" → not_found, MAI dedurre pattern.

## Input
- `<run-dir>/INPUT/report.md` (il report)
- `--topic`, `--angle`, `--market` (IT|ES|FR)
- `references/seed_publishers.json`, `references/email_rules.md`

## Workflow
```
1. Read report + seed_publishers[market]
2. Genera .tmp/query_plan.json (agent)
3. WebSearch ogni query → .tmp/article_urls.json (agent)
4. 00_extract_authors.py → .tmp/articles.json
5. ⛔ GATE UMANO → .tmp/approved.json
6. 01_crawl_emails.py → .tmp/enriched.json
7. 02_write_csv.py → OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv (QA exit 0)
```

## Output
- `OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv`
- Colonne: giornalista | publisher | email | email_source_url | articolo_prova | topic |
  angolo | market | note
- Checkpoint `.tmp/` (non committati).

## QA Gates
- `02_write_csv.py` exit 0: email reale ⇒ email_source_url non vuoto; articolo_prova presente;
  no duplicati nome+publisher; market valido.
- Gate umano: approvazione esplicita prima del crawling email.
```

- [ ] **Step 2: Verify frontmatter parses**

Run: `python3 -c "import re; t=open('work/team-kit/skills/report-journalist-finder/SKILL.md').read(); assert t.startswith('---'); assert 'name: report-journalist-finder' in t; print('SKILL.md frontmatter OK')"`
Expected: `SKILL.md frontmatter OK`

- [ ] **Step 3: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/SKILL.md
git commit -m "add: SKILL.md for report-journalist-finder (agent-facing spec)"
```

---

## Task 8: End-to-end smoke test (deterministico, no rete)

**Files:**
- Create: `work/team-kit/skills/report-journalist-finder/tests/smoke_e2e.py`

- [ ] **Step 1: Write the smoke test**

This exercises the deterministic chain (dedup → QA → CSV) on a fixed `enriched.json` without network. Create `tests/smoke_e2e.py`:

```python
#!/usr/bin/env python3
"""smoke_e2e.py — end-to-end deterministico del solo stage CSV (no rete).
Costruisce un run-dir temporaneo con enriched.json fisso, lancia 02_write_csv.py,
verifica che il CSV esca e abbia le righe attese.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"

enriched = [
    {"author_name": "Mario Rossi", "publisher": "corriere.it",
     "email": "m.rossi@rcs.it", "email_source_url": "https://corriere.it/autori/mario-rossi",
     "article_url": "https://corriere.it/a1", "note": ""},
    {"author_name": "Lucia Bianchi", "publisher": "money.it",
     "email": "not_found", "email_source_url": "",
     "article_url": "https://money.it/b1", "note": "freelance"},
]

with tempfile.TemporaryDirectory() as d:
    run = Path(d)
    (run / ".tmp").mkdir()
    (run / ".tmp" / "enriched.json").write_text(json.dumps(enriched))
    r = subprocess.run(
        [sys.executable, str(TOOLS / "02_write_csv.py"), "--run-dir", str(run),
         "--topic", "Bollette", "--angle", "caro 2025", "--market", "IT", "--date", "2026-06-08"],
        capture_output=True, text=True)
    assert r.returncode == 0, f"write_csv failed: {r.stderr}\n{r.stdout}"
    csvs = list((run / "OUTPUT").glob("*.csv"))
    assert len(csvs) == 1, f"expected 1 csv, got {csvs}"
    content = csvs[0].read_text()
    assert "Mario Rossi" in content and "m.rossi@rcs.it" in content
    assert "Lucia Bianchi" in content and "not_found" in content
    assert csvs[0].name == "journalists_IT_bollette_2026-06-08.csv"
    print("smoke_e2e PASS")
```

- [ ] **Step 2: Run the smoke test**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/smoke_e2e.py`
Expected: `smoke_e2e PASS`, exit 0

- [ ] **Step 3: Run full unit suite once more**

Run: `cd work/team-kit/skills/report-journalist-finder && python3 tests/run_tests.py`
Expected: `N pass, 0 fail`, exit 0

- [ ] **Step 4: Commit**

```bash
git add work/team-kit/skills/report-journalist-finder/tests/smoke_e2e.py
git commit -m "add: smoke_e2e.py (deterministic end-to-end CSV stage test)"
```

---

## Task 9: Register in ROUTING.md + verify contract checks

**Files:**
- Modify: `personal/skills/ROUTING.md`

- [ ] **Step 1: Read current ROUTING.md outreach section**

Run: `grep -n "journalist-finder\|outreach\|team-kit" personal/skills/ROUTING.md`
Expected: trova le righe della Suite outreach (13, 13a, 13b) per inserire la nuova riga accanto, marcandola "standalone, non-suite".

- [ ] **Step 2: Add routing entry**

Insert this row in `personal/skills/ROUTING.md` immediately after row `13b` (the last outreach-suite row). Format matches the existing table (`| # | Trigger | Skill | Path | Model |`):

```
| 13c | "trova giornalisti per questo report" / "report-journalist-finder" / report+topic+angolo+market | **report-journalist-finder** | `work/team-kit/skills/report-journalist-finder/SKILL.md` — STANDALONE cross-market IT/ES/FR: report→discovery WebSearch→email reali (solo tier A, no pattern)→CSV. NON parte della Suite outreach (input report non topic grezzo, output solo CSV, no push dashboard). Vedi CONTEXT.md + ADR 2026-06-08 | sonnet |
```

- [ ] **Step 3: Run contract checks (routing is contract-checked)**

Run: `python3 work/skills/contract-checks/check_routing.py`
Expected: exit 0 (o WARN). Se FAIL → leggi l'errore, allinea la riga al formato richiesto, ripeti.

- [ ] **Step 4: Run full contract suite**

Run: `python3 work/skills/contract-checks/run_all.py`
Expected: exit 0 (FAIL blocca commit; WARN passa)

- [ ] **Step 5: Commit**

```bash
git add personal/skills/ROUTING.md
git commit -m "add: route report-journalist-finder (standalone cross-market, non-suite)"
```

---

## Self-Review Notes

**Spec coverage check:**
- Intent (precision, real emails, cross-market, standalone) → Tasks 7 (SKILL.md), 6 (email_rules)
- Architettura agent/Python split → Tasks 3-5 (scripts) + 7 (SKILL.md runtime rules)
- query_plan.json schema → Task 7 (agent genera, runtime rule 3)
- seed_publishers per market → Task 2
- articles.json schema → Task 3
- Email rules (tier A only, no pattern) → Tasks 4, 6, ADR
- CSV output columns → Task 5 (COLUMNS)
- Error handling (skip+log, sleep 1) → Tasks 3, 4 (in code)
- QA gates → Task 5 (qa_gates)
- runs/ gitignored → Task 1
- Gotchas → Task 7 (SKILL.md)
- Dipendenze Python → Task 1

**Type consistency:** `extract_author_from_html` (Task 3), `extract_emails`/`is_real_email`/`pick_best_email` (Task 4), `dedup_journalists`/`qa_gates` (Task 5) — nomi coerenti tra script, test e SKILL.md. Run-dir contract (`.tmp/article_urls.json` → `.tmp/articles.json` → `.tmp/approved.json` → `.tmp/enriched.json` → `OUTPUT/*.csv`) coerente attraverso i 3 script.

**No-network test boundary:** i test (`run_tests.py`, `smoke_e2e.py`) coprono SOLO funzioni pure + lo stage CSV via subprocess. newspaper4k/requests NON sono testati live (richiede rete) — coperti dalle funzioni pure di estrazione (`extract_author_from_html`, `extract_emails`) su fixture HTML.
