#!/usr/bin/env python3
"""Ingest WP export CSV -> data/content.json (content inventory, metrics only).

Il CSV export (Title, wysiwyg-intro, Content, Permalink) ha quoting rotto:
molte pagine sono spezzate su piu righe csv. Stitcher: un record logico
termina quando l'ultimo campo della riga e' un permalink papernest.it.

Shortcode papernest = custom tag HTML (<ppn-intro>, <ppn-cta-block-double>...),
non [ppn-*] bracket. Vengono contati e il loro markup non entra nel word count.

Uso:
    python3 ingest/ingest_content.py ../nrj0export-09-06.csv
"""

import csv
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lib_urls import normalize

HERE = Path(__file__).parent.parent
PERMA = re.compile(r'^"?https://www\.papernest\.it\S*"?$')
TEMPLATE_VAR = re.compile(r"\$[A-Za-z0-9_]+\$")
SENT_SPLIT = re.compile(r"[.!?…]+")
WORD_RE = re.compile(r"[A-Za-zÀ-ſ]+")

THIN_WORDS = 300          # soglia pagina corta (alert)


# ---------- Gulpease (formula copiata da page-checker compute_gulpease.py) ----
def gulpease(text):
    text = text.strip()
    if not text:
        return 0.0
    sentences = [s for s in SENT_SPLIT.split(text) if s.strip()]
    n_sent = len(sentences) or 1
    words = WORD_RE.findall(text)
    n_words = len(words)
    if n_words == 0:
        return 0.0
    n_letters = sum(len(w) for w in words)
    index = 89 + (300 * n_sent - 10 * n_letters) / n_words
    return round(max(0.0, min(100.0, index)), 1)


# ---------- HTML -> metriche ------------------------------------------------
class PageParser(HTMLParser):
    SKIP = {"style", "script", "noscript"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.headings = {}
        self.internal_links = 0
        self.external_links = 0
        self.ppn_tags = set()
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip_depth += 1
            return
        if tag.startswith("ppn-"):
            self.ppn_tags.add(tag)
            return
        if tag in ("h1", "h2", "h3", "h4"):
            self.headings[tag] = self.headings.get(tag, 0) + 1
        if tag == "a":
            href = dict(attrs).get("href", "") or ""
            href = href.strip().strip('\\"')
            if href.startswith("#") or href.startswith("mailto:") or not href:
                return
            if "papernest.it" in href or href.startswith("/"):
                self.internal_links += 1
            else:
                self.external_links += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if not self._skip_depth:
            self.text.append(data)


def analyze(html):
    html = TEMPLATE_VAR.sub(" ", html)
    p = PageParser()
    try:
        p.feed(html)
        p.close()
    except Exception:
        return None
    text = " ".join(p.text)
    words = WORD_RE.findall(text)
    return {
        "words": len(words),
        "headings": p.headings,
        "internal_links": p.internal_links,
        "external_links": p.external_links,
        "ppn_tags": sorted(p.ppn_tags),
        "gulpease": gulpease(text),
    }


# ---------- CSV stitcher -----------------------------------------------------
def logical_records(csv_path):
    """Yield (title, intro, content, permalink, stitched_bool)."""
    csv.field_size_limit(sys.maxsize)
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # header
        buf = []
        for row in reader:
            if not row:
                continue
            buf.append(row)
            if PERMA.match((row[-1] or "").strip()):
                if len(buf) == 1 and len(buf[0]) == 4:
                    t, i, c, u = buf[0]
                else:
                    # frammenti: ricompone unendo campi con ',' e righe con '\n'
                    flat = []
                    for r in buf:
                        flat.append(",".join(r))
                    blob = "\n".join(flat)
                    u = buf[-1][-1]
                    t = buf[0][0]
                    body = blob[len(t) + 1: blob.rfind(u) - 1]
                    # split intro/content sul primo tag <h2 o <ppn (best effort)
                    i, c = "", body
                blob_fix = c.replace('""', '"')
                yield (
                    (t or "").strip(),
                    (i or "").strip(),
                    blob_fix,
                    (u or "").strip().strip('"'),
                    len(buf) > 1,
                )
                buf = []


# ---------- main --------------------------------------------------------------
def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent / "nrj0export-09-06.csv")
    pages = []
    failures = 0
    stitched = 0
    drafts = 0
    for title, intro, content, permalink, was_stitched in logical_records(src):
        if "?" in permalink:          # draft/unpublished: ?post_type=...&p=ID
            drafts += 1
            continue
        url = normalize(permalink)
        if not url:
            failures += 1
            continue
        m = analyze(content) if content.strip() else None
        ok = m is not None
        if not ok:
            failures += 1
            m = {"words": 0, "headings": {}, "internal_links": 0,
                 "external_links": 0, "ppn_tags": [], "gulpease": 0.0}
        if was_stitched:
            stitched += 1
        pages.append({
            "url": url,
            "permalink": permalink,
            "title": title,
            "parse_ok": ok,
            "stitched": was_stitched,
            "has_intro": bool(intro),
            **m,
            "heading_count": sum(m["headings"].values()),
            "has_cta": any("cta" in t for t in m["ppn_tags"]),
        })

    n = len(pages)
    thin = sum(1 for p in pages if 0 < p["words"] < THIN_WORDS)
    no_cta = sum(1 for p in pages if not p["has_cta"])
    g_vals = [p["gulpease"] for p in pages if p["words"] > 50]
    out = {
        "meta": {
            "source": src.name,
            "updated": date.today().isoformat(),
            "pages": n,
            "parse_failures": failures,
            "stitched_records": stitched,
            "drafts_excluded": drafts,
        },
        "kpi": {
            "pagine": n,
            "thin_300": thin,
            "senza_cta": no_cta,
            "gulpease_medio": round(sum(g_vals) / len(g_vals), 1) if g_vals else 0,
        },
        "pages": sorted(pages, key=lambda p: p["url"]),
    }
    dst = HERE / "data" / "content.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"pages: {n} | parse failures: {failures} | stitched: {stitched} | drafts excluded: {drafts}")
    print(f"thin (<{THIN_WORDS} parole): {thin} | senza ppn-cta: {no_cta} | gulpease medio: {out['kpi']['gulpease_medio']}")
    print(f"-> {dst.relative_to(HERE)} ({dst.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
