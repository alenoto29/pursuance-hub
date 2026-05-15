import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
viz = importlib.import_module("03_viz")

FORNITORI_MAP = {
    "meta": {"run_date": "2026-05-15", "export_version": "v2", "n_fornitori": 1,
             "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
             "color_counts": {"green": 2, "red": 1, "purple": 0},
             "flag_counts": {"orphan": 1, "deep": 0, "no_madre": 0}},
    "fornitori": [
        {"fornitore": "enel", "madre_id": "1", "n_sottopagine": 2, "n_red": 1,
         "subtree_health": 0.5},
    ],
    "nodes": [
        {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
         "fornitore": "enel", "role": "madre", "hop": 1, "tipo": None, "color": "green",
         "links_in": 4, "links_out": 6, "parent_madre": None, "linked_from_madre": None,
         "flags": []},
        {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "offerte",
         "color": "green", "links_in": 3, "links_out": 1, "parent_madre": ".../enel/",
         "linked_from_madre": True, "flags": []},
        {"id": "3", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/voltura/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "voltura",
         "color": "red", "links_in": 0, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": False, "flags": ["orphan"]},
    ],
    "edges": [{"from_id": "1", "to_id": "2"}],
}


def test_viz_single_html_file():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert "cytoscape" in html.lower()


def test_viz_embeds_data_no_placeholder_left():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "__DATA_JSON__" not in html
    assert '"fornitore": "enel"' in html or '"fornitore":"enel"' in html


def test_viz_has_two_levels_and_shell():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "renderLevel1" in html and "renderLevel2" in html
    assert "f-tipo" in html and "f-stato" in html and "f-forn" in html
    assert 'id="search"' in html
    assert "subtree_health" in html


def test_viz_escapes_script_close():
    m = {"meta": {"run_date": "x", "export_version": "v2", "n_fornitori": 0, "n_nodes": 0,
                  "n_madri": 0, "n_sottopagine": 0, "color_counts": {"green": 0, "red": 0,
                  "purple": 0}, "flag_counts": {"orphan": 0, "deep": 0, "no_madre": 0}},
         "fornitori": [], "edges": [],
         "nodes": [{"id": "1", "url": "https://www.papernest.it/x/</script>/",
                    "fornitore": "x", "role": "madre", "hop": 1, "tipo": None,
                    "color": "green", "links_in": 0, "links_out": 0, "parent_madre": None,
                    "linked_from_madre": None, "flags": []}]}
    html = viz.build_viz_html(m)
    body = html.split("const DATA =")[1].split("</script>")[0]
    assert "</script>" not in body


if __name__ == "__main__":
    test_viz_single_html_file()
    test_viz_embeds_data_no_placeholder_left()
    test_viz_has_two_levels_and_shell()
    test_viz_escapes_script_close()
    print("test_viz: PASS")
