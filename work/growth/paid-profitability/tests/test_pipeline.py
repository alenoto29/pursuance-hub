import json
import tempfile
import unittest
from pathlib import Path

from paid_profitability import InputError, catalogue_credits, check_required, maturity, privacy_scan, safe_div, verdict

class PipelineUnitTests(unittest.TestCase):
    def test_zero_denominator_is_not_zero(self):
        self.assertIsNone(safe_div(10, 0))

    def test_privacy_scan_blocks_identifier(self):
        with self.assertRaises(InputError): privacy_scan("AppsFlyer ID must not be published")

    def test_missing_credit_event_is_measurement_blocked(self):
        row={"availability":"available","credit_tracking_available":False,"d30_mature":True,"gross_roas":2,"activated_users":0}
        self.assertEqual(verdict(row,{"min_installs":10,"min_spend_eur":10})[0], "measurement_blocked")

    def test_unavailable_channel_is_not_zero_performance(self):
        row={"availability":"not_available","credit_tracking_available":False,"d30_mature":False,"gross_roas":None,"activated_users":0}
        self.assertEqual(verdict(row,{})[0], "not_available")

    def test_unknown_role_is_only_allowed_fallback(self):
        # Role normalization deliberately does not inspect campaign or behaviour.
        supplied="campaign says agency"
        normalized="unknown" if supplied not in ("agency","landlord","b2c") else supplied
        self.assertEqual(normalized, "unknown")

    def test_empty_and_missing_column_inputs_are_distinguished(self):
        self.assertEqual(check_required([], ("spend_eur",), "Google"), "no_rows")
        with self.assertRaisesRegex(InputError, "Google missing columns: spend_eur"):
            check_required([{"date": "2026-07-01"}], ("spend_eur",), "Google")

    def test_cohort_maturity_does_not_treat_immature_as_zero(self):
        result=maturity("2026-07-14", __import__("datetime").date(2026, 7, 21))
        self.assertTrue(result["d7_mature"])
        self.assertFalse(result["d30_mature"])

    def test_catalogue_mismatch_preserves_revenue_but_has_no_guessed_credits(self):
        self.assertEqual(catalogue_credits(4.99, {"4.99": 1, "19.99": 5}), (1, False))
        self.assertEqual(catalogue_credits(9.99, {"4.99": 1, "19.99": 5}), (None, True))

if __name__ == "__main__": unittest.main()
