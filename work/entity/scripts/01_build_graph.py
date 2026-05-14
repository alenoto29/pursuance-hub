"""Step 01 — costruisce il grafo completo: nodi v1 + nodo radice HP + edge.

Input: data/inventory_v1.json, data/graph_v1.json, .tmp/hp_links.json
Output: .tmp/graph_full.json, .tmp/build_warnings.json
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, normalize_url, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
TMP_DIR = ENTITY_DIR / ".tmp"
HOMEPAGE = "https://www.papernest.it/"


def build_full_graph(inventory, graph_v1, hp_links):
    """Ritorna (graph_full, warnings).

    graph_full = {"nodes": [...], "edges": [...]} con nodo HP (id 'HP') e edge HP->nodo
    per ogni link homepage che mappa a un URL dell'inventory.
    Duplicate (from_id, to_id) edges already present in graph_v1 are preserved as-is; deduplication is not this step's responsibility.
    """
    if any(n["id"] == "HP" for n in graph_v1["nodes"]):
        raise ValueError("graph_v1 contiene un nodo con id riservato 'HP'")

    url_to_id = {normalize_url(item["url"]): item["id"] for item in inventory}

    nodes = list(graph_v1["nodes"])
    nodes.append({
        "id": "HP",
        "url": HOMEPAGE,
        "depth": 0,
        "links_in": 0,
        "links_out": 0,
        "cluster_l2": None,
        "is_homepage": True,
    })

    edges = [
        {"from_id": e["from_id"], "to_id": e["to_id"], "anchor": e.get("anchor", "")}
        for e in graph_v1["edges"]
        if e.get("to_id") is not None
    ]

    links = hp_links.get("links", [])
    unmapped = []
    for link in links:
        norm = normalize_url(link)
        target_id = url_to_id.get(norm)
        if target_id is None:
            unmapped.append(norm)
            continue
        edges.append({"from_id": "HP", "to_id": target_id, "anchor": "homepage"})

    warnings = {
        "hp_links_unmapped": unmapped,
        "n_hp_links_total": len(links),
        "n_hp_links_mapped": len(links) - len(unmapped),
    }
    return {"nodes": nodes, "edges": edges}, warnings


def main():
    print("Step 01 — build full graph")
    hp_path = TMP_DIR / "hp_links.json"
    if not hp_path.exists():
        print("ERRORE: .tmp/hp_links.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    # data/ files are committed to the repo and always present; only .tmp/ outputs need existence guards.
    inventory = load_json(DATA_DIR / "inventory_v1.json")
    graph_v1 = load_json(DATA_DIR / "graph_v1.json")
    hp_links = load_json(hp_path)

    graph, warnings = build_full_graph(inventory, graph_v1, hp_links)
    TMP_DIR.mkdir(exist_ok=True)
    save_json(TMP_DIR / "graph_full.json", graph)
    save_json(TMP_DIR / "build_warnings.json", warnings)
    print(f"  {len(graph['nodes'])} nodi, {len(graph['edges'])} edge -> .tmp/graph_full.json")
    print(f"  HP link mappati: {warnings['n_hp_links_mapped']}/{warnings['n_hp_links_total']} "
          f"(non mappati -> .tmp/build_warnings.json)")


if __name__ == "__main__":
    main()
