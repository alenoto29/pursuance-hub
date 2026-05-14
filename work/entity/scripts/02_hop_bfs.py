"""Step 02 — calcola l'hop depth (BFS dalla homepage) per ogni nodo del grafo.

Input: .tmp/graph_full.json
Output: data/graph_full.json (stessi nodi + campo hop_depth)
"""
import pathlib
import sys
from collections import deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
TMP_DIR = ENTITY_DIR / ".tmp"
ROOT_ID = "HP"


def compute_hop_depth(nodes, edges, root_id=ROOT_ID):
    """Ritorna {node_id: hop_depth}. BFS parte da root_id (default 'HP').

    hop_depth=None se un nodo non è raggiungibile da root_id.
    """
    adjacency = {n["id"]: [] for n in nodes}
    for edge in edges:
        if edge["from_id"] in adjacency:
            adjacency[edge["from_id"]].append(edge["to_id"])

    depths = {n["id"]: None for n in nodes}
    if root_id not in depths:
        raise RuntimeError(f"Nodo radice '{root_id}' assente dal grafo.")

    depths[root_id] = 0
    queue = deque([root_id])
    while queue:
        current = queue.popleft()
        for neighbor in adjacency.get(current, []):
            if neighbor in depths and depths[neighbor] is None:
                depths[neighbor] = depths[current] + 1
                queue.append(neighbor)
    return depths


def main():
    print("Step 02 — hop depth BFS")
    in_path = TMP_DIR / "graph_full.json"
    if not in_path.exists():
        print("ERRORE: .tmp/graph_full.json mancante — riesegui lo step 01.", file=sys.stderr)
        sys.exit(1)
    graph = load_json(in_path)
    depths = compute_hop_depth(graph["nodes"], graph["edges"])
    for node in graph["nodes"]:
        node["hop_depth"] = depths[node["id"]]

    reachable = sum(1 for d in depths.values() if d is not None)
    unreachable = len(depths) - reachable
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "graph_full.json", graph)
    print(f"  {reachable} nodi raggiungibili, {unreachable} non raggiungibili (hop_depth=null)")
    print(f"  -> data/graph_full.json")


if __name__ == "__main__":
    main()
