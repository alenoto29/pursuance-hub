#!/usr/bin/env python3
"""Join per-URL: content + GSC + internal linking -> data/pages-index.json
+ alert precomputati -> data/overview.json

Eseguire DOPO ingest_content.py. Stampa match-rate per dataset;
exit 1 se un match-rate < 50% (bug di normalizzazione, non proprieta' dei dati).

Nota: screaming-frog.json non ha metriche per-URL (fonte = linking DB);
il contributo SF al join e' la membership nella tabella gap "senza anchor".
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lib_urls import normalize

HERE = Path(__file__).parent.parent
DATA = HERE / "data"

# soglie alert
CONFIG = {
    "thin_words": 300,        # pagina corta
    "min_clicks_thin": 1,     # click minimi perche' "thin con traffico" scatti
    "gsc_period": "28d",      # periodo GSC usato per il join
}


def load(path):
    p = DATA / path
    if not p.exists():
        return None
    return json.loads(p.read_text())


def main():
    content = load("content.json")
    if not content:
        sys.exit("content.json mancante: esegui prima ingest_content.py")

    pages = {}
    for p in content["pages"]:
        pages[p["url"]] = {
            "t": p["title"],
            "c": {
                "w": p["words"],
                "g": p["gulpease"],
                "cta": p["has_cta"],
                "h": p["heading_count"],
                "li": p["internal_links"],
                "ok": p["parse_ok"],
            },
        }

    # --- GSC (pagine, periodo di join) -------------------------------------
    per = CONFIG["gsc_period"]
    gsc = load(f"gsc/{per}_pages.json")
    gsc_urls = set()
    if gsc and gsc.get("table"):
        for row in gsc["table"]["rows"]:
            url = normalize(str(row[0]))
            if not url:
                continue
            gsc_urls.add(url)
            entry = pages.setdefault(url, {"t": "", "c": None})
            # colonne: Pagina, Clic, [Δ], Impressioni, CTR, Pos — Δ presente solo col confronto
            cells = [c for c in row[1:] if not isinstance(c, dict)]
            clicks = row[1] if isinstance(row[1], (int, float)) else 0
            impr = cells[1] if len(cells) > 1 and isinstance(cells[1], (int, float)) else 0
            cur = entry.get("gsc")
            if cur:
                # varianti dello stesso URL (query/maiuscole/slash): somma i volumi,
                # ctr/pos restano quelli della variante con piu' click
                cur["clicks"] += clicks
                cur["impr"] += impr
                if clicks > cur.get("_top", 0):
                    cur["_top"] = clicks
                    cur["ctr"] = next((c for c in cells if isinstance(c, str) and c.endswith("%")), "")
                    cur["pos"] = cells[-1] if cells else ""
            else:
                entry["gsc"] = {
                    "clicks": clicks,
                    "impr": impr,
                    "ctr": next((c for c in cells if isinstance(c, str) and c.endswith("%")), ""),
                    "pos": cells[-1] if cells else "",
                    "_top": clicks,
                }

    # --- internal linking ----------------------------------------------------
    il = load("internal-linking.json")
    il_urls = set()
    if il:
        for p in il["pages"]:
            url = normalize(p["url"])
            if not url:
                continue
            il_urls.add(url)
            entry = pages.setdefault(url, {"t": p["title"], "c": None})
            if not entry["t"]:
                entry["t"] = p["title"]
            entry["il"] = {"cat": p["category"], "anchors": len(p.get("anchors") or [])}

    # --- SF gap (pagine senza anchor) ---------------------------------------
    sf = load("screaming-frog.json")
    if sf and sf.get("table"):
        for row in sf["table"]["rows"]:
            url = normalize(str(row[0]))
            if url in pages:
                pages[url]["gap"] = True

    for e in pages.values():            # ripulisce il marcatore interno
        if e.get("gsc"):
            e["gsc"].pop("_top", None)

    # --- match rate ----------------------------------------------------------
    content_urls = {p["url"] for p in content["pages"]}
    rates = {}
    for name, other in (("gsc", gsc_urls), ("linking", il_urls)):
        if not other:
            rates[name] = None
            continue
        rates[name] = round(100 * len(content_urls & other) / len(content_urls), 1)

    # --- alerts --------------------------------------------------------------
    cfg = CONFIG
    def urls_where(pred):
        return sorted(u for u, e in pages.items() if pred(e))

    alerts = [
        {
            "id": "thin_traffic",
            "label": f"Contenuto corto (<{cfg['thin_words']} parole) con traffico",
            "urls": urls_where(lambda e: e.get("c") and 0 < e["c"]["w"] < cfg["thin_words"]
                               and e.get("gsc", {}).get("clicks", 0) >= cfg["min_clicks_thin"]),
        },
        {
            "id": "traffic_no_export",
            "label": "Traffico GSC ma fuori dall'export WP (template/non-nrj0)",
            "urls": urls_where(lambda e: e.get("c") is None and e.get("gsc", {}).get("clicks", 0) > 0),
        },
        {
            "id": "orphan_anchor",
            "label": "Pagine senza anchor in entrata (gap linking)",
            "urls": urls_where(lambda e: e.get("gap") or (e.get("il") and e["il"]["anchors"] == 0)),
        },
        {
            "id": "no_cta",
            "label": "Pagine senza componente ppn CTA",
            "urls": urls_where(lambda e: e.get("c") and not e["c"]["cta"] and e["c"]["ok"]),
        },
    ]

    overview = {
        "meta": {"updated": content["meta"]["updated"], "gsc_period": per},
        "kpi": {
            "pagine_export": len(content_urls),
            "pagine_gsc": len(gsc_urls),
            "pagine_linking": len(il_urls),
            "match_gsc_pct": rates["gsc"],
            "match_linking_pct": rates["linking"],
        },
        "alerts": [{**a, "count": len(a["urls"])} for a in alerts],
    }

    index = {
        "meta": {"updated": content["meta"]["updated"], "gsc_period": per, "urls": len(pages)},
        "pages": pages,
    }
    (DATA / "pages-index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    (DATA / "overview.json").write_text(json.dumps(overview, ensure_ascii=False, separators=(",", ":")))

    print(f"urls in index: {len(pages)} (content {len(content_urls)}, gsc {len(gsc_urls)}, linking {len(il_urls)})")
    for name, rate in rates.items():
        print(f"match content->{name}: {rate}%" if rate is not None else f"match content->{name}: n/d (dataset assente)")
    for a in overview["alerts"]:
        print(f"alert {a['id']}: {a['count']}")
    print(f"-> data/pages-index.json ({(DATA / 'pages-index.json').stat().st_size // 1024} KB), data/overview.json")

    bad = [n for n, r in rates.items() if r is not None and r < 50]
    if bad:
        sys.exit(f"FAIL: match-rate sotto 50% per {bad} — probabile bug di normalizzazione")


if __name__ == "__main__":
    main()
