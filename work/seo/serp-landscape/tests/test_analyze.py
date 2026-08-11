#!/usr/bin/env python3
"""Checks the aggregation rules that are easy to get silently wrong.

Run: python3 tests/test_analyze.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyze  # noqa: E402

FAILS = []


def check(label, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + label + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


def kw(keyword, volume, results, cpc=1.0, parent=None, tp=0, brand=False, error=None):
    row = {"keyword": keyword, "volume": volume, "cpc": cpc,
           "difficulty": 0, "parent_keyword": parent or keyword,
           "traffic_potential": tp, "intents": [], "serp_features": [],
           "brand_bearing": brand, "results": results, "credits": 2}
    if error:
        row["error"] = error
    return row


def res(*pairs):
    return [{"pos": p, "domain": d, "url": f"https://{d}/page", "title": ""} for p, d in pairs]


print("\nposizione conta piu' della semplice presenza")
snap = {"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
        "volumes_date": "2026-08-11", "keywords": [
            kw(f"k{i}", 100, res((1, "a.es"), (9, "b.es"))) for i in range(5)]}
d = analyze.analyze(snap, {})
top = d["domains"][0]
check("a.es (pos 1) batte b.es (pos 9)", top["domain"] == "a.es", top["domain"])
check("stesso numero di keyword", d["domains"][0]["kw_count"] == d["domains"][1]["kw_count"] == 5)
check("leader normalizzato a 100", top["traffic_share_n"] == 100.0, top["traffic_share_n"])

print("\ncoda lunga contro testa: presence e traffic share si invertono")
rows = [kw("testa", 7900, res((1, "head.es")))]
rows += [kw(f"coda{i}", 50, res((1, "tail.es"))) for i in range(20)]
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": rows}, {})
head = next(r for r in d["domains"] if r["domain"] == "head.es")
tail = next(r for r in d["domains"] if r["domain"] == "tail.es")
check("tail ha presence maggiore", tail["presence"] > head["presence"],
      f'{tail["presence"]} vs {head["presence"]}')
check("head ha traffic share maggiore", head["traffic_share"] > tail["traffic_share"],
      f'{head["traffic_share"]} vs {tail["traffic_share"]}')
check("head e' in cima (ordinamento su traffic share)", d["domains"][0]["domain"] == "head.es")

print("\nCPC alto sposta il value share senza toccare il traffic share")
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": [
                         kw("cheap", 1000, res((1, "cheap.es")), cpc=1.0),
                         kw("rich", 1000, res((1, "rich.es")), cpc=6.0)]}, {})
cheap = next(r for r in d["domains"] if r["domain"] == "cheap.es")
rich = next(r for r in d["domains"] if r["domain"] == "rich.es")
check("traffic share identico", cheap["traffic_share"] == rich["traffic_share"])
check("value share 6x", round(rich["value_share"] / cheap["value_share"], 2) == 6.0,
      round(rich["value_share"] / cheap["value_share"], 2))

print("\nvarianti dello stesso URL collassano in una riga")
variants = [
    {"pos": 1, "domain": "x.es", "url": "https://x.es/alarmas/", "title": ""},
    {"pos": 2, "domain": "x.es", "url": "https://x.es/alarmas?utm_source=a", "title": ""},
    {"pos": 3, "domain": "x.es", "url": "https://x.es/alarmas#top", "title": ""},
]
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11",
                     "keywords": [kw("k", 100, variants)]}, {})
check("una sola riga URL", len(d["urls"]) == 1, [u["url"] for u in d["urls"]])
check("URL senza query ne' slash finale", d["urls"][0]["url"] == "https://x.es/alarmas", d["urls"][0]["url"])
check("le 3 apparizioni sono sulla stessa riga", d["urls"][0]["kw_count"] == 3)

print("\ntraffic potential contato una volta per topic")
rows = [kw(f"k{i}", 100, res((1, "a.es")), parent="alarma", tp=12000) for i in range(8)]
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": rows}, {})
c = d["clusters"][0]
check("un solo cluster", len(d["clusters"]) == 1)
check("traffic potential 12000, non 96000", c["traffic_potential"] == 12000, c["traffic_potential"])
check("volume del cluster sommato", c["volume"] == 800, c["volume"])
check("8 keyword nel cluster", c["kw_count"] == 8)

print("\nkeyword in errore fuori da metriche e denominatore")
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": [
                         kw("ok1", 100, res((1, "a.es"))),
                         kw("ok2", 100, res((1, "a.es"))),
                         kw("rotta", 900, [], error="HTTP 402")]}, {})
check("coverage su 2 keyword, non 3", d["domains"][0]["coverage"] == 1.0, d["domains"][0]["coverage"])
check("volume totale esclude la rotta", d["meta"]["total_volume"] == 200, d["meta"]["total_volume"])
check("keyword rotta segnalata", d["meta"]["failed_keywords"] == ["rotta"])

print("\nsegmento solo-generiche")
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": [
                         kw("generica", 1000, res((1, "shop.es"), (2, "comp.es"))),
                         kw("k amazon", 1000, res((1, "shop.es")), brand=True)]}, {})
allv = next(r for r in d["domains"] if r["domain"] == "shop.es")["traffic_share"]
genv = next(r for r in d["domains_generic"] if r["domain"] == "shop.es")["traffic_share"]
check("il segmento generiche riduce chi vive di query brand", genv < allv, f"{genv} vs {allv}")

print("\ntipizzazione e rollup di gruppo")
actors = {"a.es": {"type": "comparator", "group": "Gruppo X"},
          "b.es": {"type": "vendor", "group": "Gruppo X"}}
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": [
                         kw("k", 100, res((1, "a.es"), (2, "b.es"), (3, "c.es")))]}, actors)
check("dominio non mappato -> unclassified",
      next(r for r in d["domains"] if r["domain"] == "c.es")["type"] == "unclassified")
check("elenco da classificare popolato", [r["domain"] for r in d["unclassified"]] == ["c.es"])
check("rollup di gruppo presente", len(d["groups"]) == 1 and d["groups"][0]["group"] == "Gruppo X")
check("gruppo somma i suoi domini",
      round(d["groups"][0]["traffic_share"], 4) == round(
          sum(r["traffic_share"] for r in d["domains"] if r["domain"] in ("a.es", "b.es")), 4))

d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-11", "keywords": [kw("k", 100, res((1, "a.es")))]}, {})
check("nessun group dichiarato -> rollup omesso", d["groups"] == [])

print("\navviso volumi datati")
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-01-11", "keywords": [kw("k", 100, res((1, "a.es")))]}, {})
check("scarto > 90 giorni segnalato", d["meta"]["stale_volumes"] is True, d["meta"]["volumes_age_days"])
d = analyze.analyze({"set": "t", "date": "2026-08-11", "gl": "es", "hl": "es", "credits": 0,
                     "volumes_date": "2026-08-01", "keywords": [kw("k", 100, res((1, "a.es")))]}, {})
check("scarto piccolo non segnalato", d["meta"]["stale_volumes"] is False)
check("pesatura dichiarata", d["meta"]["volume_weighted"] is True)

print("\ncurva CTR")
check("monotona decrescente 1..20", all(analyze.ctr(p) > analyze.ctr(p + 1) for p in range(1, 20)))
check("oltre la 20 pesa zero", analyze.ctr(21) == 0.0)
tot = sum(analyze.ctr(p) for p in range(1, 21))
check("somma = ORGANIC_CLICK_SHARE", round(tot, 6) == round(analyze.ORGANIC_CLICK_SHARE, 6), tot)
check("pos 1 sotto il 20%", analyze.ctr(1) < 0.20, analyze.ctr(1))
check("la scala non altera i rapporti fra posizioni",
      round(analyze.ctr(1) / analyze.ctr(2), 6) ==
      round(analyze.CTR_SHAPE[1] / analyze.CTR_SHAPE[2], 6))

print()
if FAILS:
    print(f"{len(FAILS)} check falliti: " + ", ".join(FAILS))
    sys.exit(1)
print("tutti i check passati")
