#!/usr/bin/env python3
"""Screaming Frog -> data/screaming-frog.json

Due modi:
  python3 ingest/ingest_sf.py <export.csv>   # export "Internal: All" (futuro)
  python3 ingest/ingest_sf.py                # nessun arg -> deriva dal crawl
                                             # gia digerito (internal-linking-database.md)
Il crawl SF attuale e' gia condensato in internal-linking-database.md, quindi
senza CSV ricaviamo da li' la vista "salute crawl": inventario URL, copertura
per categoria, pagine senza anchor (gap di linking). Riesegui a ogni crawl.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "screaming-frog.json"
IL_JSON = ROOT / "data" / "internal-linking.json"


def pick(headers, *cands):
    low = {h.lower().strip(): h for h in headers}
    for c in cands:
        if c.lower() in low:
            return low[c.lower()]
    # match parziale
    for h in headers:
        for c in cands:
            if c.lower() in h.lower():
                return h
    return None


def main(path):
    p = Path(path)
    if not p.exists():
        print(f"[err] file non trovato: {p}", file=sys.stderr)
        return 1

    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("[err] CSV vuoto", file=sys.stderr)
        return 1

    H = rows[0].keys()
    c_addr = pick(H, "Address", "URL", "Indirizzo")
    c_status = pick(H, "Status Code", "Codice di stato")
    c_title = pick(H, "Title 1", "Title", "Titolo 1")
    c_meta = pick(H, "Meta Description 1", "Meta Description")
    c_index = pick(H, "Indexability", "Indicizzabilità")
    c_wc = pick(H, "Word Count", "Conteggio parole")

    total = len(rows)
    status_counts = Counter()
    indexable = noindex = no_title = no_meta = 0
    titles = Counter()
    thin = 0

    for r in rows:
        sc = (r.get(c_status) or "").strip() if c_status else ""
        if sc:
            status_counts[sc] += 1
        if c_index:
            iv = (r.get(c_index) or "").lower()
            if "non" in iv or "non-indexable" in iv or iv == "non indexable":
                noindex += 1
            elif "indexable" in iv or "indicizzabile" in iv:
                indexable += 1
        if c_title and not (r.get(c_title) or "").strip():
            no_title += 1
        if c_title:
            t = (r.get(c_title) or "").strip()
            if t:
                titles[t] += 1
        if c_meta and not (r.get(c_meta) or "").strip():
            no_meta += 1
        if c_wc:
            try:
                if int(float(r.get(c_wc) or 0)) < 200:
                    thin += 1
            except ValueError:
                pass

    dup_titles = sum(1 for t, n in titles.items() if n > 1)
    errs = sum(n for s, n in status_counts.items() if s.startswith(("4", "5")))

    kpi = {
        "url_totali": total,
        "errori_4xx_5xx": errs,
        "non_indexable": noindex,
        "title_mancanti": no_title,
        "meta_desc_mancanti": no_meta,
        "title_duplicati": dup_titles,
    }
    charts = [{
        "title": "Status code",
        "rows": [{"label": s, "value": n} for s, n in
                 sorted(status_counts.items(), key=lambda x: -x[1])],
    }]

    # tabella problemi (4xx/5xx prima, poi non-index)
    table_rows = []
    for r in rows:
        sc = (r.get(c_status) or "").strip() if c_status else ""
        issue = ""
        if sc.startswith(("4", "5")):
            issue = f"HTTP {sc}"
        elif c_index and "non" in (r.get(c_index) or "").lower():
            issue = "Non indexable"
        elif c_title and not (r.get(c_title) or "").strip():
            issue = "Title mancante"
        if issue:
            table_rows.append([r.get(c_addr, ""), sc, issue])
    table = {
        "title": f"Pagine con problemi ({len(table_rows)})",
        "columns": ["URL", "Status", "Problema"],
        "rows": table_rows,
    }

    OUT.write_text(json.dumps(
        {"meta": {"source": p.name, "rows": total}, "kpi": kpi,
         "charts": charts, "table": table},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] {total} URL, {len(table_rows)} con problemi -> {OUT.relative_to(ROOT)}")
    return 0


def from_internal_linking():
    """Vista salute crawl derivata da internal-linking.json (output SF gia digerito)."""
    if not IL_JSON.exists():
        print(f"[err] manca {IL_JSON}. Lancia prima ingest_internal_linking.py",
              file=sys.stderr)
        return 1
    il = json.loads(IL_JSON.read_text(encoding="utf-8"))
    pages = il["pages"]
    orphans = [p for p in pages if not p["anchors"]]
    kpi = {
        "url_crawled": len(pages),
        "indicizzate": il["meta"].get("total_declared") or len(pages),
        "categorie": il["kpi"]["categories"],
        "senza_anchor": len(orphans),
        "anchor_totali": il["kpi"]["total_anchors"],
    }
    charts = [{
        "title": "Pagine crawl per categoria",
        "rows": [{"label": c["category"], "value": c["pages"]} for c in il["by_category"]],
    }]
    table = {
        "title": f"Pagine senza anchor — gap di linking ({len(orphans)})",
        "columns": ["URL", "Categoria", "Problema"],
        "rows": [[p["url"], p["category"], "Nessun anchor consigliato"] for p in orphans],
    }
    OUT.write_text(json.dumps(
        {"meta": {"source": "internal-linking-database.md (SF crawl)",
                  "updated": il["meta"].get("updated"), "rows": len(pages)},
         "kpi": kpi, "charts": charts, "table": table},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] crawl: {len(pages)} URL, {len(orphans)} senza anchor "
          f"-> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(from_internal_linking())
    raise SystemExit(main(sys.argv[1]))
