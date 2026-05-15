import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
pe = importlib.import_module("00_parse_export")

MOCK_CSV = (
    "﻿ID,Title,Content,Permalink\r\n"
    '1,"Enel","<p>body</p>","https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"\r\n'
    '2,"Root anomaly","<p>x</p>","https://www.papernest.it/"\r\n'
    '3,"Test page","<p>x</p>","https://www.papernest.it/luce-gas/test/"\r\n'
    '4,"Dup enel","<p>y</p>","https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel"\r\n'
)
MOCK_ROBOTS = "User-agent: *Disallow: /wp-admin/Allow: /wp-admin/admin-ajax.phpDisallow: /luce-gas/test/\nDisallow: /img\n"


def test_parse_records_strips_bom_and_reads_all():
    recs = pe.parse_records(MOCK_CSV)
    assert len(recs) == 4
    assert recs[0]["id"] == "1"
    assert recs[0]["permalink"] == "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"
    assert recs[0]["content"] == "<p>body</p>"


def test_parse_robots_disallow_handles_concatenated_format():
    rules = pe.parse_robots_disallow(MOCK_ROBOTS)
    assert "/wp-admin/" in rules
    assert "/luce-gas/test/" in rules
    assert "/img" in rules
    assert not any(r.startswith("Allow") for r in rules)


def test_derive_path_meta():
    meta = pe.derive_path_meta(
        "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/")
    assert meta["path"] == "/luce-gas/fornitori-energia-elettrica/enel/offerte/"
    assert meta["breadcrumb"] == ["luce-gas", "fornitori-energia-elettrica", "enel", "offerte"]
    assert meta["slug"] == "offerte"
    assert meta["depth"] == 4
    assert meta["cluster_l1"] == "luce-gas"
    assert meta["cluster_l2"] == "fornitori-energia-elettrica"
    assert meta["cluster_l3"] == "enel"


def test_derive_path_meta_short_url():
    meta = pe.derive_path_meta("https://www.papernest.it/luce-gas/")
    assert meta["cluster_l2"] is None
    assert meta["cluster_l3"] is None
    assert meta["depth"] == 1


def test_build_inventory_drops_root_robots_dup():
    recs = pe.parse_records(MOCK_CSV)
    rules = pe.parse_robots_disallow(MOCK_ROBOTS)
    inventory, dropped = pe.build_inventory(recs, rules)
    inv_urls = {n["url"] for n in inventory}
    assert "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/" in inv_urls
    assert len(inventory) == 1
    reasons = {d["reason"] for d in dropped}
    assert reasons == {"root_anomaly", "robots_disallow", "duplicate"}


def test_build_inventory_node_shape():
    recs = pe.parse_records(MOCK_CSV)
    inventory, _ = pe.build_inventory(recs, [])
    enel = next(n for n in inventory if "enel" in n["url"])
    assert set(enel.keys()) == {"id", "url", "path", "slug", "breadcrumb",
                                "depth", "cluster_l1", "cluster_l2", "cluster_l3", "has_content"}
    assert enel["has_content"] is True


def test_parse_robots_disallow_wildcard_does_not_block_everything():
    rules = pe.parse_robots_disallow("Disallow: /*.ppn.cat\nDisallow: /ey*\n")
    # /*.ppn.cat split('*')[0] = '/' MUST be rejected
    assert "/" not in rules
    # /ey* split('*')[0] = '/ey' is valid prefix
    assert "/ey" in rules


if __name__ == "__main__":
    test_parse_records_strips_bom_and_reads_all()
    test_parse_robots_disallow_handles_concatenated_format()
    test_derive_path_meta()
    test_derive_path_meta_short_url()
    test_build_inventory_drops_root_robots_dup()
    test_build_inventory_node_shape()
    test_parse_robots_disallow_wildcard_does_not_block_everything()
    print("test_parse_export: PASS")
