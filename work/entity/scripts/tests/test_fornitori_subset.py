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
        {"id": "7", "url": PFX + "enel/offerte/enel-move-gas/", "links_in": 1, "links_out": 0},
        {"id": "8", "url": PFX + "enel/offerte/orphan-deep/", "links_in": 0, "links_out": 0},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "links_in": 1, "links_out": 1},
    ],
    "edges": [
        {"from_id": "0", "to_id": "1"},   # hub → enel: madre verde
        {"from_id": "1", "to_id": "2"},   # enel → offerte (hop2 verde)
        {"from_id": "2", "to_id": "3"},   # offerte → flex-luce (hop3 parent linka = verde)
        {"from_id": "1", "to_id": "7"},   # enel → enel-move-gas (hop3 madre linka, parent no = giallo)
        {"from_id": "9", "to_id": "1"},   # fuori cluster
        # nessun edge hub → edison: madre rossa
        # nessun edge a 8 (orphan-deep): hop3 rosso
    ],
}


def _node(result, nid):
    return next(n for n in result["nodes"] if n["id"] == nid)


def test_only_prefix_kept():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    assert {n["id"] for n in r["nodes"]} == {"0", "1", "2", "3", "4", "5", "6", "7", "8"}


def test_role_hop():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    assert (_node(r, "0")["role"], _node(r, "0")["hop"]) == ("cluster_root", 0)
    assert (_node(r, "1")["role"], _node(r, "1")["hop"]) == ("madre", 1)
    assert (_node(r, "2")["role"], _node(r, "2")["hop"]) == ("sottopagina", 2)
    assert (_node(r, "3")["role"], _node(r, "3")["hop"]) == ("sottopagina", 3)


def test_color_sottopagina_hop2():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    # hop=2 verde se madre linka
    assert _node(r, "2")["linked_from_madre"] is True
    assert _node(r, "2")["color"] == "green"
    # hop=2 rosso se madre non linka
    assert _node(r, "4")["linked_from_madre"] is False
    assert _node(r, "4")["color"] == "red"


def test_color_sottopagina_hop3_green_when_parent_links():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    # hop=3 flex-luce: parent /enel/offerte/ linka → verde
    n = _node(r, "3")
    assert n["linked_from_parent"] is True
    assert n["color"] == "green"


def test_color_sottopagina_hop3_yellow_when_only_madre_links():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    # hop=3 enel-move-gas: madre /enel/ linka, parent /enel/offerte/ no → giallo
    n = _node(r, "7")
    assert n["linked_from_madre"] is True
    assert n["linked_from_parent"] is False
    assert n["color"] == "yellow"


def test_color_sottopagina_hop3_red_when_none_link():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    n = _node(r, "8")
    assert n["linked_from_madre"] is False
    assert n["linked_from_parent"] is False
    assert n["color"] == "red"


def test_subtree_size_computed():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    # /enel/ ha sotto: offerte, flex-luce, voltura, enel-move-gas, orphan-deep = 5
    assert _node(r, "1")["subtree_size"] == 5
    # /enel/offerte/ ha sotto: flex-luce, enel-move-gas, orphan-deep = 3
    assert _node(r, "2")["subtree_size"] == 3
    # foglia
    assert _node(r, "3")["subtree_size"] == 0


def test_color_madre_linked_from_hub_green():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    enel = _node(r, "1")
    assert enel["linked_from_hub"] is True
    assert enel["color"] == "green"


def test_color_madre_not_linked_from_hub_red():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    edison = _node(r, "6")
    assert edison["linked_from_hub"] is False
    assert edison["color"] == "red"


def test_cluster_root_purple():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    assert _node(r, "0")["color"] == "purple"


def test_tipo():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    assert _node(r, "2")["tipo"] == "offerte"
    assert _node(r, "3")["tipo"] == "offerte"
    assert _node(r, "1")["tipo"] is None


def test_intra_cluster_edges_only():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    pairs = {(e["from_id"], e["to_id"]) for e in r["edges"]}
    assert pairs == {("0", "1"), ("1", "2"), ("2", "3"), ("1", "7")}


def test_subtree_health():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    # sottopagine: offerte(verde) flex-luce(verde) voltura(rosso)
    # enel-move-gas(giallo) orphan-deep(rosso) = 5 totali
    assert enel["n_sottopagine"] == 5
    assert enel["n_red"] == 2
    assert enel["n_yellow"] == 1
    # subtree_health = (2 + 0.5*1) / 5 = 0.5
    assert abs(enel["subtree_health"] - 0.5) < 1e-9
    assert enel["madre_color"] == "green"


def test_madre_l1_state_and_depth_violations():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    # Violations enel: voltura (hop2 madre non linka), orphan-deep (hop3 nessun
    # parent linka), enel-move-gas (hop3 solo madre linka = giallo, parent no).
    # flex-luce: parent /enel/offerte/ linka → OK.
    # offerte (hop2 madre linka) → OK.
    viol_ids = {v["id"] for v in enel["depth_violations"]}
    assert viol_ids == {"4", "7", "8"}
    assert enel["n_violations"] == 3
    assert enel["n_linked_ok"] == 2  # offerte + flex-luce
    # pct_linked_ok = 2/5 = 40.0% → ≤50% + madre verde → orange
    assert enel["pct_linked_ok"] == 40.0
    assert enel["madre_l1_state"] == "orange"

    edison = next(f for f in r["fornitori"] if f["fornitore"] == "edison")
    # Madre rossa (no hub link) → l1_state = red a prescindere
    assert edison["madre_l1_state"] == "red"

    iren = next(f for f in r["fornitori"] if f["fornitore"] == "iren")
    # iren ha madre mancante nell'export (solo iren-sub esiste) → madre None,
    # quindi madre_color None → l1_state = red (no madre = no hub link possibile)
    assert iren["madre_color"] is None
    assert iren["madre_l1_state"] == "red"


def test_madre_l1_state_green_when_no_violations():
    """Madre hub-linkata + 0 sottopagine violazioni → green."""
    graph = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 1},
            {"id": "1", "url": PFX + "enel/", "links_in": 1, "links_out": 2},
            {"id": "2", "url": PFX + "enel/offerte/", "links_in": 1, "links_out": 1},
            {"id": "3", "url": PFX + "enel/offerte/flex/", "links_in": 1, "links_out": 0},
        ],
        "edges": [
            {"from_id": "0", "to_id": "1"},
            {"from_id": "1", "to_id": "2"},
            {"from_id": "2", "to_id": "3"},
        ],
    }
    r = fs.build_fornitori_map(graph)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    assert enel["n_violations"] == 0
    assert enel["pct_linked_ok"] == 100.0
    assert enel["madre_l1_state"] == "green"


def test_madre_l1_state_yellow_above_50():
    """Madre hub-linkata + >50% figlie linkate (<100%) → yellow."""
    # 5 sottopagine hop2: 3 linkate (60%) → >50% → yellow
    graph = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 1},
            {"id": "1", "url": PFX + "enel/", "links_in": 1, "links_out": 3},
            {"id": "2", "url": PFX + "enel/a/", "links_in": 1, "links_out": 0},
            {"id": "3", "url": PFX + "enel/b/", "links_in": 1, "links_out": 0},
            {"id": "4", "url": PFX + "enel/c/", "links_in": 1, "links_out": 0},
            {"id": "5", "url": PFX + "enel/d/", "links_in": 0, "links_out": 0},
            {"id": "6", "url": PFX + "enel/e/", "links_in": 0, "links_out": 0},
        ],
        "edges": [
            {"from_id": "0", "to_id": "1"},
            {"from_id": "1", "to_id": "2"},
            {"from_id": "1", "to_id": "3"},
            {"from_id": "1", "to_id": "4"},
        ],
    }
    r = fs.build_fornitori_map(graph)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    assert enel["pct_linked_ok"] == 60.0
    assert enel["madre_l1_state"] == "yellow"


def test_madre_l1_state_orange_at_or_below_50():
    """Madre hub-linkata + ≤50% figlie linkate → orange."""
    # 4 sottopagine hop2: 2 linkate (50%) → ≤50% → orange
    graph = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 1},
            {"id": "1", "url": PFX + "enel/", "links_in": 1, "links_out": 2},
            {"id": "2", "url": PFX + "enel/a/", "links_in": 1, "links_out": 0},
            {"id": "3", "url": PFX + "enel/b/", "links_in": 1, "links_out": 0},
            {"id": "4", "url": PFX + "enel/c/", "links_in": 0, "links_out": 0},
            {"id": "5", "url": PFX + "enel/d/", "links_in": 0, "links_out": 0},
        ],
        "edges": [
            {"from_id": "0", "to_id": "1"},
            {"from_id": "1", "to_id": "2"},
            {"from_id": "1", "to_id": "3"},
        ],
    }
    r = fs.build_fornitori_map(graph)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    assert enel["pct_linked_ok"] == 50.0
    assert enel["madre_l1_state"] == "orange"


def test_flags_and_meta():
    r = fs.build_cluster_map(GRAPH_V2, PFX, fallback_madri=set())
    assert "orphan" in _node(r, "4")["flags"]
    assert _node(r, "3")["flags"] == []  # hop 3 NOT > DEEP_THRESHOLD (3)
    assert "no_madre" in _node(r, "5")["flags"]
    assert r["meta"]["n_fornitori"] == 3
    assert r["meta"]["n_madri_green"] == 1
    assert r["meta"]["n_madri_red"] == 1
    assert r["meta"]["hub_fallback_used"] is False
    assert r["meta"]["color_counts"]["yellow"] == 1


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


def test_hub_fallback_activated_when_no_hub_edges():
    """Se hub ha 0 edge in uscita, fallback madri determina i colori."""
    graph_no_hub_edges = {
        "nodes": [
            {"id": "0", "url": PFX, "links_in": 0, "links_out": 0},
            {"id": "1", "url": PFX + "enel/", "links_in": 0, "links_out": 0},
            {"id": "2", "url": PFX + "edison/", "links_in": 0, "links_out": 0},
        ],
        "edges": [],
    }
    r = fs.build_cluster_map(graph_no_hub_edges, PFX, fallback_madri={PFX + "enel/"})
    assert r["meta"]["hub_fallback_used"] is True
    assert _node(r, "1")["color"] == "green"  # in fallback list
    assert _node(r, "2")["color"] == "red"    # not in fallback list


def test_cluster_map_works_with_alternative_prefix():
    """build_cluster_map deve funzionare per qualsiasi prefix (operazioni, ...)."""
    OPS = "https://www.papernest.it/luce-gas/operazioni/"
    graph = {
        "nodes": [
            {"id": "0", "url": OPS, "links_in": 0, "links_out": 1},
            {"id": "1", "url": OPS + "disdetta/", "links_in": 1, "links_out": 0},
            {"id": "2", "url": OPS + "voltura/", "links_in": 0, "links_out": 0},
        ],
        "edges": [{"from_id": "0", "to_id": "1"}],
    }
    r = fs.build_cluster_map(graph, OPS)
    assert _node(r, "0")["role"] == "cluster_root"
    assert _node(r, "1")["color"] == "green"  # hub-linkata
    assert _node(r, "2")["color"] == "red"    # non hub-linkata
    assert r["meta"]["hub_fallback_used"] is False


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
    test_color_sottopagina_hop2()
    test_color_sottopagina_hop3_green_when_parent_links()
    test_color_sottopagina_hop3_yellow_when_only_madre_links()
    test_color_sottopagina_hop3_red_when_none_link()
    test_subtree_size_computed()
    test_color_madre_linked_from_hub_green()
    test_color_madre_not_linked_from_hub_red()
    test_cluster_root_purple()
    test_tipo()
    test_intra_cluster_edges_only()
    test_subtree_health()
    test_madre_l1_state_and_depth_violations()
    test_madre_l1_state_green_when_no_violations()
    test_madre_l1_state_yellow_above_50()
    test_madre_l1_state_orange_at_or_below_50()
    test_flags_and_meta()
    test_url_normalization_robust_lookup()
    test_hub_fallback_activated_when_no_hub_edges()
    test_cluster_map_works_with_alternative_prefix()
    print("test_fornitori_subset: PASS")
