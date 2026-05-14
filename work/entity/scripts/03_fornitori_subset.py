"""Step 03 — filtra il subset fornitori dal grafo completo e calcola role + flags.

Input: data/graph_full.json
Output: data/fornitori_map.json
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
DEEP_THRESHOLD = 4


def _segments_after_prefix(url):
    """Lista dei segmenti di path dopo il prefisso fornitori. [] per il cluster root.

    Precondition: url.startswith(PREFIX). Chiamata solo su nodi gia' filtrati.
    """
    rest = url[len(PREFIX):].strip("/")
    return [s for s in rest.split("/") if s]


def build_fornitori_map(graph_full, run_date=None):
    """Ritorna {"meta": {...}, "nodes": [...]} con solo i nodi del cluster fornitori."""
    forn_nodes = [n for n in graph_full["nodes"] if n["url"].startswith(PREFIX)]

    # set degli edge (from_id, to_id) per il check linked_from_madre
    edge_set = {(e["from_id"], e["to_id"]) for e in graph_full["edges"]}
    # mappa url -> id e id -> url per risolvere parent_madre
    url_to_id = {n["url"]: n["id"] for n in forn_nodes}
    # fornitori che hanno una pagina madre (role madre)
    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 1:
            madri.add(segs[0])

    out_nodes = []
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 0:
            role, fornitore = "cluster_root", None
        elif len(segs) == 1:
            role, fornitore = "madre", segs[0]
        else:
            role, fornitore = "sottopagina", segs[0]

        parent_madre = (PREFIX + fornitore + "/") if fornitore else None
        parent_id = url_to_id.get(parent_madre) if parent_madre else None

        if role == "sottopagina" and parent_id is not None:
            linked_from_madre = (parent_id, n["id"]) in edge_set
        elif role == "sottopagina":
            linked_from_madre = False
        else:
            linked_from_madre = None  # non applicabile a cluster_root / madre

        hop = n.get("hop_depth")
        links_in = n.get("links_in", 0)
        flags = []
        if links_in == 0:
            flags.append("orphan")
        if hop is None:
            flags.append("unreachable")
        elif hop > DEEP_THRESHOLD:
            flags.append("deep")
        if role == "sottopagina" and linked_from_madre is False:
            flags.append("detached_from_madre")
        if fornitore is not None and fornitore not in madri:
            flags.append("no_madre")

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop_depth": hop,
            "links_in": links_in,
            "links_out": n.get("links_out", 0),
            "parent_madre": parent_madre,
            "linked_from_madre": linked_from_madre,
            "reachable": hop is not None,
            "flags": flags,
        })

    flag_counter = Counter()
    for n in out_nodes:
        for f in n["flags"]:
            flag_counter[f] += 1

    fornitori = {n["fornitore"] for n in out_nodes if n["fornitore"]}
    meta = {
        "run_date": (run_date or datetime.date.today()).isoformat(),
        "export_version": "v1",
        "n_fornitori": len(fornitori),
        "n_nodes": len(out_nodes),
        "n_madri": sum(1 for n in out_nodes if n["role"] == "madre"),
        "n_sottopagine": sum(1 for n in out_nodes if n["role"] == "sottopagina"),
        "flag_counts": {
            "orphan": flag_counter["orphan"],
            "deep": flag_counter["deep"],
            "detached_from_madre": flag_counter["detached_from_madre"],
            "unreachable": flag_counter["unreachable"],
            "no_madre": flag_counter["no_madre"],
        },
    }
    return {"meta": meta, "nodes": out_nodes}


def main():
    print("Step 03 — fornitori subset")
    in_path = DATA_DIR / "graph_full.json"
    if not in_path.exists():
        print("ERRORE: data/graph_full.json mancante — riesegui lo step 02.", file=sys.stderr)
        sys.exit(1)
    graph_full = load_json(in_path)
    result = build_fornitori_map(graph_full)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "fornitori_map.json", result)
    m = result["meta"]
    print(f"  {m['n_nodes']} nodi fornitori ({m['n_fornitori']} fornitori, "
          f"{m['n_madri']} madri, {m['n_sottopagine']} sottopagine)")
    print(f"  flag: {m['flag_counts']}")
    print(f"  -> data/fornitori_map.json")


if __name__ == "__main__":
    main()
