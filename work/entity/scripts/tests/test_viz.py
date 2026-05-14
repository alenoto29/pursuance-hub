import importlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
viz = importlib.import_module("05_viz")

FORNITORI_MAP = {
    "meta": {"run_date": "2026-05-14", "n_fornitori": 1, "n_nodes": 2},
    "nodes": [
        {"id": "2", "url": ".../enel/", "fornitore": "enel", "role": "madre",
         "hop_depth": 2, "links_in": 4, "links_out": 5, "parent_madre": ".../enel/",
         "linked_from_madre": None, "reachable": True, "flags": []},
        {"id": "3", "url": ".../enel/sub/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": 6, "links_in": 1, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": True, "reachable": True, "flags": ["deep"]},
    ],
}


def test_viz_is_single_html_file():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert "cytoscape" in html.lower()


def test_viz_embeds_node_data():
    html = viz.build_viz_html(FORNITORI_MAP)
    # i dati nodi sono serializzati nell'HTML come JSON
    assert '"id": "2"' in html or '"id":"2"' in html
    assert "enel" in html


def test_viz_color_hop_buckets_present():
    html = viz.build_viz_html(FORNITORI_MAP)
    # la logica di colore per hop deve essere presente nel JS
    assert "hop_depth" in html


if __name__ == "__main__":
    test_viz_is_single_html_file()
    test_viz_embeds_node_data()
    test_viz_color_hop_buckets_present()
    print("test_viz: PASS")
