#!/usr/bin/env python3
"""Tests for protected_tokens: tokens that must never change during rewrite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import protected_tokens as pt


def test_extracts_prices_codes_cta_hrefs():
    text = (
        'Iren costa 0,25 €/kWh e 0,90 €/Smc. Codice ARERA PUN, fascia F1. '
        'Sconto 30% sul <a href="https://iren.it/luce">sito</a>. CTA $IT_NRJ_LUCE$.'
    )
    tokens = pt.extract_protected(text)
    assert "0,25 €/kWh" in tokens
    assert "0,90 €/Smc" in tokens
    assert "30%" in tokens
    assert "PUN" in tokens
    assert "F1" in tokens
    assert "$IT_NRJ_LUCE$" in tokens
    assert "https://iren.it/luce" in tokens
    assert "Iren" in tokens  # supplier proper noun whitelist


def test_tokens_preserved_true_when_all_present():
    before = 'Iren a 0,25 €/kWh, codice PUN, $IT_NRJ_LUCE$ su https://iren.it/x'
    after = 'Con Iren paghi 0,25 €/kWh (PUN). Vai su https://iren.it/x — $IT_NRJ_LUCE$'
    assert pt.tokens_preserved(before, after) == (True, [])


def test_tokens_preserved_false_when_price_dropped():
    before = 'Iren a 0,25 €/kWh, codice PUN'
    after = 'Iren conviene, codice PUN'  # price gone
    ok, missing = pt.tokens_preserved(before, after)
    assert ok is False
    assert "0,25 €/kWh" in missing


def test_supplier_whitelist_loaded():
    assert "Iren" in pt.SUPPLIER_NAMES
    assert "Enel" in pt.SUPPLIER_NAMES


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
