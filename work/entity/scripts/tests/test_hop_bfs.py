import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
bfs = importlib.import_module("02_hop_bfs")

# Grafo: HP->A, A->B, B->C, HP->C (scorciatoia). D isolato.
NODES = [
    {"id": "HP"}, {"id": "A"}, {"id": "B"}, {"id": "C"}, {"id": "D"},
]
EDGES = [
    {"from_id": "HP", "to_id": "A"},
    {"from_id": "A", "to_id": "B"},
    {"from_id": "B", "to_id": "C"},
    {"from_id": "HP", "to_id": "C"},
]


def test_hp_is_hop_zero():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["HP"] == 0


def test_direct_neighbor_is_hop_one():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["A"] == 1


def test_shortcut_wins_over_long_path():
    # C raggiungibile via HP->A->B->C (3) o via HP->C (1). BFS deve dare 1.
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["C"] == 1


def test_intermediate_node_depth():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["B"] == 2


def test_unreachable_node_is_none():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["D"] is None


if __name__ == "__main__":
    test_hp_is_hop_zero()
    test_direct_neighbor_is_hop_one()
    test_shortcut_wins_over_long_path()
    test_intermediate_node_depth()
    test_unreachable_node_is_none()
    print("test_hop_bfs: PASS")
