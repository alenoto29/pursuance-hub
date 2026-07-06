import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
viz = importlib.import_module("03_viz")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"

FORNITORI_MAP = {
    "meta": {"run_date": "2026-05-15", "export_version": "v2", "n_fornitori": 1,
             "n_nodes": 4, "n_madri": 1, "n_madri_green": 1, "n_madri_red": 0,
             "n_sottopagine": 2,
             "color_counts": {"green": 2, "red": 1, "purple": 1},
             "flag_counts": {"orphan": 1, "deep": 0, "no_madre": 0},
             "hub_fallback_used": False},
    "fornitori": [
        {"fornitore": "enel", "madre_id": "1", "madre_color": "green",
         "n_sottopagine": 2, "n_red": 1, "subtree_health": 0.5},
    ],
    "nodes": [
        {"id": "0", "url": PFX, "fornitore": None, "role": "cluster_root",
         "hop": 0, "tipo": None, "color": "purple", "links_in": 0, "links_out": 1,
         "parent_madre": None, "linked_from_madre": None, "linked_from_hub": None,
         "flags": []},
        {"id": "1", "url": PFX + "enel/",
         "fornitore": "enel", "role": "madre", "hop": 1, "tipo": None, "color": "green",
         "links_in": 4, "links_out": 6, "parent_madre": None,
         "linked_from_madre": None, "linked_from_hub": True, "flags": []},
        {"id": "2", "url": PFX + "enel/offerte/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "offerte",
         "color": "green", "links_in": 3, "links_out": 1, "parent_madre": ".../enel/",
         "linked_from_madre": True, "linked_from_hub": None, "flags": []},
        {"id": "3", "url": PFX + "enel/voltura/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "voltura",
         "color": "red", "links_in": 0, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": False, "linked_from_hub": None, "flags": ["orphan"]},
    ],
    "edges": [{"from_id": "0", "to_id": "1"}, {"from_id": "1", "to_id": "2"}],
}


def test_viz_single_html_file():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert "cytoscape" in html.lower()


def test_viz_embeds_data_no_placeholder_left():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "__DATA_JSON__" not in html
    assert '"fornitore": "enel"' in html or '"fornitore":"enel"' in html


def test_viz_includes_dagre_cdn():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "dagre" in html.lower()
    assert "cytoscape-dagre" in html


def test_viz_has_two_levels_and_neural_hover():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "renderLevel1" in html and "renderLevel2" in html
    assert "neuralFocus" in html and "neuralReset" in html
    assert "pseudo-lg-root" in html  # pseudo-root /luce-gas/


def test_viz_has_sidebar_filters_and_panel():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert 'id="sidebar"' in html
    assert 'id="forn-list"' in html
    # tipo filter rimosso (legenda v2): solo stato + fornitore + hop
    assert 'id="tipo-list"' not in html
    assert 'id="hop-row"' in html
    assert 'id="reset-filters"' in html
    assert 'id="panel"' in html
    assert 'id="search"' in html


def test_viz_l1_state_classes_present():
    """Le 4 classi CSS per madri L1 devono esistere nello stylesheet cytoscape."""
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "madre-green" in html
    assert "madre-yellow" in html
    assert "madre-orange" in html
    assert "madre-red" in html


def test_viz_default_fit_padding():
    html = viz.build_viz_html(FORNITORI_MAP)
    # cy.fit(undefined, 40) — padding 40 default richiesto da spec V13
    assert "cy.fit(undefined, 40)" in html


def test_viz_serve_helper_exists():
    assert hasattr(viz, "_serve")


def test_viz_escapes_script_close():
    m = {"meta": {"run_date": "x", "export_version": "v2", "n_fornitori": 0, "n_nodes": 0,
                  "n_madri": 0, "n_madri_green": 0, "n_madri_red": 0, "n_sottopagine": 0,
                  "color_counts": {"green": 0, "red": 0, "purple": 0},
                  "flag_counts": {"orphan": 0, "deep": 0, "no_madre": 0},
                  "hub_fallback_used": False},
         "fornitori": [], "edges": [],
         "nodes": [{"id": "1", "url": "https://www.papernest.it/x/</script>/",
                    "fornitore": "x", "role": "madre", "hop": 1, "tipo": None,
                    "color": "green", "links_in": 0, "links_out": 0, "parent_madre": None,
                    "linked_from_madre": None, "linked_from_hub": True, "flags": []}]}
    html = viz.build_viz_html(m)
    body = html.split("const CLUSTERS_DATA =")[1].split("</script>")[0]
    assert "</script>" not in body


if __name__ == "__main__":
    test_viz_single_html_file()
    test_viz_embeds_data_no_placeholder_left()
    test_viz_includes_dagre_cdn()
    test_viz_has_two_levels_and_neural_hover()
    test_viz_has_sidebar_filters_and_panel()
    test_viz_l1_state_classes_present()
    test_viz_default_fit_padding()
    test_viz_serve_helper_exists()
    test_viz_escapes_script_close()
    print("test_viz: PASS")
