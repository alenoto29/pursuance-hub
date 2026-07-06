"""Step 02b — overview aggregata dei problemi su tutti i Cluster del Grafo-sito.

Aggrega 4 segnali per Cluster e in totale:
- orphan          : pagina con 0 link interni in entrata (da cluster map flags)
- depth_violation : sottopagina non linkata dal parent diretto (da cluster map)
- broken          : link in uscita verso URL inesistente (da broken_links_v2.json)
- gap             : MENTION senza LINK — pagina cita un'entità ma non la linka
                    (da knowledge_graph_v2.json, candidato link interno)

Attribuzione URL→Cluster via i prefix di CLUSTERS (step 01): la key "fornitori"
mappa al prefix "fornitori-energia-elettrica/", quindi non basta il segmento L2.

Input:  data/{cluster}_map_v2.json, data/broken_links_v2.json,
        data/knowledge_graph_v2.json, data/graph_v2.json
Output: data/overview_v2.json (Output Contract per il tab viz),
        reports/overview_v2.md
"""
import datetime
import importlib
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, save_json

_subset = importlib.import_module("01_fornitori_subset")
CLUSTERS = _subset.CLUSTERS

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"

OTHER = "(altro)"  # pagine /luce-gas/ fuori dai 13 Cluster


def cluster_of(url, prefixes):
    """Ritorna la cluster key il cui prefix è prefisso di url, o OTHER."""
    for name, prefix in prefixes:
        if url.startswith(prefix):
            return name
    return OTHER


def build_overview(cluster_maps, broken_links, kg, id_to_url, run_date=None):
    """Aggrega i 4 segnali per Cluster + totali. Funzione pura.

    cluster_maps: dict {cluster_name: cluster_map_dict}
    broken_links: lista da broken_links_v2.json
    kg:           dict knowledge_graph_v2.json (entities + edges)
    id_to_url:    dict page_id -> url (da graph_v2)
    """
    # Prefix ordinati per lunghezza desc: prefix più specifici prima (no overlap).
    prefixes = sorted(
        ((name, cfg["prefix"]) for name, cfg in CLUSTERS.items()),
        key=lambda kv: -len(kv[1]),
    )

    detail = {"orphan": [], "depth_violation": [], "broken": [], "gap": []}
    per = defaultdict(lambda: {"orphan": 0, "depth_violation": 0, "broken": 0, "gap": 0})
    n_pages = {}
    labels = {}

    # orphan + depth_violation: dalle cluster map (già attribuite al cluster).
    for name, cm in cluster_maps.items():
        n_pages[name] = cm["meta"]["n_nodes"]
        labels[name] = cm["meta"].get("entity_label", name)
        for node in cm["nodes"]:
            if "orphan" in node["flags"]:
                per[name]["orphan"] += 1
                detail["orphan"].append({"url": node["url"], "cluster": name})
        for f in cm["fornitori"]:
            for dv in f["depth_violations"]:
                per[name]["depth_violation"] += 1
                detail["depth_violation"].append(
                    {"url": dv["url"], "cluster": name, "reason": dv["reason"]})

    # broken: attribuiti via from_url.
    for b in broken_links:
        ck = cluster_of(b["from_url"], prefixes)
        per[ck]["broken"] += 1
        detail["broken"].append({
            "from_url": b["from_url"], "target_url": b["target_url"],
            "anchor": b.get("anchor", ""), "cluster": ck})

    # gap: coppie (page, entity) con MENTION ma senza LINK.
    ent_label = {e["id"]: e["label"] for e in kg["entities"]}
    linked = set()
    mentioned = set()
    for e in kg["edges"]:
        key = (e["page_id"], e["entity_id"])
        if e["signal"] == "link":
            linked.add(key)
        elif e["signal"] == "mention":
            mentioned.add(key)
    for (page_id, entity_id) in sorted(mentioned - linked):
        url = id_to_url.get(page_id)
        if url is None:
            continue
        ck = cluster_of(url, prefixes)
        per[ck]["gap"] += 1
        detail["gap"].append({
            "page_url": url, "entity_label": ent_label.get(entity_id, entity_id),
            "cluster": ck})

    clusters = []
    for name in list(cluster_maps.keys()) + ([OTHER] if OTHER in per else []):
        c = per[name]
        clusters.append({
            "cluster": name,
            "entity_label": labels.get(name, name),
            "n_pages": n_pages.get(name, 0),
            "orphan": c["orphan"],
            "depth_violation": c["depth_violation"],
            "broken": c["broken"],
            "gap": c["gap"],
            "problem_total": c["orphan"] + c["depth_violation"] + c["broken"] + c["gap"],
        })
    clusters.sort(key=lambda x: -x["problem_total"])

    totals = {k: sum(c[k] for c in clusters)
              for k in ("orphan", "depth_violation", "broken", "gap")}
    meta = {
        "run_date": (run_date or datetime.date.today()).isoformat(),
        "n_clusters": len(cluster_maps),
        "n_pages_covered": sum(n_pages.values()),
        "totals": totals,
    }
    return {"meta": meta, "clusters": clusters, "detail": detail}


def render_overview_md(ov, top=20):
    """Markdown: tabella per-Cluster + top liste per categoria."""
    m = ov["meta"]
    t = m["totals"]
    lines = [
        "# Overview problemi Grafo-sito — papernest.it",
        "",
        f"> Run: {m['run_date']} · {m['n_clusters']} Cluster · "
        f"{m['n_pages_covered']} pagine · Pipeline `work/seo/entity/scripts/`",
        "",
        "## Totali",
        "",
        f"- Orphan (0 link in entrata): **{t['orphan']}**",
        f"- Depth-violation (parent non linka): **{t['depth_violation']}**",
        f"- Broken (link verso URL inesistente): **{t['broken']}**",
        f"- Gap interlinking (MENTION senza LINK): **{t['gap']}**",
        "",
        "## Per Cluster",
        "",
        "| Cluster | Pagine | Orphan | Depth-viol | Broken | Gap | Tot |",
        "|---|--:|--:|--:|--:|--:|--:|",
    ]
    for c in ov["clusters"]:
        lines.append(
            f"| {c['cluster']} | {c['n_pages']} | {c['orphan']} | "
            f"{c['depth_violation']} | {c['broken']} | {c['gap']} | "
            f"**{c['problem_total']}** |")
    lines.append("")

    def _top(title, items, fmt):
        lines.append(f"## {title} (top {top} di {len(items)})")
        lines.append("")
        if not items:
            lines.append("_Nessuno._")
        else:
            for it in items[:top]:
                lines.append(f"- {fmt(it)}")
        lines.append("")

    _top("Orphan", ov["detail"]["orphan"],
         lambda x: f"`{x['cluster']}` — {x['url']}")
    _top("Depth-violation", ov["detail"]["depth_violation"],
         lambda x: f"`{x['cluster']}` — {x['url']} ({x['reason']})")
    _top("Broken", ov["detail"]["broken"],
         lambda x: f"`{x['cluster']}` — {x['from_url']} → {x['target_url']}")
    _top("Gap interlinking", ov["detail"]["gap"],
         lambda x: f"`{x['cluster']}` — {x['page_url']} cita **{x['entity_label']}** senza linkarlo")
    return "\n".join(lines)


def main():
    print("Step 02b — overview problemi")
    cluster_maps = {}
    for name in CLUSTERS:
        p = DATA_DIR / f"{name}_map_v2.json"
        if not p.exists():
            print(f"ERRORE: data/{name}_map_v2.json mancante — riesegui lo step 01.",
                  file=sys.stderr)
            sys.exit(1)
        cluster_maps[name] = load_json(p)

    broken_links = load_json(DATA_DIR / "broken_links_v2.json")
    kg = load_json(DATA_DIR / "knowledge_graph_v2.json")
    graph = load_json(DATA_DIR / "graph_v2.json")
    id_to_url = {n["id"]: n["url"] for n in graph["nodes"]}

    ov = build_overview(cluster_maps, broken_links, kg, id_to_url)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "overview_v2.json", ov)
    (REPORTS_DIR / "overview_v2.md").write_text(render_overview_md(ov), encoding="utf-8")

    t = ov["meta"]["totals"]
    print(f"  {ov['meta']['n_clusters']} cluster · {ov['meta']['n_pages_covered']} pagine")
    print(f"  orphan {t['orphan']} · depth-viol {t['depth_violation']} · "
          f"broken {t['broken']} · gap {t['gap']}")
    print("  -> data/overview_v2.json, reports/overview_v2.md")


if __name__ == "__main__":
    main()
