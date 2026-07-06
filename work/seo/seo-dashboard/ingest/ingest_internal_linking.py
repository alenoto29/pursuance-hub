#!/usr/bin/env python3
"""md (internal-linking-database.md) -> data/internal-linking.json

Parsuje il database internal linking generato da SF crawl.
Struttura attesa nel md:
    ## <emoji> Categoria
    ### Titolo pagina
    **URL:** `https://...`
    **Anchor text consigliati:**
    - `anchor 1`
    - `anchor 2`
Riesegui dopo ogni nuovo crawl per aggiornare la dashboard.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # work/seo/seo-dashboard
SRC = ROOT.parent / "internal-linking-database.md"   # work/seo/internal-linking-database.md
OUT = ROOT / "data" / "internal-linking.json"

URL_RE = re.compile(r"\*\*URL:\*\*\s*`([^`]+)`")
ANCHOR_RE = re.compile(r"^-\s*`(.+?)`\s*$")
UPDATED_RE = re.compile(r"Ultimo aggiornamento:\*\*\s*([0-9-]+)")
TOTAL_RE = re.compile(r"Totale pagine indicizzate:\*\*\s*([0-9]+)")


def clean(s: str) -> str:
    return s.strip().lstrip("#").strip()


def main() -> int:
    if not SRC.exists():
        print(f"[skip] sorgente non trovata: {SRC}", file=sys.stderr)
        return 1

    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()

    meta = {"source": SRC.name, "updated": None, "total_declared": None}
    m = UPDATED_RE.search(text)
    if m:
        meta["updated"] = m.group(1)
    m = TOTAL_RE.search(text)
    if m:
        meta["total_declared"] = int(m.group(1))

    pages = []
    category = None
    current = None
    in_index = False
    collecting_anchors = False

    for raw in lines:
        line = raw.rstrip()

        if line.startswith("## "):
            cat = clean(line)
            in_index = cat.lower().startswith(("indice", "📑"))
            if not in_index:
                category = cat
            continue

        if in_index:
            continue

        if line.startswith("### "):
            if current:
                pages.append(current)
            current = {
                "title": clean(line),
                "url": None,
                "category": category,
                "anchors": [],
            }
            collecting_anchors = False
            continue

        if current is None:
            continue

        mu = URL_RE.search(line)
        if mu:
            current["url"] = mu.group(1).strip()
            continue

        if "Anchor text" in line:
            collecting_anchors = True
            continue

        ma = ANCHOR_RE.match(line)
        if ma and collecting_anchors:
            current["anchors"].append(ma.group(1).strip())

    if current:
        pages.append(current)

    # aggregati per i KPI / charts (lato Grafana)
    by_cat = {}
    no_url = 0
    no_anchor = 0
    for p in pages:
        by_cat[p["category"]] = by_cat.get(p["category"], 0) + 1
        if not p["url"]:
            no_url += 1
        if not p["anchors"]:
            no_anchor += 1

    payload = {
        "meta": meta,
        "kpi": {
            "pages": len(pages),
            "categories": len(by_cat),
            "pages_without_url": no_url,
            "pages_without_anchor": no_anchor,
            "total_anchors": sum(len(p["anchors"]) for p in pages),
        },
        "by_category": [
            {"category": k, "pages": v}
            for k, v in sorted(by_cat.items(), key=lambda x: -x[1])
        ],
        "pages": pages,
    }

    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] {len(pages)} pagine, {len(by_cat)} categorie -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
