"""Bounded cohort reports: independent CSV fixtures and an optional live BQ check.

Run from paid-daily: python3 -m pytest tests/test_cohort_report.py -v
The live check copies the operational manifest in memory and renders no files.
"""
import copy
import csv
import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

import cohort_report as cr
import paid_daily as pd


def user(uid, created="2026-09-01 00:00:00", **changes):
    return {"id": uid, "email": f"{uid}@example.invalid", "created_at": created,
            "updated_at": created, "deleted_at": "", "unlimited": "false",
            "role": "agency", "processingDate": "2026-10-06 07:00:00", **changes}


def inventory(iid, owner, signed="2026-09-02 00:00:00", **changes):
    return {"id": iid, "owner_id": owner, "status": "finalized", "deleted": "false",
            "created_at": "2026-09-01 00:00:00", "updated_at": signed,
            "processingDate": "2026-10-06 07:00:00", **changes}


def daily(day, **changes):
    return {"date": day, "channel_display": "Apple Ads", "platform": "ios",
            "media_source_raw": "Apple Search Ads", "is_paid": True,
            "installs": 10, "installs_native": 10, "installs_af": 3,
            "installs_source": "native", "af_complete_registration_users": 2,
            "credit_used_users": None, "af_purchase_users": None,
            "revenue_eur": None, "purchased_credits": None, **changes}


def report_payload(pages):
    payloads = [json.loads(re.search(r'<script id="report-data" type="application/json">(.*?)</script>',
                                    content, re.S).group(1)) for content in pages.values()]
    assert payloads[0] == payloads[1]
    return payloads[0]


class BalancedHTML(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
            "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        assert self.stack and self.stack.pop() == tag, f"unbalanced {tag}"


class CohortReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.config = {"date_end": "2026-10-04", "run_date": "2026-10-06", "sources": {}}

    def build(self, users=(), inventories=(), data=None):
        for key, fields, rows in (("product_users", cr.USER_FIELDS, users),
                                  ("product_inventories", cr.INVENTORY_FIELDS, inventories)):
            path = self.root / f"{key}.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fields)
                writer.writeheader()
                writer.writerows(rows)
            self.config["sources"][key] = {"path": str(path)}
        before = {path.name for path in self.root.iterdir()}
        pages = cr.build_reports(data or {"run_date": "2026-10-06", "daily_rows": []}, self.config)
        self.assertEqual({path.name for path in self.root.iterdir()}, before)
        self.assertEqual(set(pages), {"cohort.html", "funnel-by-source.html"})
        return report_payload(pages), pages

    def test_dedup_historical_signatures_and_owner_first_signature(self):
        first = inventory("private-inventory-one", "private-owner-one")
        rows = [first, first.copy(),
                inventory("private-inventory-one", "private-owner-one", "2026-10-06", deleted="true"),
                inventory("private-inventory-two", "private-owner-one", "2026-09-03"),
                inventory("private-signing", "private-owner-one", status="signing")]
        users = [user("private-owner-one"), user("private-owner-one", updated_at="2026-10-06",
                                                     deleted_at="2026-10-06")]
        payload, pages = self.build(users, rows)
        bq = payload["bq"]
        self.assertEqual(bq["product_wide"]["inventories_created"], 3)
        self.assertEqual(bq["product_wide"]["inventories_signed"], 2)
        self.assertEqual(bq["product_wide"]["first_time_signed_users"], 1)
        self.assertEqual(bq["eligible_population"]["registrations"], 1)
        self.assertEqual(bq["eligible_population"]["delay_days_signers"]["p50"], 1)
        for content in pages.values():
            for secret in ("private-owner-one", "private-inventory-one", "private-inventory-two",
                           "private-signing", "private-owner-one@example.invalid", str(self.root)):
                self.assertNotIn(secret, content)
            pd.privacy_scan(content, "cohort test")
        # Shuffling snapshots must not change first-event selection or state.
        again, _ = self.build(list(reversed(users)), list(reversed(rows)))
        # Byte-level provenance changes when CSV row order changes; metrics do not.
        for report in (payload, again):
            for source in report["bq"]["sources"].values():
                source.pop("sha256", None)
                source.pop("modified", None)
        self.assertEqual(payload, again)

    def test_cutoff_is_inclusive_source_local_date_without_timezone_conversion(self):
        payload, _ = self.build([
            user("before", "2026-10-04T23:30:00-07:00"),
            user("at", "2026-10-05T00:00:00+14:00"),
        ], [inventory("included", "before", "2026-10-04T23:59:59-07:00"),
            inventory("at-cutoff", "before", "2026-10-05T00:00:00+14:00"),
            inventory("after", "at", "2026-10-06 12:00:00")])
        self.assertEqual(payload["cutoff_exclusive"], "2026-10-05T00:00:00")
        bq = payload["bq"]
        self.assertEqual(bq["product_wide"]["registered_users_by_cutoff"], 1)
        self.assertEqual(bq["product_wide"]["inventories_signed"], 1)
        self.assertEqual(bq["product_wide"]["first_signatures_after_cutoff_excluded"], 2)
        self.assertEqual(bq["account_exclusions"], {"registration_after_cutoff": 1})
        self.assertEqual(bq["eligible_population"]["signers"], 1)

    @patch.object(cr, "TEST_EMAIL_SHA256",
                  frozenset({"0288337e76add99b0d07d94d6a919c8a088712e13934670b0cc90ef52714c323"}))
    def test_exclusion_bridges_are_exhaustive_mutually_exclusive_and_product_wide(self):
        users = [user("eligible"), user("internal", email="staff@papernest.com", unlimited="true"),
                 user("unlimited", unlimited="true"), user("domain", email="test@poddany.fr"),
                 user("named", email="named@example.test"), user("mock-user-1"),
                 user("deleted", deleted_at="2026-10-03", updated_at="2026-10-03"),
                 user("future", "2026-10-05"), user("substring", email="valid@notpapernest.com"),
                 user("negative", "2026-09-10")]
        rows = [inventory(f"private-{row['id']}", row["id"]) for row in users]
        rows += [inventory("private-orphan", "missing-owner")]
        payload, _ = self.build(users, rows)
        bq = payload["bq"]
        self.assertEqual(bq["account_exclusions"], {
            "internal": 1, "unlimited": 1, "test_domain": 1, "test_account": 1,
            "mock_account": 1, "deleted_by_cutoff": 1, "registration_after_cutoff": 1})
        self.assertEqual(bq["eligible_population"]["registrations"], 3)
        self.assertEqual(bq["eligible_population"]["signers"], 2)
        self.assertEqual(bq["negative_lag_owners"], 1)
        self.assertEqual(sum(bq["account_exclusions"].values()) + 3, 10)
        self.assertEqual(bq["product_wide"]["registered_users_by_cutoff"], 9)
        for key, total in (("signed_inventory_reconciliation", "inventories_signed"),
                           ("signed_owner_reconciliation", "first_time_signed_users")):
            self.assertEqual(sum(bq[key].values()), bq["product_wide"][total])
            self.assertEqual(bq[key]["eligible"], 3)
            self.assertEqual(bq[key]["owner_not_in_users"], 1)

    def test_historical_metadata_and_latest_fallback_are_counted_separately(self):
        payload, _ = self.build([
            user("historic", role="agency"),
            user("historic", updated_at="2026-10-06", role="landlord", unlimited="true"),
            user("fallback", updated_at="2026-10-06", role="landlord", deleted_at="2026-10-06"),
            user("fallback-excluded", updated_at="2026-10-06", unlimited="true"),
        ])
        bq = payload["bq"]
        self.assertEqual(bq["user_state_provenance"], {
            "state_at_cutoff": 1, "eligible_state_at_cutoff": 1,
            "latest_metadata_after_cutoff": 2, "eligible_latest_metadata_after_cutoff": 1})
        self.assertEqual({row["role"]: row["registrations"] for row in bq["roles"]},
                         {"agency": 1, "landlord": 1})
        self.assertEqual(bq["account_exclusions"], {"unlimited": 1})

    def test_observed_delays_and_mature_d7_d30_use_only_mature_numerators(self):
        payload, _ = self.build([
            user("fast"), user("slow"), user("non-signer", "2026-09-04"),
            user("d7-boundary", "2026-09-28"), user("young", "2026-10-03 12:00:00"),
        ], [inventory("fast-inv", "fast"), inventory("slow-inv", "slow", "2026-09-11"),
            inventory("young-inv", "young", "2026-10-04 12:00:00")])
        stats = payload["bq"]["eligible_population"]
        self.assertEqual(stats["observed_rate"], 3 / 5)
        self.assertEqual(stats["censored_non_signers"], 2)
        self.assertEqual(stats["d7"], {"mature_registrations": 4, "signers_within_window": 1,
                                      "immature_registrations": 1, "rate": 1 / 4})
        self.assertEqual(stats["d30"], {"mature_registrations": 3, "signers_within_window": 2,
                                       "immature_registrations": 2, "rate": 2 / 3})
        self.assertEqual(stats["delay_days_signers"], {"mean": 4, "p50": 1, "p75": 5.5, "p90": 8.2})

    def test_global_source_totals_match_dashboard_rows_without_adding_af(self):
        rows = [daily("2026-10-03"), daily("2026-10-04"),
                daily("2026-10-04", installs=None, installs_native=None, installs_af=5,
                      installs_source="native_total_elsewhere", af_complete_registration_users=1),
                daily("2026-10-03", channel_display="Organic", media_source_raw="organic", is_paid=False,
                      installs=4, installs_native=None, installs_af=4, installs_source="appsflyer"),
                daily("2026-10-03", channel_display="user_referral", media_source_raw="user_referral", installs=900),
                daily("2026-10-03", media_source_raw="internal", installs=900),
                daily("2026-10-03", media_source_raw="1", installs=900),
                daily("2026-10-05", installs=900)]
        data = {"daily_rows": rows, "run_date": "2026-10-06"}
        original = copy.deepcopy(data)
        payload, pages = self.build(data=data)
        self.assertEqual(data, original)
        funnel = payload["funnel"]
        total = funnel["total"]["metrics"]
        self.assertEqual(total["installs"]["value"], 24)
        self.assertEqual(total["installs_native"]["value"], 20)
        self.assertEqual(total["installs_af"]["value"], 15)
        self.assertEqual(total["af_complete_registration_users"]["value"], 7)
        apple = next(row for row in funnel["sources"] if row["channel"] == "Apple Ads")
        self.assertEqual(apple["metrics"]["installs"]["status"], "complete")
        for field in cr.FUNNEL_FIELDS:
            values = [source["metrics"][field]["value"] for source in funnel["sources"]
                      if source["metrics"][field]["value"] is not None]
            self.assertEqual(total[field]["value"], sum(values) if values else None)
        self.assertIn("Totale globale / tutte", pages["funnel-by-source.html"])

    def test_unknown_partial_purchase_revenue_and_credits_do_not_become_zero(self):
        data = {"daily_rows": [daily("2026-10-03", af_purchase_users=0, revenue_eur=0, purchased_credits=0),
                               daily("2026-10-04", af_purchase_users=2, revenue_eur=9.99)],
                "metric_coverage": {"ios": {"af_purchase": {"windows": [["2026-10-03", "2026-10-04"]]},
                                            "revenue_eur": {"windows": [["2026-10-03", "2026-10-04"]]}}}}
        payload, pages = self.build(data=data)
        metrics = payload["funnel"]["total"]["metrics"]
        self.assertEqual(metrics["af_purchase_users"]["value"], 2)
        self.assertEqual(metrics["af_purchase_users"]["status"], "complete")
        self.assertEqual(metrics["revenue_eur"]["value"], 9.99)
        self.assertEqual(metrics["purchased_credits"]["value"], 0)
        self.assertEqual(metrics["purchased_credits"]["status"], "partial")
        self.assertEqual(metrics["purchased_credits"]["unknown_rows"], 1)
        self.assertIsNone(metrics["credit_used_users"]["value"])
        self.assertEqual(metrics["credit_used_users"]["status"], "not_available")
        self.assertIn("0 · parziale", pages["funnel-by-source.html"])
        unknown, _ = self.build(data={"daily_rows": [daily("2026-10-04")]})
        for field in ("af_purchase_users", "revenue_eur", "purchased_credits"):
            self.assertIsNone(unknown["funnel"]["total"]["metrics"][field]["value"])

    def test_coverage_gaps_and_total_platform_day_denominator_are_explicit(self):
        rows = [daily(day, platform=platform,
                      af_purchase_users=0 if platform == "ios" and day != "2026-10-02" else None)
                for platform in ("ios", "android") for day in ("2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04")]
        data = {"daily_rows": rows, "metric_coverage": {
            "ios": {"af_purchase": {"windows": [["2026-10-01", "2026-10-01"],
                                                 ["2026-10-03", "2026-10-04"]], "basis": "declared"}},
            "android": {"af_purchase": {"windows": [], "basis": "declared"}}}}
        payload, _ = self.build(data=data)
        funnel = payload["funnel"]
        self.assertEqual(funnel["calendar_days"], 4)
        metric = funnel["total"]["metrics"]["af_purchase_users"]
        self.assertEqual(metric["value"], 0)
        self.assertEqual(metric["status"], "partial")
        self.assertEqual(metric["windows"], [["2026-10-01", "2026-10-01"], ["2026-10-03", "2026-10-04"]])
        self.assertEqual(metric["days_in_windows"], 3)
        self.assertEqual(metric["expected_measurement_days"], 8)
        self.assertEqual(metric["measurement_days_in_windows"], 3)
        self.assertEqual(metric["measurement_days_with_values"], 3)
        self.assertEqual(metric["unknown_rows"], 5)
        android = next(source for source in funnel["sources"] if source["platform"] == "android")
        self.assertEqual(android["metrics"]["af_purchase_users"]["status"], "not_available")

    def test_all_daily_values_are_preserved_even_if_coverage_metadata_disagrees(self):
        payload, _ = self.build(data={"daily_rows": [daily("2026-10-04", af_purchase_users=2)],
                                     "metric_coverage": {"ios": {"af_purchase": {"windows": []}}}})
        metric = payload["funnel"]["total"]["metrics"]["af_purchase_users"]
        self.assertEqual(metric["value"], 2)
        self.assertEqual(metric["status"], "partial")
        self.assertEqual(metric["measurement_days_in_windows"], 0)

    def test_missing_values_in_one_campaign_cannot_be_hidden_by_another(self):
        payload, _ = self.build(data={"daily_rows": [daily("2026-10-04", af_purchase_users=0),
                                                   daily("2026-10-04")]})
        metric = payload["funnel"]["total"]["metrics"]["af_purchase_users"]
        self.assertEqual(metric["value"], 0)
        self.assertEqual(metric["status"], "partial")
        self.assertEqual(metric["unknown_rows"], 1)

    def test_source_gaps_cannot_be_hidden_by_complementary_source_days(self):
        payload, _ = self.build(data={"daily_rows": [daily("2026-10-03", af_purchase_users=1),
            daily("2026-10-04", channel_display="Organic", media_source_raw="organic",
                  is_paid=False, af_purchase_users=1)]})
        metric = payload["funnel"]["total"]["metrics"]["af_purchase_users"]
        self.assertEqual(metric["value"], 2)
        self.assertEqual(metric["measurement_days_with_values"], 2)
        self.assertEqual(metric["status"], "partial")

    def test_real_partners_schema_without_users_or_revenue_is_not_fake_zero(self):
        path = self.root / "partners.csv"
        path.write_text("Date,Media Source (pid),Campaign (c),Installs,af_purchase (Event counter)\n"
                        "2026-10-03,organic,None,4,2\n"
                        "2026-10-04,organic,None,3,0\n", encoding="utf-8")
        partners = pd.parse_af_partners_daily(path, "android", {}, {"4.99": 1, "19.99": 5})
        rows = [daily(row["date"], **{key: value for key, value in row.items() if key != "date"},
                      channel_display=row["channel"], installs=row["installs_af"], installs_native=None,
                      installs_source="appsflyer") for row in partners]
        payload, _ = self.build(data={"daily_rows": rows, "metric_coverage": {
            "android": pd.partners_metric_coverage(path)}})
        metrics = payload["funnel"]["total"]["metrics"]
        # Event-counter coverage does not prove purchase *users* were measured.
        self.assertEqual(metrics["af_purchase_users"]["days_in_windows"], 2)
        self.assertEqual(metrics["af_purchase_users"]["status"], "not_available")
        self.assertIsNone(metrics["af_purchase_users"]["value"])
        self.assertIsNone(metrics["revenue_eur"]["value"])
        self.assertEqual(metrics["purchased_credits"]["value"], 0)
        self.assertEqual(metrics["purchased_credits"]["status"], "partial")

    def test_empty_inputs_have_no_fake_cohort_rates_or_activity_zeros(self):
        payload, pages = self.build()
        eligible = payload["bq"]["eligible_population"]
        self.assertIsNone(eligible["observed_rate"])
        self.assertIsNone(eligible["d7"]["rate"])
        self.assertIsNone(eligible["d30"]["rate"])
        self.assertIsNone(eligible["delay_days_signers"]["p50"])
        for metric in payload["funnel"]["total"]["metrics"].values():
            self.assertIsNone(metric["value"])
            self.assertEqual(metric["status"], "not_available")
        for content in pages.values():
            self.assertIn("senza una chiave utente → attribution", content)
            self.assertIn("non coorti", content)
            self.assertNotIn("Kaplan", content)
            self.assertNotIn("censoring-corrected", content)

    def test_html_is_balanced_escaped_and_uses_matching_responsive_styles(self):
        payload, pages = self.build([user("private", role="</script><b>agency</b>")])
        self.assertEqual(payload["bq"]["roles"][0]["role"], "</script><b>agency</b>")
        for content in pages.values():
            parser = BalancedHTML()
            parser.feed(content)
            self.assertEqual(parser.stack, [])
            self.assertNotIn("</script><b>", content)
            self.assertIn("&lt;/script&gt;&lt;b&gt;agency&lt;/b&gt;", content)
            self.assertIn('<main class="page">', content)
            self.assertIn(".page{width:min(100% - 32px,980px)", content)
            self.assertIn(".scroll{overflow-x:auto", content)
            self.assertIn("@media (max-width:640px)", content)

    def test_privacy_scan_runs_with_each_filename_and_blocks_personal_role(self):
        with patch.object(pd, "privacy_scan", wraps=pd.privacy_scan) as scan:
            _, pages = self.build()
        self.assertEqual(scan.call_args_list, [unittest.mock.call(content, filename)
                                              for filename, content in pages.items()])
        with self.assertRaisesRegex(pd.InputError, "privacy scan blocked cohort.html"):
            self.build([user("private", role="person@example.invalid")])

    def test_ambiguous_or_missing_finalized_owner_is_rejected(self):
        for rows in ([inventory("inv", "one"), inventory("inv", "two")],
                     [inventory("inv", "")]):
            with self.subTest(rows=len(rows)), self.assertRaisesRegex(pd.InputError, "one owner"):
                self.build(inventories=rows)

    def test_malformed_timestamp_is_rejected_without_echoing_pii(self):
        with self.assertRaisesRegex(pd.InputError, "^invalid BQ created_at$"):
            self.build([user("private", created="person@example.invalid")])


LIVE_USERS = Path.home() / "Downloads/job_KrGX9RaSMxPt8Mzk47KNYHJV3JIo.csv"
LIVE_INVENTORIES = Path.home() / "Downloads/job_TRpyrgB3rAoE-BEVwFqigAeW6w64.csv"
MANIFEST = Path(__file__).resolve().parents[1] / ".tmp/manifest.local.json"


@unittest.skipUnless(all(path.exists() for path in (LIVE_USERS, LIVE_INVENTORIES, MANIFEST)),
                     "operational manifest and live BQ exports are local-only")
class LiveBQTests(unittest.TestCase):
    def test_real_build_cutoff_reconciles_with_daily_inventory_parser(self):
        config = json.loads(MANIFEST.read_text(encoding="utf-8"))
        original = copy.deepcopy(config)
        config["date_end"] = "2026-10-04"
        config["sources"]["product_users"] = {"path": str(LIVE_USERS)}
        config["sources"]["product_inventories"] = {"path": str(LIVE_INVENTORIES)}
        data = {"run_date": "2026-10-06", "daily_rows": [daily("2026-10-04")]}
        # The public build path must remain in-memory even for operational exports.
        with patch.object(Path, "write_text", side_effect=AssertionError("unexpected output write")), \
                patch.object(pd, "_csv", side_effect=AssertionError("unexpected CSV write")):
            pages = cr.build_reports(data, config)
        bq = report_payload(pages)["bq"]
        daily_product = pd.parse_product_inventories(LIVE_INVENTORIES)
        for field in ("inventories_created", "inventories_signed", "first_time_signed_users"):
            self.assertEqual(bq["product_wide"][field], sum(row[field] for row in daily_product
                                                           if row["date"] <= "2026-10-04"))
        with LIVE_USERS.open(encoding="utf-8-sig", newline="") as handle:
            registrations = {}
            for row in csv.DictReader(handle):
                registrations[row["id"]] = min(row["created_at"][:10],
                                               registrations.get(row["id"], row["created_at"][:10]))
        self.assertEqual(bq["product_wide"]["registered_users_by_cutoff"],
                         sum(day <= "2026-10-04" for day in registrations.values()))
        self.assertEqual(sum(bq["signed_inventory_reconciliation"].values()),
                         bq["product_wide"]["inventories_signed"])
        self.assertEqual(sum(bq["signed_owner_reconciliation"].values()),
                         bq["product_wide"]["first_time_signed_users"])
        self.assertEqual(sum(bq["account_exclusions"].values()) + bq["eligible_population"]["registrations"],
                         len(registrations))
        self.assertEqual(json.loads(MANIFEST.read_text(encoding="utf-8")), original)
        for content in pages.values():
            pd.privacy_scan(content, "live BQ test")
        print("Live BQ cutoff 2026-10-04:", json.dumps({
            "product_wide": bq["product_wide"], "eligible": bq["eligible_population"],
            "exclusions": bq["account_exclusions"], "state_provenance": bq["user_state_provenance"],
            "inventory_bridge": bq["signed_inventory_reconciliation"],
            "owner_bridge": bq["signed_owner_reconciliation"]}, sort_keys=True))
