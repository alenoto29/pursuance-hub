"""Step 01 — subset fornitori + metriche per il viz.

Filtra il cluster /luce-gas/fornitori-energia-elettrica/ dal grafo completo e calcola
role, hop (path-based), tipo, colore (linkata-dalla-madre), subtree_health, edge
intra-cluster, flag.

Input:  data/graph_v2.json
Output: data/fornitori_map_v2.json
"""
import datetime
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
PREFIX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
DEEP_THRESHOLD = 3  # sottopagina deep se hop > 3


def _segments_after_prefix(url):
    """Segmenti di path dopo PREFIX. [] per il cluster root.

    Precondition: url.startswith(PREFIX). Chiamata solo su nodi gia' filtrati.
    """
    assert url.startswith(PREFIX), f"URL fuori prefisso: {url!r}"
    return [s for s in url[len(PREFIX):].split("/") if s]


def build_fornitori_map(graph_v2, run_date=None):
    """Ritorna {"meta", "fornitori", "nodes", "edges"} per il cluster fornitori."""
    forn_nodes = [n for n in graph_v2["nodes"] if n["url"].startswith(PREFIX)]
    forn_ids = {n["id"] for n in forn_nodes}
    url_to_id = {n["url"]: n["id"] for n in forn_nodes}

    intra_edges = [
        {"from_id": e["from_id"], "to_id": e["to_id"]}
        for e in graph_v2["edges"]
        if e["from_id"] in forn_ids and e["to_id"] in forn_ids
    ]
    edge_set = {(e["from_id"], e["to_id"]) for e in intra_edges}

    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 1:
            madri.add(segs[0])

    out_nodes = []
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        hop = len(segs)
        if hop == 0:
            role, fornitore, tipo = "cluster_root", None, None
        elif hop == 1:
            role, fornitore, tipo = "madre", segs[0], None
        else:
            role, fornitore, tipo = "sottopagina", segs[0], segs[1]

        parent_madre = (PREFIX + fornitore + "/") if fornitore else None
        parent_id = url_to_id.get(parent_madre) if parent_madre else None

        if role == "sottopagina":
            linked_from_madre = parent_id is not None and (parent_id, n["id"]) in edge_set
        else:
            linked_from_madre = None

        if role == "cluster_root":
            color = "purple"
        elif role == "madre":
            color = "green"
        else:
            color = "green" if linked_from_madre else "red"

        links_in = n.get("links_in", 0)
        flags = []
        if links_in == 0 and role != "cluster_root":
            flags.append("orphan")
        if hop > DEEP_THRESHOLD:
            flags.append("deep")
        if fornitore is not None and fornitore not in madri:
            flags.append("no_madre")

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop": hop,
            "tipo": tipo,
            "color": color,
            "links_in": links_in,
            "links_out": n.get("links_out", 0),
            "parent_madre": parent_madre,
            "linked_from_madre": linked_from_madre,
            "flags": flags,
        })

    fornitori = []
    by_forn = {}
    for n in out_nodes:
        if n["fornitore"]:
            by_forn.setdefault(n["fornitore"], []).append(n)
    for forn, group in sorted(by_forn.items()):
        sotto = [g for g in group if g["role"] == "sottopagina"]
        n_red = sum(1 for g in sotto if g["color"] == "red")
        madre = next((g for g in group if g["role"] == "madre"), None)
        fornitori.append({
            "fornitore": forn,
            "madre_id": madre["id"] if madre else None,
            "n_sottopagine": len(sotto),
            "n_red": n_red,
            "subtree_health": (n_red / len(sotto)) if sotto else 0.0,
        })

    color_counts = Counter(n["color"] for n in out_nodes)
    flag_counts = Counter()
    for n in out_nodes:
        for f in n["flags"]:
            flag_counts[f] += 1

    meta = {
        "run_date": (run_date or datetime.date.today()).isoformat(),
        "export_version": "v2",
        "n_fornitori": len(fornitori),
        "n_nodes": len(out_nodes),
        "n_madri": sum(1 for n in out_nodes if n["role"] == "madre"),
        "n_sottopagine": sum(1 for n in out_nodes if n["role"] == "sottopagina"),
        "color_counts": {"green": color_counts["green"], "red": color_counts["red"],
                         "purple": color_counts["purple"]},
        "flag_counts": {"orphan": flag_counts["orphan"], "deep": flag_counts["deep"],
                        "no_madre": flag_counts["no_madre"]},
    }
    return {"meta": meta, "fornitori": fornitori, "nodes": out_nodes, "edges": intra_edges}


def main():
    print("Step 01 — fornitori subset")
    in_path = DATA_DIR / "graph_v2.json"
    if not in_path.exists():
        print("ERRORE: data/graph_v2.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    graph_v2 = load_json(in_path)
    result = build_fornitori_map(graph_v2)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "fornitori_map_v2.json", result)
    m = result["meta"]
    print(f"  {m['n_nodes']} nodi ({m['n_fornitori']} fornitori, {m['n_madri']} madri, "
          f"{m['n_sottopagine']} sottopagine)")
    print(f"  colori: {m['color_counts']} · flag: {m['flag_counts']}")
    print("  -> data/fornitori_map_v2.json")


if __name__ == "__main__":
    main()
