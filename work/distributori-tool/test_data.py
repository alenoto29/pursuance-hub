#!/usr/bin/env python3

import json
import unittest
from pathlib import Path

from build_data import normalize, normalize_phones, normalize_url


ROOT = Path(__file__).parent


class BuildDataTests(unittest.TestCase):
    def test_normalize_is_accent_insensitive(self):
        self.assertEqual(normalize("Forlì-Cesena"), "forli cesena")

    def test_multiple_phones_are_preserved(self):
        self.assertEqual(
            normalize_phones("800130336 - 06/51833082"),
            ["800130336", "0651833082"],
        )

    def test_url_gets_a_scheme(self):
        self.assertEqual(normalize_url("www.example.it"), "https://www.example.it")

    def test_generated_dataset_contract(self):
        data = json.loads((ROOT / "data/distributors.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["places"]), 7_890)
        self.assertTrue(all(place["municipality"] for place in data["places"]))
        self.assertTrue(all(place["province"] for place in data["places"]))
        self.assertTrue(all(place["electricity"] or place["gas"] for place in data["places"]))
        self.assertTrue(
            all(
                operator["phones"]
                for place in data["places"]
                for operator in place["electricity"]
            )
        )

    def test_known_locations(self):
        data = json.loads((ROOT / "data/distributors.json").read_text(encoding="utf-8"))
        by_place = {(place["municipality"], place["province"]): place for place in data["places"]}
        self.assertIn("20121", by_place[("Milano", "MI")]["caps"])
        self.assertEqual(by_place[("Roma", "RM")]["electricity"][0]["phones"], ["800130336", "0651833082"])
        self.assertEqual(by_place[("Agrigento", "AG")]["electricity"][0]["name"], "E-DISTRIBUZIONE S.P.A.")


if __name__ == "__main__":
    unittest.main()
