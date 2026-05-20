#!/usr/bin/env python3
"""Tests for node_segmenter: extract rewritable prose blocks, skip protected ones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import node_segmenter as ns

FIX = Path(__file__).resolve().parent / "fixtures"


def test_extracts_p_h2_li_not_protected():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    inners = [n.inner for n in nodes]
    # the intro <p>, the <h2>, and the <li> are rewritable
    assert any("Su questa pagina trovi" in t for t in inners)
    assert any("Come funziona il prezzo variabile" in t for t in inners)
    assert any("Attiva la" in t for t in inners)


def test_skips_table_and_schema():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    joined = " ".join(n.inner for n in nodes)
    assert "Offerta A" not in joined          # inside table/dashboard
    assert "@type" not in joined              # inside ld+json script


def test_node_ids_are_stable_and_unique():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    ids = [n.id for n in ns.segment(raw)]
    assert len(ids) == len(set(ids))
    # deterministic across calls
    assert ids == [n.id for n in ns.segment(raw)]


def test_inner_spans_match_raw():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    for n in ns.segment(raw):
        assert raw[n.start:n.end] == n.inner


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
