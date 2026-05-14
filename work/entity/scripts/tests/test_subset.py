import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
subset = importlib.import_module("03_fornitori_subset")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
GRAPH_FULL = {
    "nodes": [
        {"id": "HP", "url": "https://www.papernest.it/", "hop_depth": 0, "links_in": 0},
        {"id": "1", "url": PFX, "hop_depth": 1, "links_in": 5},
        {"id": "2", "url": PFX + "enel/", "hop_depth": 2, "links_in": 4},
        {"id": "3", "url": PFX + "enel/enel-energia/", "hop_depth": 3, "links_in": 2},
        {"id": "4", "url": PFX + "enel/enel-orphan/", "hop_depth": None, "links_in": 0},
        {"id": "5", "url": PFX + "iren/iren-sub/", "hop_depth": 6, "links_in": 1},
        {"id": "6", "url": PFX + "enel/enel-energia/sub/subsub/", "hop_depth": 4, "links_in": 1},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "hop_depth": 1, "links_in": 3},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2"},
        {"from_id": "2", "to_id": "3"},
        # 4 (enel-orphan) NON linkato dalla madre 2 -> detached
        # 5 (iren-sub) ha fornitore 'iren' senza pagina madre nel grafo -> no_madre
    ],
}


def _by_id(result, node_id):
    return next(n for n in result["nodes"] if n["id"] == node_id)


def test_only_fornitori_prefix_kept():
    result = subset.build_fornitori_map(GRAPH_FULL)
    ids = {n["id"] for n in result["nodes"]}
    assert ids == {"1", "2", "3", "4", "5", "6"}  # HP e bolletta esclusi


def test_roles_assigned():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "1")["role"] == "cluster_root"
    assert _by_id(result, "2")["role"] == "madre"
    assert _by_id(result, "3")["role"] == "sottopagina"


def test_fornitore_extracted():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "2")["fornitore"] == "enel"
    assert _by_id(result, "3")["fornitore"] == "enel"
    assert _by_id(result, "1")["fornitore"] is None


def test_linked_from_madre():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "3")["linked_from_madre"] is True
    assert _by_id(result, "4")["linked_from_madre"] is False
    assert _by_id(result, "1")["linked_from_madre"] is None  # cluster_root
    assert _by_id(result, "2")["linked_from_madre"] is None  # madre


def test_flags():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert "orphan" in _by_id(result, "4")["flags"]
    assert "unreachable" in _by_id(result, "4")["flags"]
    assert "detached_from_madre" in _by_id(result, "4")["flags"]
    assert "deep" in _by_id(result, "5")["flags"]      # hop_depth 6 > 4
    assert "no_madre" in _by_id(result, "5")["flags"]  # fornitore 'iren' senza madre
    assert _by_id(result, "3")["flags"] == []          # tutto ok


def test_meta_counts():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert result["meta"]["n_fornitori"] == 2  # enel, iren
    assert result["meta"]["flag_counts"]["deep"] == 1


def test_deep_url_fornitore_extraction():
    result = subset.build_fornitori_map(GRAPH_FULL)
    n6 = _by_id(result, "6")
    assert n6["fornitore"] == "enel"
    assert n6["role"] == "sottopagina"
    assert n6["parent_madre"] == PFX + "enel/"


if __name__ == "__main__":
    test_only_fornitori_prefix_kept()
    test_roles_assigned()
    test_fornitore_extracted()
    test_linked_from_madre()
    test_flags()
    test_meta_counts()
    test_deep_url_fornitore_extraction()
    print("test_subset: PASS")
