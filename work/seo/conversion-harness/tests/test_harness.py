#!/usr/bin/env python3
import csv
import json
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_harness


class HarnessTest(unittest.TestCase):
    def test_ready_recommendation_ranks_partner_offers(self):
        bill = run_harness.load_json(ROOT / "fixtures" / "bill_input.sample.json")
        offers = run_harness.load_offers(ROOT / "fixtures" / "offer_catalog.sample.csv")

        result = run_harness.build_recommendation(bill, offers)

        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["primary_offer"]["offer_id"], "iren-dual-demo")
        self.assertEqual(len(result["locked_offers"]), 2)
        self.assertGreater(result["analysis"]["estimated_annual_saving_eur"], 0)

    def test_low_confidence_triggers_fallback(self):
        bill = run_harness.load_json(ROOT / "fixtures" / "bill_input.low_confidence.json")
        offers = run_harness.load_offers(ROOT / "fixtures" / "offer_catalog.sample.csv")

        result = run_harness.build_recommendation(bill, offers)

        self.assertEqual(result["status"], "fallback_required")
        self.assertIsNone(result["primary_offer"])
        self.assertTrue(result["analysis"]["fallback_reasons"])

    def test_lead_export_requires_phone(self):
        bill = run_harness.load_json(ROOT / "fixtures" / "bill_input.sample.json")
        recommendation = {"primary_offer": {"offer_id": "iren-dual-demo"}}
        lead = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "email": "mario.rossi@example.com",
            "consent_status": "accepted",
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                run_harness.write_lead_export(
                    Path(tmpdir) / "lead.csv",
                    lead,
                    bill,
                    recommendation,
                )

    def test_lead_export_writes_minimum_salesforce_shape(self):
        bill = run_harness.load_json(ROOT / "fixtures" / "bill_input.sample.json")
        recommendation = {"primary_offer": {"offer_id": "iren-dual-demo"}}
        lead = run_harness.load_json(ROOT / "fixtures" / "lead_input.sample.json")

        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "lead.csv"
            run_harness.write_lead_export(output, lead, bill, recommendation)
            with output.open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))

        self.assertEqual(rows[0]["email"], "mario.rossi@example.com")
        self.assertEqual(rows[0]["phone"], "+390612345678")
        self.assertEqual(rows[0]["recommended_offer_id"], "iren-dual-demo")


if __name__ == "__main__":
    unittest.main()
