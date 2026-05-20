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


def test_skips_target_with_protected_class():
    raw = '<p class="ppn-cta-box">Scopri l\'offerta ora.</p><p>Testo normale qui.</p>'
    inners = [n.inner for n in ns.segment(raw)]
    assert "Testo normale qui." in inners
    assert not any("Scopri l'offerta" in t for t in inners)


def test_multiple_paragraphs_roundtrip():
    raw = "<p>Primo paragrafo a 0,25 €/kWh.</p>\n<p>Secondo paragrafo.</p>\n<p>Terzo.</p>"
    nodes = ns.segment(raw)
    assert len([n for n in nodes if n.tag == "p"]) == 3
    for n in nodes:
        assert raw[n.start:n.end] == n.inner   # spans valid across multi-byte €


def test_apply_replacements_roundtrip_identity():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    same = {n.id: n.inner for n in nodes}
    assert ns.apply_replacements(raw, nodes, same) == raw


def test_apply_replacements_swaps_only_targeted():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    h2 = next(n for n in nodes if n.tag == "h2")
    out = ns.apply_replacements(raw, nodes, {h2.id: "Prezzo variabile spiegato"})
    assert "Prezzo variabile spiegato" in out
    assert "Come funziona il prezzo variabile" not in out
    assert "Offerta A" in out          # protected content untouched
    assert "0,25 €/kWh" in out         # other nodes untouched


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
