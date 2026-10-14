"""Regression checks for missing purchase metrics and sparse measured window edges."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path


class DashboardCoverageTests(unittest.TestCase):
    def evaluate(self, declarations, rows, expression):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node unavailable")
        js = (Path(__file__).resolve().parents[1] / "dashboard.js").read_text()
        functions = js[js.index("  function dailyValues("):js.index("  function productCoverage(")]
        program = """
const num = value => value === null || value === undefined || value === '' ? null : Number(value);
const later = (a,b) => a > b ? a : b, earlier = (a,b) => a < b ? a : b;
const addDays = (day,n) => {const d=new Date(day+'T00:00:00Z'); d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10)};
const periodKey = day => '2026-09-01';
const EVENT_LABEL = {af_purchase:'purchase',af_complete_registration:'registration',credit_used:'inventory'};
""" + "const metricCoverage = " + json.dumps(declarations) + ";\n" + functions
        program += "\nconst rows = " + json.dumps(rows) + ";\n"
        program += "const periods=[{key:'2026-09-01',start:'2026-09-01',end:'2026-09-07'}];\n"
        program += "console.log(JSON.stringify(" + expression + "));"
        return json.loads(subprocess.check_output([node, "-e", program], text=True))

    def test_purchase_missing_in_september_is_not_zero_or_measured(self):
        coverage = {"ios": {"af_purchase": {"windows": [["2026-07-01", "2026-08-31"]]}}}
        rows = [{"platform": "ios", "date": "2026-09-01", "af_purchase_users": None,
                 "af_complete_registration_users": 5}]
        value = self.evaluate(coverage, rows,
            "sumDailyByPeriod(rows,periods,r=>num(r.af_purchase_users),eventCoverage(rows,'af_purchase'))")
        self.assertIsNone(value["values"]["2026-09-01"])
        self.assertEqual(value["measuredDays"]["2026-09-01"], 0)

    def test_declared_sparse_event_window_counts_zero_days_without_bridging_gap(self):
        coverage = {"ios": {"af_purchase": {"windows": [["2026-09-01", "2026-09-02"],
                                                          ["2026-09-06", "2026-09-07"]]}}}
        rows = [{"platform": "ios", "date": "2026-09-02", "af_purchase_users": 1}]
        value = self.evaluate(coverage, rows,
            "sumDailyByPeriod(rows,periods,r=>num(r.af_purchase_users),eventCoverage(rows,'af_purchase'))")
        self.assertEqual(value["values"]["2026-09-01"], 1)
        self.assertEqual(value["measuredDays"]["2026-09-01"], 4)

    def test_registration_cost_keeps_spend_on_sparse_measured_window_edges(self):
        coverage = {"ios": {"af_complete_registration": {"windows": [["2026-09-01", "2026-09-07"]]}}}
        rows = [{"platform": "ios", "date": day, "spend_eur": 10,
                 "af_complete_registration_users": users} for day, users in
                [("2026-09-01", None), ("2026-09-02", 2), ("2026-09-07", None), ("2026-09-08", None)]]
        value = self.evaluate(coverage, rows,
                             "registrationCoveredRows(rows).reduce((sum,row)=>sum+row.spend_eur,0)")
        self.assertEqual(value, 30)
