import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
build = importlib.import_module("01_build_graph")

INVENTORY = [
    {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"},
    {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"},
    {"id": "3", "url": "https://www.papernest.it/luce-gas/bolletta/"},
]
GRAPH_V1 = {
    "nodes": [
        {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/",
         "depth": 2, "links_in": 1, "links_out": 1, "cluster_l2": "fornitori-energia-elettrica"},
        {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
         "depth": 3, "links_in": 1, "links_out": 0, "cluster_l2": "fornitori-energia-elettrica"},
        {"id": "3", "url": "https://www.papernest.it/luce-gas/bolletta/",
         "depth": 2, "links_in": 1, "links_out": 1, "cluster_l2": "bolletta"},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2", "anchor": "Enel", "target_url": ".../enel/"},
        {"from_id": "3", "to_id": "1", "anchor": "Fornitori", "target_url": ".../fornitori.../"},
        {"from_id": "3", "to_id": None, "anchor": "rotto", "target_url": ".../broken/"},
    ],
}
HP_LINKS = {
    "links": [
        "https://www.papernest.it/luce-gas/bolletta/",
        "https://www.papernest.it/pagina-non-in-inventory/",
    ]
}


def test_hp_node_present():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    ids = {n["id"] for n in graph["nodes"]}
    assert "HP" in ids
    hp = next(n for n in graph["nodes"] if n["id"] == "HP")
    assert hp["url"] == "https://www.papernest.it/"


def test_hp_edges_link_to_inventory_nodes():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    hp_edges = [e for e in graph["edges"] if e["from_id"] == "HP"]
    assert len(hp_edges) == 1
    assert hp_edges[0]["to_id"] == "3"  # /luce-gas/bolletta/


def test_unmapped_hp_links_go_to_warnings():
    _, warnings = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert "https://www.papernest.it/pagina-non-in-inventory/" in warnings["hp_links_unmapped"]


def test_broken_edges_excluded():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert all(e["to_id"] is not None for e in graph["edges"])
    # 2 edge v1 validi + 1 edge HP = 3
    assert len(graph["edges"]) == 3


def test_node_count():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert len(graph["nodes"]) == 4  # 3 v1 + HP


def test_reserved_hp_id_raises():
    bad_graph = {
        "nodes": [{"id": "HP", "url": "https://www.papernest.it/x/"}],
        "edges": [],
    }
    try:
        build.build_full_graph([], bad_graph, {"links": []})
    except ValueError:
        return
    raise AssertionError("expected ValueError for reserved 'HP' id")


if __name__ == "__main__":
    test_hp_node_present()
    test_hp_edges_link_to_inventory_nodes()
    test_unmapped_hp_links_go_to_warnings()
    test_broken_edges_excluded()
    test_node_count()
    test_reserved_hp_id_raises()
    print("test_build_graph: PASS")
