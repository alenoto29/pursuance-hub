#!/usr/bin/env python3
import csv
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import normalize_ops_offers
import run_harness


class NormalizeOpsOffersTest(unittest.TestCase):
    source = REPO_ROOT / "work" / "landing-risparmio" / "Italy O&R __ Ops offers overview - Energy.csv"

    def test_normalizes_active_b2c_ops_rows_and_synthetic_dual(self):
        # attese allineate al CSV Ops "Last update 2026/07/03" (21 singole + 4 dual)
        rows = normalize_ops_offers.normalize_ops_offers(self.source)

        self.assertEqual(len(rows), 24)
        self.assertTrue(all(row["market_segment"] == "B2C" for row in rows))
        self.assertTrue(all(row["is_currently_available"] == "Yes" for row in rows))
        self.assertEqual(sum(row["service_type"] == "dual" for row in rows), 4)
        # note vincolo Ops nel nome ("only in bundle", "only for pertinenze", "bundle e-bike") = escluse
        self.assertFalse(any("(only" in row["offer_name"].lower() or "(bundle" in row["offer_name"].lower() for row in rows))

    def test_variable_offer_uses_pun_assumption(self):
        rows = normalize_ops_offers.normalize_ops_offers(self.source, include_dual=False)
        offer = next(row for row in rows if row["offer_id"] == "iren-iren-10x3-luce-verde-variabile-luce")

        # unit raw "PUN + 0,0332€": virgola decimale + simbolo euro gestiti dal parser
        expected = ((0.1195 + 0.0332) * 2600) + (13.25 * 12)
        self.assertEqual(float(offer["estimated_annual_cost_eur"]), round(expected, 2))
        self.assertEqual(offer["pricing_type"], "variabile")

    def test_output_catalog_is_compatible_with_harness(self):
        rows = normalize_ops_offers.normalize_ops_offers(self.source)
        bill = run_harness.load_json(ROOT / "fixtures" / "bill_input.sample.json")

        with tempfile.TemporaryDirectory() as tmpdir:
            catalog = Path(tmpdir) / "offer_catalog.csv"
            normalize_ops_offers.write_catalog(catalog, rows)
            offers = run_harness.load_offers(catalog)
            recommendation = run_harness.build_recommendation(bill, offers)

        self.assertEqual(recommendation["status"], "ready")
        self.assertEqual(recommendation["primary_offer"]["service_type"], "dual")
        self.assertTrue(recommendation["primary_offer"]["offer_id"].endswith("dual-best-b2c"))


if __name__ == "__main__":
    unittest.main()
