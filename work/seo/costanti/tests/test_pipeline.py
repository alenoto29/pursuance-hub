#!/usr/bin/env python3
"""Smoke test for work/seo/costanti/ — unit-level checks of lib/ + parser sanity.

Run: python3 work/seo/costanti/tests/test_pipeline.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lib import arera_parsers, costanti_io, naming, price_format, text_match  # noqa: E402

PASS = "✅"
FAIL = "❌"
results: list[tuple[str, bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    results.append((name, condition, detail))
    icon = PASS if condition else FAIL
    print(f"  {icon} {name}{(': ' + detail) if detail else ''}")


# ----------------------------------------------------------------------------
print("\n[text_match]")

check("norm strips accents and lowercases",
      text_match.norm("Più Energia S.p.A.") == "piu energia s p a")

check("tokens drops stopwords",
      "energia" not in text_match.tokens("Più Energia di casa"))

check("score_match identical",
      text_match.score_match("PLACET FISSA", "Edison", "PLACET FISSA", "Edison") >= 0.9)

check("score_match different",
      text_match.score_match("Foo", "Bar", "Baz Quux", "Other") < 0.4)

check("score_match squashed substring",
      text_match.score_match("Piu Controllo", "", "PiuControllo Casa", "") >= 0.8)

# ----------------------------------------------------------------------------
print("\n[price_format]")

v, k, u = price_format.parse_price("0,19100 €/kWh")
check("parse fisso italiano", v == 0.19100 and k == "fisso" and u == "€/kWh")

v, k, u = price_format.parse_price("PUN + 0,039996 €/kWh*")
check("parse variabile PUN", v == 0.039996 and k == "variabile_pun")

v, k, u = price_format.parse_price("PSV + 0.20000 €/Smc")
check("parse variabile PSV with dot", v == 0.20000 and k == "variabile_psv")

v, k, _ = price_format.parse_price("PUN")
check("parse PUN only", v is None and k == "pun_only")

v, k, _ = price_format.parse_price("PSV")
check("parse PSV only", v is None and k == "psv_only")

v, k, _ = price_format.parse_price("")
check("parse empty", v is None and k == "empty")

check("format K fisso NRJ",
      price_format.format_price_k(0.19200, "fisso", "NRJ") == "0,19200 €/kWh")

check("format K fisso GAS",
      price_format.format_price_k(0.59000, "fisso", "GAS") == "0,5900 €/Smc")

check("format K variable NRJ",
      price_format.format_price_k(0.039996, "variabile_pun", "NRJ") == "0,039996 €/kWh")

check("format LMN fisso",
      price_format.format_price_lmn(0.19200, "fisso", "NRJ") == "0,19200 €/kWh")

check("format LMN variabile NRJ",
      price_format.format_price_lmn(0.039996, "variabile_pun", "NRJ") == "PUN + 0,039996 €/kWh")

check("format LMN variabile GAS",
      price_format.format_price_lmn(0.20000, "variabile_psv", "GAS") == "PSV + 0,20000 €/Smc")

check("format CCV annual int",
      price_format.format_ccv_annual(144) == "144 €")

check("format CCV monthly",
      price_format.format_ccv_monthly(144) == "12 €")

check("prices_equal tolerance",
      price_format.prices_equal(0.19100, 0.19100 + 1e-7))

check("prices_equal None==None",
      price_format.prices_equal(None, None))

check("prices_equal None vs num",
      not price_format.prices_equal(None, 0.1))

# ----------------------------------------------------------------------------
print("\n[costanti_io]")

p = costanti_io.parse_title("IT_a2a_NRJ_02_F1_Prezzo")
check("parse title luce F1",
      p is not None and p["provider"] == "a2a" and p["commodity"] == "NRJ"
      and p["nn"] == "02" and p["fascia"] == "F1" and p["side"] == "Prezzo")

p = costanti_io.parse_title("IT_a2a_GAS_01_Prezzo")
check("parse title gas no fascia",
      p is not None and p["fascia"] == "UNICA")

p = costanti_io.parse_title("IT_edison_NRJ_05_F23_Text")
check("parse title F23",
      p is not None and p["fascia"] == "F23" and p["side"] == "Text")

check("parse title invalid",
      costanti_io.parse_title("not_a_title") is None)

check("build title luce",
      costanti_io.build_title("a2a", "NRJ", "02", "F1", "Prezzo") == "IT_a2a_NRJ_02_F1_Prezzo")

check("build title gas",
      costanti_io.build_title("a2a", "GAS", "01", "unica", "Prezzo") == "IT_a2a_GAS_01_Prezzo")

# build_ambiguous_providers: synthetic rows with 3 different "ENERGIA X" suppliers
# all mapped to simplified "energia" (inherited bad naming) → should be flagged.
_fake_rows = []
def _fake_row(forn, title):
    r = [""] * costanti_io.NUM_COLS
    r[costanti_io.COL_FORNITORE] = forn
    r[costanti_io.COL_TITLE_PRICE] = title
    return r

_fake_rows = [
    _fake_row("ENERGIA PULITA S.R.L.", "IT_energia_NRJ_05_F1_Prezzo"),
    _fake_row("ENERGIA SOCIALE S.p.A.", "IT_energia_NRJ_06_F1_Prezzo"),
    _fake_row("ENERGIA VERDE ITALIA S.P.A.", "IT_energia_NRJ_07_F1_Prezzo"),
    _fake_row("A2A Energia", "IT_a2a_GAS_01_Prezzo"),
    _fake_row("A2A ENERGIA SPA", "IT_a2a_GAS_02_Prezzo"),  # variante scrittura stesso fornitore
    _fake_row("Levigas", "IT_levigas_NRJ_01_F1_Prezzo"),
]
_ambig = costanti_io.build_ambiguous_providers(_fake_rows)

check("ambiguous detects 'energia' (3 distinct suppliers)",
      "energia" in _ambig)
check("ambiguous does NOT flag 'a2a' (same supplier, 2 write variants)",
      "a2a" not in _ambig)
check("ambiguous does NOT flag 'levigas' (single supplier)",
      "levigas" not in _ambig)

# ----------------------------------------------------------------------------
print("\n[naming]")

check("simplify A2A Energia",
      naming.simplify_supplier("A2A Energia") == "a2a")

check("simplify Edison Energia S.p.A.",
      naming.simplify_supplier("Edison Energia S.p.A.") == "edison")

check("simplify Gas Sales energia",
      naming.simplify_supplier("Gas Sales energia") == "gassales")

check("simplify Butangas",
      naming.simplify_supplier("Butangas") == "butangas")

check("simplify Power Zeta srl keeps both tokens",
      naming.simplify_supplier("Power Zeta srl") == "powerzeta")

check("simplify Lenergia (compound) stays whole",
      naming.simplify_supplier("Lenergia") == "lenergia")

check("simplify Acienergia S.r.l. stays whole",
      naming.simplify_supplier("Acienergia S.r.l.") == "acienergia")

check("simplify numeric PIVA returns empty",
      naming.simplify_supplier("01016870329") == "")

check("simplify GRUPPO NORD PETROLI",
      naming.simplify_supplier("GRUPPO NORD PETROLI S.R.L.") == "grupponordpetroli")

check("simplify uses known map",
      naming.simplify_supplier("A2A Energia", {"A2A Energia": "a2a_existing"}) == "a2a_existing")

prog: dict[tuple[str, str], int] = {("a2a", "NRJ"): 5}
check("next_nn increments",
      naming.next_nn("a2a", "NRJ", prog) == "06")
check("next_nn mutates",
      prog[("a2a", "NRJ")] == 6)
check("next_nn first time",
      naming.next_nn("newprovider", "GAS", {}) == "01")

check("collision detected",
      naming.check_collision("a2a", {"a2a", "edison"}))
check("collision not detected",
      not naming.check_collision("newone", {"a2a", "edison"}))

# ----------------------------------------------------------------------------
print("\n[arera_parsers.supplier_name_from_url]")

check("url www.3energia.it",
      arera_parsers.supplier_name_from_url("https://www.3energia.it") == "3energia")
check("url www.enel.it",
      arera_parsers.supplier_name_from_url("https://www.enel.it/") == "enel")
check("url casa.a2aenergia.eu",
      arera_parsers.supplier_name_from_url("https://casa.a2aenergia.eu/placetfissa") == "a2aenergia")
check("url offerte.acegasapsamga",
      arera_parsers.supplier_name_from_url("https://offerte.acegasapsamga.it") == "acegasapsamga")
check("url empty",
      arera_parsers.supplier_name_from_url("") == "")
check("url too short (be)",
      arera_parsers.supplier_name_from_url("https://www.be.com") == "")
check("url generic (company)",
      arera_parsers.supplier_name_from_url("https://www.company.com") == "")

print("\n[arera_parsers] (real snapshot smoke test)")

REPO = ROOT.parent.parent
snapshot = REPO / "work" / "arera" / "2026-04-13"
if snapshot.exists():
    try:
        offers = arera_parsers.load_snapshot(snapshot)
        check(f"load_snapshot returns offers", len(offers) > 100,
              f"{len(offers)} offerte parsate")
        # Sanity: at least one of each segment
        segs = set(o["segmento"] for o in offers)
        check("all 4 segments present",
              segs == {"EP", "GP", "LML", "GML"},
              f"{sorted(segs)}")
        # Sanity: at least one offer with components
        with_comp = sum(1 for o in offers if o["components"])
        check("offers have components",
              with_comp > 100,
              f"{with_comp} offerte con componenti prezzo")
    except Exception as e:
        check("load_snapshot", False, f"ERROR: {e}")
else:
    print(f"  ⏭️  snapshot {snapshot} non esiste, skip")

# ----------------------------------------------------------------------------
print("\n" + "=" * 60)
n_pass = sum(1 for _, ok, _ in results if ok)
n_fail = len(results) - n_pass
print(f"Risultato: {n_pass}/{len(results)} test PASS, {n_fail} FAIL")
print("=" * 60)

sys.exit(0 if n_fail == 0 else 1)
