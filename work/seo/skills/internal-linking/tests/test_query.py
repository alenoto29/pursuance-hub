import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from query import canonicalize, get_anchors, suggest_links, url_exists


def test_canonicalize_strips_fragment():
    assert canonicalize("https://www.papernest.it/luce-gas/bolletta/#x") == "https://www.papernest.it/luce-gas/bolletta/"


def test_canonicalize_strips_query():
    assert canonicalize("https://www.papernest.it/luce-gas/bolletta/?utm=x") == "https://www.papernest.it/luce-gas/bolletta/"


def test_get_anchors_known():
    a = get_anchors("https://www.papernest.it/luce-gas/bolletta/")
    assert a is not None and len(a) > 0


def test_get_anchors_unknown():
    assert get_anchors("https://www.papernest.it/inesistente/") is None


def test_suggest_links_basic():
    res = suggest_links(
        source_url="https://www.papernest.it/luce-gas/contatore/",
        topic_keywords=["bolletta", "lettura"],
        k=3,
    )
    assert len(res) <= 3
    assert all(len(t) == 3 for t in res)
    source_can = canonicalize("https://www.papernest.it/luce-gas/contatore/")
    for url, _, _ in res:
        assert canonicalize(url) != source_can


def test_url_exists():
    assert url_exists("https://www.papernest.it/luce-gas/bolletta/")
    assert not url_exists("https://www.papernest.it/totally-fake/")
