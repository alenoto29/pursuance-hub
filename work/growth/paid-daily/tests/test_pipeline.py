"""Unit tests for the rules that must never silently break.

Run from the project root: python3 -m pytest tests/
"""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

import paid_daily as pd

FIXTURES = Path(__file__).parent / "fixtures"


class BalancedHTMLParser(HTMLParser):
    """Minimal balance check for the generated standalone shell."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
            "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            raise AssertionError(f"unexpected closing tag </{tag}>")
        self.stack.pop()


class PrimitiveTests(unittest.TestCase):
    def test_zero_denominator_is_not_zero(self):
        self.assertIsNone(pd.safe_div(10.0, 0))
        self.assertIsNone(pd.safe_div(10.0, None))
        self.assertIsNone(pd.safe_div(None, 5))
        self.assertEqual(pd.safe_div(10.0, 4), 2.5)

    def test_missing_number_is_none_not_zero(self):
        self.assertIsNone(pd.num("N/A"))
        self.assertIsNone(pd.num(" -- "))
        self.assertIsNone(pd.num(""))
        self.assertEqual(pd.num("€20.08"), 20.08)
        self.assertEqual(pd.num("1,534"), 1534.0)
        self.assertEqual(pd.num0(""), 0.0)

    def test_invalid_number_raises(self):
        with self.assertRaises(pd.InputError):
            pd.num("twelve euros")

    def test_date_formats(self):
        self.assertEqual(pd.parse_date("Jul 19, 2026"), "2026-07-19")
        self.assertEqual(pd.parse_date('"Mon, Jul 27, 2026"'), "2026-07-27")
        self.assertEqual(pd.parse_date("2026-07-22 14:06:43"), "2026-07-22")

    def test_media_source_is_not_falsified(self):
        self.assertEqual(pd.channel_display("seo"), ("Organic", False))
        self.assertEqual(pd.channel_display(""), ("Organic", False))
        self.assertEqual(pd.channel_display("Apple Search Ads"), ("Apple Ads", True))
        self.assertEqual(pd.channel_display("googleadwords_int"), ("Google App Campaigns", True))
        self.assertEqual(pd.channel_display("user_referral"), ("user_referral", False))

    def test_campaign_alias_folds_id_and_name(self):
        aliases = {"EDL - Search Results": "2143765178", "edl - search results": "2143765178"}
        self.assertEqual(pd.campaign_key(None, "EDL - Search Results", aliases), "2143765178")
        self.assertEqual(pd.campaign_key("2143765178", None, aliases), "2143765178")
        self.assertEqual(pd.campaign_key(None, None, aliases), pd.NO_CAMPAIGN)

    def test_catalogue_mismatch_preserves_revenue(self):
        catalogue = {"4.99": 1, "19.99": 5}
        self.assertEqual(pd.catalogue_credits(19.99, catalogue), (5, False))
        credits, mismatch = pd.catalogue_credits(9.99, catalogue)
        self.assertIsNone(credits)
        self.assertTrue(mismatch)

    def test_privacy_scan_blocks_identifiers_and_emails(self):
        with self.assertRaises(pd.InputError):
            pd.privacy_scan("column AppsFlyer ID", "test")
        with self.assertRaises(pd.InputError):
            pd.privacy_scan("contact thomas.a@bloom-immo.com", "test")
        pd.privacy_scan("Apple Ads spend EUR 10.73 @media screen", "test")


def prepare_config(name="config.local.json", **overrides):
    """Fixture manifest with absolute paths, written next to the fixtures."""
    pd.TMP = FIXTURES / ".tmp"  # never clobber the real run's checkpoints
    config = json.loads((FIXTURES / "config.json").read_text())
    for entry in [config["sources"]["apple_daily"], config["sources"]["af_partners_period"]]:
        entry["path"] = str(FIXTURES / entry["path"])
    for entry in config["sources"]["af_daily_installs"] + config["sources"]["af_raw_events"]:
        entry["path"] = str(FIXTURES / entry["path"])
    config["sources"]["google_daily"]["paths"] = [str(FIXTURES / p) for p in config["sources"]["google_daily"]["paths"]]
    config.update(overrides)
    path = FIXTURES / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config))
    return str(path)


class PipelineTests(unittest.TestCase):
    """End-to-end run on tiny fixtures, asserting the join and the flags."""

    @classmethod
    def setUpClass(cls):
        cls.config_path = prepare_config()
        pd.stage_ingest(cls.config_path)
        pd.stage_normalize(cls.config_path)
        cls.result = pd.stage_analyze(cls.config_path)

    def row(self, date, platform, channel):
        return next(r for r in self.result["daily_rows"]
                    if r["date"] == date and r["platform"] == platform and r["channel_display"] == channel)

    def test_cost_and_attribution_join_on_single_campaign(self):
        row = self.row("2026-07-22", "ios", "Apple Ads")
        self.assertEqual(row["campaign_key"], "2143765178")
        self.assertEqual(row["spend_eur"], 1.51)
        self.assertEqual(row["installs_af"], 5)
        self.assertIn("campaign_inferred_single", row["flags"])

    def test_cost_without_attribution_is_flagged_not_dropped(self):
        row = self.row("2026-07-23", "ios", "Apple Ads")
        self.assertEqual(row["spend_eur"], 1.32)
        self.assertIsNone(row["installs_af"])
        self.assertIsNone(row["cpi_attributed_eur"])
        self.assertIn("cost_without_attribution", row["flags"])
        # the platform still counted 2 installs that day, so CPI is measurable from the native side
        self.assertEqual(row["installs"], 2)
        self.assertEqual(row["cpi_eur"], 0.66)

    def test_paid_metrics_use_the_platform_export(self):
        row = self.row("2026-07-22", "ios", "Apple Ads")
        self.assertEqual(row["installs_native"], 6)
        self.assertEqual(row["installs_af"], 5)
        self.assertEqual(row["installs"], 6)
        self.assertEqual(row["installs_source"], "native")
        self.assertEqual(row["cpi_eur"], round(1.51 / 6, 4))
        self.assertEqual(row["cpi_attributed_eur"], round(1.51 / 5, 4))

    def test_organic_installs_stay_attributed(self):
        row = self.row("2026-07-22", "ios", "Organic")
        self.assertEqual(row["installs_source"], "appsflyer")
        self.assertEqual(row["installs"], row["installs_af"])

    def test_non_paid_row_has_no_cost_and_no_cost_metrics(self):
        row = self.row("2026-07-22", "ios", "Organic")
        self.assertIsNone(row["spend_eur"])
        self.assertIsNone(row["cpi_eur"])
        self.assertIsNone(row["roas_daily_activity"])
        self.assertEqual(row["media_source_raw"], "organic")

    def test_install_gap_flag_respects_threshold(self):
        row = self.row("2026-07-21", "ios", "Apple Ads")
        self.assertEqual(row["install_gap_pct"], 0.6667)
        self.assertIn("install_gap_high", row["flags"])
        self.assertNotIn("install_gap_high", self.row("2026-07-22", "ios", "Apple Ads")["flags"])

    def test_event_count_and_unique_users_diverge(self):
        row = self.row("2026-07-22", "ios", "Organic")
        self.assertEqual(row["credit_used_events"], 3)
        self.assertEqual(row["credit_used_users"], 1)

    def test_off_catalogue_price_keeps_revenue_and_flags(self):
        row = self.row("2026-07-22", "ios", "Organic")
        self.assertEqual(row["revenue_eur"], 14.98)
        self.assertEqual(row["purchased_credits"], 1)
        self.assertIn("catalogue_mismatch", row["flags"])

    def test_duplicate_events_counted_once(self):
        self.assertEqual(self.result["counters"].get("duplicate_events"), 1)

    def test_out_of_scope_rows_excluded_and_counted(self):
        self.assertEqual(self.result["counters"].get("raw_events_out_of_scope"), 1)

    def test_account_level_google_cost_is_flagged(self):
        row = self.row("2026-07-27", "unknown", "Google App Campaigns")
        self.assertIn("cost_grain_account_level", row["flags"])
        self.assertIn("platform_ambiguous", row["flags"])

    def test_period_table_merges_campaign_variants(self):
        apple = next(r for r in self.result["period_rows"] if r["channel_display"] == "Apple Ads")
        self.assertEqual(apple["campaign_variants"], ["2143765178", "EDL - Search Results"])
        self.assertIn("campaign_alias_merged", apple["flags"])
        self.assertEqual(apple["credit_used_events"], 18)
        self.assertEqual(apple["credit_used_users"], 6)
        self.assertEqual(apple["cost_per_credit_used_eur"], round(apple["native_spend_eur"] / 18, 4))

    def test_appsflyer_cost_divergence_is_flagged(self):
        apple = next(r for r in self.result["period_rows"] if r["channel_display"] == "Apple Ads")
        self.assertIn("appsflyer_cost_differs_from_native", apple["flags"])

    def test_rerun_is_deterministic(self):
        again = pd.stage_analyze(self.config_path)
        self.assertEqual(again["daily_rows"], self.result["daily_rows"])

    def test_render_passes_privacy_scan(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        pd.privacy_scan(rendered, "dashboard")
        self.assertIn("roas_daily_activity", rendered)

    def test_dashboard_exposes_period_calendar_and_monitoring_controls(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("data-grain='day'", rendered)
        self.assertIn("data-grain='week'", rendered)
        self.assertIn("data-grain='month'", rendered)
        self.assertIn("id='date-from' type='date'", rendered)
        self.assertIn("id='date-to' type='date'", rendered)
        self.assertIn("Spend, revenue &amp; ROI", rendered)
        self.assertIn("Organic revenue", rendered)
        self.assertIn('label: "ROI"', rendered)
        self.assertIn("paidRows, [...paidRows, ...organicRows]", rendered)
        self.assertIn("AppsFlyer attribution coverage", rendered)
        self.assertIn("Native and AppsFlyer paid installs are daily bars", rendered)
        self.assertIn("a missing event row is an explicit zero", rendered)
        self.assertIn("(daily[date] ?? 0)", rendered)
        self.assertIn("Cost per inventory", rendered)
        self.assertIn("active paid-source cost", rendered)

    def test_dashboard_applies_edl_feedback_contract(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("<title>App EDL performances</title>", rendered)
        self.assertIn("<h1>App EDL performances</h1>", rendered)
        self.assertIn("Installs and in-app events come from AppsFlyer", rendered)
        self.assertIn("id='source-filters'", rendered)
        self.assertNotIn("user_referral", rendered)
        self.assertIn("Paid CPI", rendered)
        self.assertNotIn("Blended CPI", rendered)
        self.assertIn("FORMAT_ROI_UNIT", rendered)
        self.assertIn("chart-funnel-drop", rendered)
        self.assertIn("Performance by media source", rendered)
        self.assertIn("summary-table-host", rendered)
        self.assertIn("spend && revenue !== null", rendered)

    def test_partners_daily_events_sit_on_activity_dates(self):
        rows = [{
            "date": "2026-07-28", "platform": "ios", "media_source_raw": "Apple Search Ads",
            "channel": "Apple Ads", "is_paid": True, "campaign_raw": "EDL - Search Results",
            "campaign_key": "edl - search results", "impressions": None, "clicks": None,
            "installs_af": 9, "revenue_eur": 4.99, "purchased_credits": 1, "catalogue_mismatch": False,
            "af_complete_registration_users": 5, "af_complete_registration_events": 5,
            "credit_used_users": 3, "credit_used_events": 15,
            "af_purchase_users": None, "af_purchase_events": None,
        }]
        events, revenue = [], []
        for row in rows:
            for event in pd.EVENTS:
                if row[f"{event}_users"] is None:
                    continue
                events.append({"event": event, "users": row[f"{event}_users"], "basis": "activity_date"})
            revenue.append({"revenue_eur": row["revenue_eur"], "source": "partners_daily"})
        self.assertEqual({e["basis"] for e in events}, {"activity_date"})
        # a platform whose export carries no af_purchase columns yields no row at all,
        # rather than a zero that would read as "nobody purchased"
        self.assertNotIn("af_purchase", {e["event"] for e in events})
        self.assertEqual(revenue[0]["revenue_eur"], 4.99)

    def test_days_before_appsflyer_start_are_not_available_not_zero(self):
        cutoff = "2026-07-23"
        config_path = prepare_config(".tmp/config.afstart.json", appsflyer_start=cutoff)
        pd.stage_ingest(config_path)
        pd.stage_normalize(config_path)
        result = pd.stage_analyze(config_path)

        early = [r for r in result["daily_rows"] if r["date"] < cutoff]
        self.assertTrue(early, "fixture must cover days before the AppsFlyer start")
        for row in early:
            self.assertIn("before_appsflyer_start", row["flags"])
            self.assertIsNone(row["installs_af"], f"{row['date']}: absence of measurement, not zero")
            for event in pd.EVENTS:
                self.assertIsNone(row[f"{event}_users"])
                self.assertIsNone(row[f"{event}_events"])
        # native spend keeps flowing: Apple measured those days even if AppsFlyer did not
        self.assertTrue(any(r["spend_eur"] is not None for r in early))
        for row in (r for r in result["daily_rows"] if r["date"] >= cutoff):
            self.assertNotIn("before_appsflyer_start", row["flags"])

    def test_dashboard_badge_carries_run_date_and_date_end(self):
        config = json.loads(Path(self.config_path).read_text())
        rendered = pd.build_dashboard(self.result, config)
        self.assertIn(
            f"<p class='updated'>Last updated: {pd._long_date(self.result['run_date'])}"
            f" · Data through: {pd._long_date(config.get('date_end'))}</p>",
            rendered,
        )
        self.assertIn(".updated{", rendered)
        self.assertNotIn(f"Run {self.result['run_date']}", rendered)

    def test_dashboard_uses_separate_stable_colour_palettes(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        for token in (
            "--source-apple", "--source-google", "--source-organic",
            "--event-install", "--event-registration", "--event-inventory",
            "--event-purchase", "--mixed",
        ):
            self.assertIn(token, rendered)
        self.assertIn('"Apple Ads": "var(--source-apple)"', rendered)
        self.assertIn('install: "var(--event-install)"', rendered)
        self.assertIn('color: "var(--mixed)"', rendered)

    def test_dashboard_funnel_uses_appsflyer_installs_and_unique_inventory_users(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("(row) => num(row.installs_af)", rendered)
        self.assertIn('userValue(row, "credit_used")', rendered)
        self.assertIn("installToInventoryDrop", rendered)
        self.assertIn("1 - inventory / installs", rendered)
        self.assertIn('drawPanel(\n      "chart-events"', rendered)
        self.assertIn('"grouped"', rendered)

    def test_feedback_does_not_delete_referral_from_analytical_rows(self):
        data = {
            "daily_rows": [
                {
                    "date": "2026-07-21",
                    "platform": "ios",
                    "channel_display": "user_referral",
                    "availability": "available",
                },
                {
                    "date": "2026-07-21",
                    "platform": "ios",
                    "channel_display": "Organic",
                    "availability": "available",
                },
            ],
            "run_date": "2026-07-29",
        }
        rendered = pd.build_dashboard(data, {"date_end": "2026-07-28"})
        self.assertNotIn("user_referral", rendered)
        self.assertEqual(data["daily_rows"][0]["channel_display"], "user_referral")

    def test_empty_dashboard_is_a_valid_private_aggregate_shell(self):
        rendered = pd.build_dashboard(
            {"daily_rows": [], "run_date": "2026-07-29"},
            {"date_end": "2026-07-28"},
        )
        pd.privacy_scan(rendered, "empty dashboard")
        self.assertTrue(rendered.startswith("<!doctype html>"))
        self.assertIn("window.__PAID_DAILY__", rendered)
        self.assertIn('"daily_rows": []', rendered)

    def test_dashboard_html_tags_are_balanced(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        parser = BalancedHTMLParser()
        parser.feed(rendered)
        parser.close()
        self.assertEqual(parser.stack, [])


if __name__ == "__main__":
    unittest.main()


class ManualSourceTests(unittest.TestCase):
    """The hand-entered sources carry their provenance and their date basis."""

    def setUp(self):
        pd.TMP = FIXTURES / ".tmp"
        self.tmp = FIXTURES / ".tmp"
        self.tmp.mkdir(parents=True, exist_ok=True)

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_manual_cost_keeps_blank_columns_missing(self):
        path = self.write("cost.csv", "date,channel,platform,campaign_id,campaign_name,spend_eur,impressions,clicks,installs_native\n"
                                      "2026-07-27,Apple Ads,ios,2143765178,EDL,1.32,,,\n")
        row = pd.parse_manual_cost(path)[0]
        self.assertEqual(row["spend"], 1.32)
        self.assertIsNone(row["impressions"])
        self.assertIsNone(row["installs_native"])
        self.assertTrue(row["manual"])

    def test_manual_events_carry_the_attribution_basis(self):
        path = self.write("events.csv", "date,media_source,event,unique_users\n"
                                        "2026-07-28,Apple Search Ads,credit_used,3\n")
        row = pd.parse_manual_events(path)[0]
        self.assertEqual(row["basis"], "attribution_date")
        self.assertEqual(row["users"], 3)

    def test_manual_events_reject_an_unknown_event(self):
        path = self.write("bad.csv", "date,media_source,event,unique_users\n2026-07-28,Organic,af_login,1\n")
        with self.assertRaises(pd.InputError):
            pd.parse_manual_events(path)


class DateEndTests(unittest.TestCase):
    def test_rows_after_date_end_are_dropped(self):
        path = prepare_config("config.cut.json", date_end="2026-07-22")
        pd.stage_ingest(path)
        pd.stage_normalize(path)
        result = pd.stage_analyze(path)
        self.assertTrue(all(row["date"] <= "2026-07-22" for row in result["daily_rows"]))
        self.assertTrue(any(row["date"] == "2026-07-22" for row in result["daily_rows"]))
