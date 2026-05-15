import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
fs = importlib.import_module("01_fornitori_subset")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
GRAPH_V2 = {
    "nodes": [
        {"id": "0", "url": PFX, "links_in": 5, "links_out": 9},
        {"id": "1", "url": PFX + "enel/", "links_in": 4, "links_out": 6},
        {"id": "2", "url": PFX + "enel/offerte/", "links_in": 3, "links_out": 1},
        {"id": "3", "url": PFX + "enel/offerte/flex-luce/", "links_in": 1, "links_out": 0},
        {"id": "4", "url": PFX + "enel/voltura/", "links_in": 0, "links_out": 0},
        {"id": "5", "url": PFX + "iren/iren-sub/", "links_in": 2, "links_out": 0},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "links_in": 1, "links_out": 1},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2"},
        {"from_id": "2", "to_id": "3"},
        {"from_id": "9", "to_id": "1"},
    ],
}


def _node(result, nid):
    return next(n for n in result["nodes"] if n["id"] == nid)


def test_only_prefix_kept():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert {n["id"] for n in r["nodes"]} == {"0", "1", "2", "3", "4", "5"}


def test_role_hop():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert (_node(r, "0")["role"], _node(r, "0")["hop"]) == ("cluster_root", 0)
    assert (_node(r, "1")["role"], _node(r, "1")["hop"]) == ("madre", 1)
    assert (_node(r, "2")["role"], _node(r, "2")["hop"]) == ("sottopagina", 2)
    assert (_node(r, "3")["role"], _node(r, "3")["hop"]) == ("sottopagina", 3)


def test_color_linked_from_madre():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["linked_from_madre"] is True
    assert _node(r, "2")["color"] == "green"
    assert _node(r, "4")["linked_from_madre"] is False
    assert _node(r, "4")["color"] == "red"
    assert _node(r, "1")["color"] == "green"
    assert _node(r, "0")["color"] == "purple"


def test_tipo():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["tipo"] == "offerte"
    assert _node(r, "3")["tipo"] == "offerte"
    assert _node(r, "1")["tipo"] is None


def test_intra_cluster_edges_only():
    r = fs.build_fornitori_map(GRAPH_V2)
    pairs = {(e["from_id"], e["to_id"]) for e in r["edges"]}
    assert pairs == {("1", "2"), ("2", "3")}


def test_subtree_health():
    r = fs.build_fornitori_map(GRAPH_V2)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    assert enel["n_sottopagine"] == 3
    assert enel["n_red"] == 2
    assert abs(enel["subtree_health"] - 2 / 3) < 1e-9


def test_flags_and_meta():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert "orphan" in _node(r, "4")["flags"]
    assert _node(r, "3")["flags"] == []  # hop 3 NOT > DEEP_THRESHOLD (3)
    assert "no_madre" in _node(r, "5")["flags"]
    assert r["meta"]["n_fornitori"] == 2
    assert r["meta"]["color_counts"]["red"] >= 2


if __name__ == "__main__":
    test_only_prefix_kept()
    test_role_hop()
    test_color_linked_from_madre()
    test_tipo()
    test_intra_cluster_edges_only()
    test_subtree_health()
    test_flags_and_meta()
    print("test_fornitori_subset: PASS")
