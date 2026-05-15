import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
fs = importlib.import_module("01_fornitori_subset")
hlf = importlib.import_module("hub_links_fallback")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
GRAPH_V2 = {
    "nodes": [
        {"id": "0", "url": PFX, "links_in": 5, "links_out": 9},
        {"id": "1", "url": PFX + "enel/", "links_in": 4, "links_out": 6},
        {"id": "2", "url": PFX + "enel/offerte/", "links_in": 3, "links_out": 1},
        {"id": "3", "url": PFX + "enel/offerte/flex-luce/", "links_in": 1, "links_out": 0},
        {"id": "4", "url": PFX + "enel/voltura/", "links_in": 0, "links_out": 0},
        {"id": "5", "url": PFX + "iren/iren-sub/", "links_in": 2, "links_out": 0},
        {"id": "6", "url": PFX + "edison/", "links_in": 1, "links_out": 0},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "links_in": 1, "links_out": 1},
    ],
    "edges": [
        {"from_id": "0", "to_id": "1"},   # hub → enel: madre verde
        {"from_id": "1", "to_id": "2"},   # enel → offerte
        {"from_id": "2", "to_id": "3"},   # offerte → flex-luce
        {"from_id": "9", "to_id": "1"},   # fuori cluster
        # nessun edge hub → edison: madre rossa
    ],
}


def _node(result, nid):
    return next(n for n in result["nodes"] if n["id"] == nid)


def test_only_prefix_kept():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert {n["id"] for n in r["nodes"]} == {"0", "1", "2", "3", "4", "5", "6"}


def test_role_hop():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert (_node(r, "0")["role"], _node(r, "0")["hop"]) == ("cluster_root", 0)
    assert (_node(r, "1")["role"], _node(r, "1")["hop"]) == ("madre", 1)
    assert (_node(r, "2")["role"], _node(r, "2")["hop"]) == ("sottopagina", 2)
    assert (_node(r, "3")["role"], _node(r, "3")["hop"]) == ("sottopagina", 3)


def test_color_sottopagina_linked_from_madre():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["linked_from_madre"] is True
    assert _node(r, "2")["color"] == "green"
    assert _node(r, "4")["linked_from_madre"] is False
    assert _node(r, "4")["color"] == "red"


def test_color_madre_linked_from_hub_green():
    r = fs.build_fornitori_map(GRAPH_V2)
    enel = _node(r, "1")
    assert enel["linked_from_hub"] is True
    assert enel["color"] == "green"


def test_color_madre_not_linked_from_hub_red():
    r = fs.build_fornitori_map(GRAPH_V2)
    edison = _node(r, "6")
    assert edison["linked_from_hub"] is False
    assert edison["color"] == "red"


def test_cluster_root_purple():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "0")["color"] == "purple"


def test_tipo():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["tipo"] == "offerte"
    assert _node(r, "3")["tipo"] == "offerte"
    assert _node(r, "1")["tipo"] is None


def test_intra_cluster_edges_only():
    r = fs.build_fornitori_map(GRAPH_V2)
    pairs = {(e["from_id"], e["to_id"]) for e in r["edges"]}
    assert pairs == {("0", "1"), ("1", "2"), ("2", "3")}


def test_subtree_health():
    r = fs.build_fornitori_map(GRAPH_V2)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    assert enel["n_sottopagine"] == 3
    assert enel["n_red"] == 2
    assert abs(enel["subtree_health"] - 2 / 3) < 1e-9
    assert enel["madre_color"] == "green"


def test_flags_and_meta():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert "orphan" in _node(r, "4")["flags"]
    assert _node(r, "3")["flags"] == []  # hop 3 NOT > DEEP_THRESHOLD (3)
    assert "no_madre" in _node(r, "5")["flags"]
    assert r["meta"]["n_fornitori"] == 3
    assert r["meta"]["n_madri_green"] == 1
    assert r["meta"]["n_madri_red"] == 1
    assert r["meta"]["hub_fallback_used"] is False


def test_url_normalization_robust_lookup():
    """Edge lookup deve normalizzare URL: trailing slash, host variants."""
    graph = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 1},
            {"id": "1", "url": PFX + "enel/", "links_in": 1, "links_out": 1},
            {"id": "2", "url": PFX + "enel/offerte/", "links_in": 1, "links_out": 0},
        ],
        "edges": [
            {"from_id": "0", "to_id": "1"},
            {"from_id": "1", "to_id": "2"},
        ],
    }
    r = fs.build_fornitori_map(graph)
    assert _node(r, "1")["color"] == "green"
    assert _node(r, "2")["linked_from_madre"] is True


def test_hub_fallback_activated_when_no_hub_edges(monkeypatch):
    """Se hub ha 0 edge in uscita, fallback HUB_LINKED_MADRI determina i colori."""
    graph_no_hub_edges = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 0},
            {"id": "1", "url": PFX + "enel/", "links_in": 0, "links_out": 0},
            {"id": "2", "url": PFX + "edison/", "links_in": 0, "links_out": 0},
        ],
        "edges": [],
    }
    monkeypatch.setattr(fs, "HUB_LINKED_MADRI", {PFX + "enel/"})
    r = fs.build_fornitori_map(graph_no_hub_edges)
    assert r["meta"]["hub_fallback_used"] is True
    assert _node(r, "1")["color"] == "green"  # in fallback list
    assert _node(r, "2")["color"] == "red"    # not in fallback list


def _run_with_monkeypatch():
    """Minimal monkeypatch shim for standalone run (no pytest)."""
    class MP:
        def __init__(self):
            self.saved = []
        def setattr(self, obj, name, value):
            self.saved.append((obj, name, getattr(obj, name)))
            setattr(obj, name, value)
        def undo(self):
            for obj, name, value in reversed(self.saved):
                setattr(obj, name, value)
    return MP()


if __name__ == "__main__":
    test_only_prefix_kept()
    test_role_hop()
    test_color_sottopagina_linked_from_madre()
    test_color_madre_linked_from_hub_green()
    test_color_madre_not_linked_from_hub_red()
    test_cluster_root_purple()
    test_tipo()
    test_intra_cluster_edges_only()
    test_subtree_health()
    test_flags_and_meta()
    test_url_normalization_robust_lookup()
    mp = _run_with_monkeypatch()
    try:
        test_hub_fallback_activated_when_no_hub_edges(mp)
    finally:
        mp.undo()
    print("test_fornitori_subset: PASS")
