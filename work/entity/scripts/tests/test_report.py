import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
report = importlib.import_module("04_report")

FORNITORI_MAP = {
    "meta": {
        "run_date": "2026-05-14", "export_version": "v1",
        "n_fornitori": 1, "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
        "flag_counts": {"orphan": 1, "deep": 1, "detached_from_madre": 1,
                        "unreachable": 1, "no_madre": 0},
    },
    "nodes": [
        {"id": "2", "url": ".../enel/", "fornitore": "enel", "role": "madre",
         "hop_depth": 2, "links_in": 4, "links_out": 5, "parent_madre": ".../enel/",
         "linked_from_madre": None, "reachable": True, "flags": []},
        {"id": "3", "url": ".../enel/enel-energia/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": 3, "links_in": 2, "links_out": 1, "parent_madre": ".../enel/",
         "linked_from_madre": True, "reachable": True, "flags": []},
        {"id": "4", "url": ".../enel/enel-orphan/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": None, "links_in": 0, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": False, "reachable": False,
         "flags": ["orphan", "unreachable", "detached_from_madre"]},
    ],
}


def test_report_has_summary():
    md = report.render_report(FORNITORI_MAP)
    assert "# Report IA Fornitori" in md
    assert "2026-05-14" in md


def test_report_lists_orphans():
    md = report.render_report(FORNITORI_MAP)
    assert "Orphan" in md
    assert ".../enel/enel-orphan/" in md


def test_report_has_per_fornitore_table():
    md = report.render_report(FORNITORI_MAP)
    assert "## Per fornitore" in md
    assert "enel" in md


def test_report_hop_distribution():
    md = report.render_report(FORNITORI_MAP)
    assert "Distribuzione hop" in md
    assert "| 2 | 1 |" in md
    assert "| 3 | 1 |" in md
    assert "| null | 1 |" in md


if __name__ == "__main__":
    test_report_has_summary()
    test_report_lists_orphans()
    test_report_has_per_fornitore_table()
    test_report_hop_distribution()
    print("test_report: PASS")
