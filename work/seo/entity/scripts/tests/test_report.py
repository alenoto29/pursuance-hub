import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
report = importlib.import_module("02_report")

FORNITORI_MAP = {
    "meta": {
        "run_date": "2026-05-15", "export_version": "v2",
        "n_fornitori": 1, "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
        "color_counts": {"green": 2, "red": 1, "purple": 0},
        "flag_counts": {"orphan": 1, "deep": 0, "no_madre": 0},
    },
    "fornitori": [
        {"fornitore": "enel", "madre_id": "1", "n_sottopagine": 2, "n_red": 1,
         "subtree_health": 0.5},
    ],
    "nodes": [
        {"id": "1", "url": ".../enel/", "fornitore": "enel", "role": "madre", "hop": 1,
         "tipo": None, "color": "green", "links_in": 4, "links_out": 6,
         "parent_madre": ".../enel/", "linked_from_madre": None, "flags": []},
        {"id": "2", "url": ".../enel/offerte/", "fornitore": "enel", "role": "sottopagina",
         "hop": 2, "tipo": "offerte", "color": "green", "links_in": 3, "links_out": 1,
         "parent_madre": ".../enel/", "linked_from_madre": True, "flags": []},
        {"id": "3", "url": ".../enel/voltura/", "fornitore": "enel", "role": "sottopagina",
         "hop": 2, "tipo": "voltura", "color": "red", "links_in": 0, "links_out": 0,
         "parent_madre": ".../enel/", "linked_from_madre": False, "flags": ["orphan"]},
    ],
}


def test_report_summary():
    md = report.render_report(FORNITORI_MAP)
    assert "# Report IA Fornitori" in md
    assert "2026-05-15" in md
    assert "v2" in md


def test_report_lists_red_pages():
    md = report.render_report(FORNITORI_MAP)
    assert "rosse" in md.lower()
    assert ".../enel/voltura/" in md


def test_report_hop_distribution():
    md = report.render_report(FORNITORI_MAP)
    assert "Distribuzione hop" in md
    assert "| 1 | 1 |" in md
    assert "| 2 | 2 |" in md


def test_report_per_fornitore():
    md = report.render_report(FORNITORI_MAP)
    assert "## Per fornitore" in md
    assert "enel" in md
    assert "offerte" in md


if __name__ == "__main__":
    test_report_summary()
    test_report_lists_red_pages()
    test_report_hop_distribution()
    test_report_per_fornitore()
    print("test_report: PASS")
