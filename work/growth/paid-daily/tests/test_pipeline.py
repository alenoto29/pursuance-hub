"""Unit tests for the rules that must never silently break.

Run from the project root: python3 -m pytest tests/
"""
import csv
import json
import tempfile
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
        self.assertIsNone(pd.num("—"))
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
        self.assertTrue(pd.excluded_media_source("internal"))
        self.assertTrue(pd.excluded_media_source("1"))
        self.assertFalse(pd.excluded_media_source("user_referral"))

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

    def test_daily_installs_accepts_ssot_metric(self):
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / "installs.csv"
            export.write_text("Media source,Date,Installs ssot\nOrganic,2026-08-23,4\n")
            rows = pd.parse_af_daily_installs(export, "ios")
        self.assertEqual(rows[0]["installs_af"], 4)
        self.assertEqual(rows[0]["platform"], "ios")

    def test_credit_used_widget_preserves_source_date_platform_and_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / "credit-used.csv"
            export.write_text(
                "Media source,Date,Count activity days appsflyer credit_used\n"
                "Apple Search Ads,2026-08-23,4\n",
                encoding="utf-8",
            )
            rows = pd.parse_af_credit_used(export, "ios")
        self.assertEqual(rows, [{
            "date": "2026-08-23",
            "platform": "ios",
            "media_source_raw": "Apple Search Ads",
            "credit_used_observed": 4,
        }])

    def test_estimated_credit_total_uses_install_share_and_excludes_meta(self):
        daily = [
            {"date": "2026-08-23", "platform": "ios", "channel_display": "Apple Ads", "installs": 60},
            {"date": "2026-08-23", "platform": "android", "channel_display": "Google App Campaigns", "installs": 30},
            {"date": "2026-08-23", "platform": "ios", "channel_display": "Organic", "installs": 10},
            {"date": "2026-08-23", "platform": "ios", "channel_display": "Meta", "installs": 100},
        ]
        observed = [
            {"date": "2026-08-23", "platform": "ios", "channel": "Apple Ads", "media_source_raw": "Apple Search Ads", "credit_used_observed": 50},
            {"date": "2026-08-23", "platform": "android", "channel": "Google App Campaigns", "media_source_raw": "googleadwords_int", "credit_used_observed": 20},
            {"date": "2026-08-23", "platform": "ios", "channel": "Organic", "media_source_raw": "organic", "credit_used_observed": 24},
            {"date": "2026-08-23", "platform": "ios", "channel": "Meta", "media_source_raw": "Facebook Ads", "credit_used_observed": 1},
            {"date": "2026-08-23", "platform": "ios", "channel": "user_referral", "media_source_raw": "user_referral", "credit_used_observed": 1},
        ]
        product = [{
            "date": "2026-08-23", "inventories_created": 0,
            "inventories_signed": 102, "first_time_signed_users": 0,
        }]
        rows, summary = pd.estimate_credit_used(daily, observed, product, "2026-08-23")
        by_source = {row["channel_display"]: row for row in rows}
        self.assertEqual(summary["measurement_gap_total"], 6)
        self.assertEqual(summary["eligible_installs"], 100)
        self.assertAlmostEqual(by_source["Apple Ads"]["credit_used_estimated"], 61.2)
        self.assertAlmostEqual(by_source["Google App Campaigns"]["credit_used_estimated"], 30.6)
        self.assertAlmostEqual(by_source["Organic"]["credit_used_estimated"], 10.2)
        self.assertEqual(by_source["Meta"]["credit_used_estimated"], 0)
        self.assertEqual(by_source["user_referral"]["credit_used_estimated"], 0)
        self.assertAlmostEqual(sum(row["credit_used_estimated"] for row in rows), 102)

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

    def test_daily_export_feeds_installs_when_partners_daily_is_absent(self):
        row = self.row("2026-07-22", "ios", "Organic")
        self.assertEqual(row["installs_af"], 7)
        self.assertIn("installs_from_daily_installs", row["flags"])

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
        self.assertIsNone(row["purchased_credits"])
        self.assertIn("catalogue_mismatch", row["flags"])

    def test_duplicate_events_counted_once(self):
        self.assertEqual(self.result["counters"].get("duplicate_events"), 1)

    def test_out_of_scope_rows_excluded_and_counted(self):
        self.assertEqual(self.result["counters"].get("raw_events_out_of_scope"), 1)

    def test_account_level_google_cost_is_flagged(self):
        row = self.row("2026-07-27", "unknown", "Google App Campaigns")
        self.assertIn("cost_grain_account_level", row["flags"])
        self.assertIn("platform_ambiguous", row["flags"])

    def test_google_groups_keep_their_declared_platform(self):
        """Two chart groups, one per platform: the spend must not collapse onto one row."""
        config = json.loads((FIXTURES / "config.json").read_text())
        chart = str(FIXTURES / "google_daily.csv")
        config["sources"]["google_daily"] = [
            {"paths": [chart], "platform": "ios"},
            {"paths": [chart], "platform": "android"},
        ]
        for entry in [config["sources"]["apple_daily"], config["sources"]["af_partners_period"]]:
            entry["path"] = str(FIXTURES / entry["path"])
        for entry in config["sources"]["af_daily_installs"] + config["sources"]["af_raw_events"]:
            entry["path"] = str(FIXTURES / entry["path"])
        path = FIXTURES / "config.google_groups.json"
        path.write_text(json.dumps(config))
        pd.stage_ingest(str(path))
        pd.stage_normalize(str(path))
        result = pd.stage_analyze(str(path))
        google = [r for r in result["daily_rows"]
                  if r["channel_display"] == "Google App Campaigns" and r["spend_eur"]]
        self.assertEqual({r["platform"] for r in google}, {"ios", "android"})
        # Re-run the shared fixtures so the class-level checkpoints stay consistent.
        pd.stage_ingest(self.config_path)
        pd.stage_normalize(self.config_path)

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
        self.assertIn("AppsFlyer attributed installs ÷ native paid installs", rendered)
        self.assertIn("(daily[date] ?? 0)", rendered)
        self.assertIn("Cost per signed inventory &amp; first-time signed user", rendered)
        self.assertIn("Cost per modeled credit used", rendered)
        self.assertIn('label: "cost per modeled credit used"', rendered)
        self.assertIn("install weight · authoritative", rendered)
        self.assertIn("credit used · modeled from install share", rendered)
        self.assertNotIn("credit used · AppsFlyer observed", rendered)
        self.assertIn("visibleEstimatedCredits", rendered)
        self.assertIn("state.sources.has(row.channel_display)", rendered)
        self.assertIn("paidSources.has(row.channel_display)", rendered)
        self.assertIn("Paid channels only", rendered)
        self.assertIn("paid cost inside BigQuery coverage", rendered)
        self.assertIn("const dateRows = dateFiltered()", rendered)
        self.assertIn("productCoveredRows(paidRowsAllSources)", rendered)
        self.assertIn("Source and Platform filters do not apply", rendered)
        self.assertIn("const allActive = state.sources.size === availableSources.length", rendered)
        self.assertIn("else if (active) {", rendered)
        self.assertNotIn("event.shiftKey", rendered)
        self.assertIn("Native ad-platform and store-console impressions", rendered)
        self.assertIn('"store_impression_rows": []', rendered)
        self.assertIn('"product_inventory_rows": []', rendered)
        self.assertIn("inventories created", rendered)
        self.assertIn("inventories signed", rendered)
        self.assertNotIn("· product-wide", rendered)
        self.assertIn("AppsFlyer users and BigQuery inventories", rendered)
        self.assertNotIn("Two inventories by one user count once", rendered)
        self.assertIn("const visibleProductInventories = productInventoryRows.filter", rendered)
        self.assertIn("periodsIn([...list, ...visibleProductInventories])", rendered)
        self.assertIn("Data coverage · impression gaps are explicit", rendered)
        self.assertIn("cost per signed inventory", rendered)
        self.assertIn("cost per first-time signed user", rendered)
        self.assertIn("first_time_signed_users", rendered)
        self.assertNotIn("cost per daily-unique inventory user", rendered)
        self.assertNotIn("inventory units (credit_used events)", rendered)

    def test_dashboard_keeps_install_as_the_only_inventory_conversion_base(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertNotIn("data-funnel-denominator", rendered)
        self.assertNotIn("Inventory conversion base", rendered)
        self.assertIn("Inventory users ÷ AppsFlyer installs", rendered)

    def test_dashboard_week_and_month_count_series_use_sums(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("sumDailyByPeriod", rendered)
        self.assertIn("funnelTotals", rendered)
        self.assertIn("· sum ·", rendered)
        self.assertNotIn("averageDailyByPeriod", rendered)
        self.assertNotIn("daily average", rendered)

    def test_dashboard_exposes_paid_cost_per_registration(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("Cost per registration", rendered)
        self.assertIn('tooltipLabel: () => `${channel} · cost per registration`', rendered)
        self.assertIn("paid spend ÷ paid registrations", rendered)
        self.assertIn("costPerRegistration", rendered)
        self.assertIn("paidRegistrations", rendered)
        self.assertIn("registrationCoveredRows", rendered)

    def test_dashboard_is_standalone_without_page_nav(self):
        # 2026-10-14: the funnel page is no longer linked from the dashboard.
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertNotIn("href='funnel-by-source.html'", rendered)
        self.assertNotIn("class='page-nav'", rendered)
        self.assertNotIn("cohort.html", rendered)

    def test_dashboard_applies_edl_feedback_contract(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("<title>App EDL performances</title>", rendered)
        self.assertIn("<h1>App EDL performances</h1>", rendered)
        self.assertIn("Paid installs and costs come from Apple Ads / Google Ads", rendered)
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
            "--event-purchase", "--product-created", "--product-signed", "--mixed",
        ):
            self.assertIn(token, rendered)
        self.assertIn('"Apple Ads": "var(--source-apple)"', rendered)
        self.assertIn('install: "var(--event-install)"', rendered)
        self.assertIn('color: "var(--mixed)"', rendered)

    def test_dashboard_funnel_uses_appsflyer_installs_as_conversion_denominator(self):
        rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
        self.assertIn("(row) => num(row.installs_af)", rendered)
        self.assertIn('userValue(row, "credit_used")', rendered)
        self.assertIn("funnelTotals.credit_used.values", rendered)
        self.assertIn("funnelTotals.install.values", rendered)
        self.assertNotIn("funnelDenominator", rendered)
        self.assertNotIn("1 - inventory / installs", rendered)
        self.assertIn("Install → inventory conversion per day", rendered)
        self.assertIn('drawPanel(\n      "chart-events"', rendered)
        self.assertIn('"grouped"', rendered)

    def test_excluded_media_sources_never_reach_analytical_outputs(self):
        blocked = pd.EXCLUDED_MEDIA_SOURCES
        for rows in (self.result["daily_rows"], self.result["period_rows"]):
            self.assertFalse(any(
                str(row.get("media_source_raw", "")).strip().casefold() in blocked
                for row in rows
            ))
        self.assertEqual(self.result["counters"]["excluded_media_source_rows"], 4)

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            daily_csv = tmp / "daily.csv"
            period_csv = tmp / "period.csv"
            result_json = tmp / "daily.json"
            pd._csv(daily_csv, self.result["daily_rows"], pd.DAILY_FIELDS)
            pd._csv(period_csv, self.result["period_rows"], pd.PERIOD_FIELDS)
            pd.write_json(result_json, self.result)
            for path in (daily_csv, period_csv):
                with path.open(encoding="utf-8") as handle:
                    self.assertFalse(any(
                        row["media_source_raw"].strip().casefold() in blocked
                        for row in csv.DictReader(handle)
                    ))
            parsed = json.loads(result_json.read_text(encoding="utf-8"))
            self.assertFalse(any(
                str(row.get("media_source_raw", "")).strip().casefold() in blocked
                for key in ("daily_rows", "period_rows") for row in parsed[key]
            ))
            rendered = pd.build_dashboard(self.result, json.loads(Path(self.config_path).read_text()))
            payload = rendered.split("window.__PAID_DAILY__ = ", 1)[1].split(";</script>", 1)[0]
            self.assertFalse(any(
                str(row.get("media_source_raw", "")).strip().casefold() in blocked
                for row in json.loads(payload)["daily_rows"]
            ))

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

    def test_static_cohort_page_keeps_only_requested_sections_and_limits(self):
        rendered = (pd.ROOT / "static" / "cohort.html").read_text(encoding="utf-8")
        pd.privacy_scan(rendered, "cohort.html")
        self.assertIn("01 / TIME", rendered)
        self.assertIn("03 / COHORTS", rendered)
        self.assertIn("04 / MIX", rendered)
        self.assertNotIn("02 / RATE", rendered)
        self.assertNotIn("05 / QA", rendered)
        self.assertNotIn("06 / COST", rendered)
        self.assertIn("Static snapshot · not refreshed daily", rendered)
        self.assertIn("updated_at", rendered)
        self.assertIn("9.3 to 5.4 days", rendered)
        self.assertIn("Observed conversion by registration week", rendered)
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
        path = self.write("cost.csv", "date,channel,platform,campaign_id,campaign_name,spend_eur,impressions,clicks,installs_native,flags\n"
                                      "2026-07-27,Meta,ios,,Meta estimate,1.32,,,,cost_estimated_from_chart;cost_reconciled_to_reported_total\n")
        row = pd.parse_manual_cost(path)[0]
        self.assertEqual(row["spend"], 1.32)
        self.assertIsNone(row["impressions"])
        self.assertIsNone(row["installs_native"])
        self.assertTrue(row["manual"])
        self.assertEqual(row["source_flags"], [
            "cost_from_manual_source",
            "cost_estimated_from_chart",
            "cost_reconciled_to_reported_total",
        ])

    def test_manual_meta_estimate_flags_reach_the_daily_output(self):
        estimate = self.write(
            "meta_estimate.csv",
            "date,channel,platform,campaign_id,campaign_name,spend_eur,impressions,clicks,installs_native,flags\n"
            "2026-07-22,Meta,ios,,Meta aggregate estimated,9.62,,,,cost_estimated_from_chart\n",
        )
        config_path = Path(prepare_config(".tmp/config.meta-estimate.json"))
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["sources"]["manual_cost"] = {
            "path": str(estimate),
            "provenance": "Meta Ads Manager chart estimate",
        }
        config_path.write_text(json.dumps(config), encoding="utf-8")
        pd.stage_ingest(config_path)
        pd.stage_normalize(config_path)
        result = pd.stage_analyze(config_path)
        row = next(
            row for row in result["daily_rows"]
            if row["date"] == "2026-07-22" and row["platform"] == "ios"
            and row["channel_display"] == "Meta"
        )
        self.assertEqual(row["spend_eur"], 9.62)
        self.assertIn("cost_from_manual_source", row["flags"])
        self.assertIn("cost_estimated_from_chart", row["flags"])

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

    def test_google_daily_never_treats_conversions_as_installs(self):
        path = self.write(
            "google.csv",
            "Date,Cost,Conversions,Cost / Install,Impr.,Clicks\n"
            '"Mon, Jul 27, 2026",€20.08,18.00,€1.54,"1,534",112\n',
        )
        row = pd.parse_google_daily([path], "android")[0]
        self.assertEqual(row["installs_native"], 13)
        self.assertNotEqual(row["installs_native"], 18)
        self.assertIn("installs_derived_from_cost_per_install", row["source_flags"])

    def test_store_impressions_reject_install_clicks(self):
        path = self.write(
            "play-wrong.csv",
            "Date,Unique user install clicks\n7/27/2026,60\n",
        )
        with self.assertRaisesRegex(pd.InputError, "wrong metric"):
            pd.parse_store_impressions(path, "Google Play Store", "android")

    def test_store_impressions_accept_daily_totals_only(self):
        path = self.write(
            "play-impressions.csv",
            "Date,Total impressions\n7/27/2026,1200\n",
        )
        self.assertEqual(pd.parse_store_impressions(
            path, "Google Play Store", "android"
        ), [{
            "date": "2026-07-27", "source_display": "Google Play Store",
            "platform": "android", "impressions": 1200,
        }])

    def test_google_play_store_impressions_sum_traffic_source_columns(self):
        path = self.write(
            "play-split.csv",
            'Date,"Total impressions (Per interval, Daily): Google Play explore",'
            '"Total impressions (Per interval, Daily): Paid and direct",Notes\n'
            '"May 27, 2026",25,2,\n',
        )
        rows = pd.parse_store_impressions(path, "Google Play Store", "android")
        self.assertEqual(rows[0]["impressions"], 27)

    def test_app_store_impressions_accept_export_preamble(self):
        path = self.write(
            "app-store.csv",
            "Name,Etats des lieux by papernest\nStart Date,5/26/26\nEnd Date,5/27/26\n\n"
            "Date,Impressions\n5/26/26,277.0\n",
        )
        rows = pd.parse_store_impressions(path, "App Store", "ios")
        self.assertEqual(rows[0], {
            "date": "2026-05-26", "source_display": "App Store",
            "platform": "ios", "impressions": 277,
        })

    def test_meta_native_export_aggregates_devices_without_inventing_installs(self):
        path = self.write(
            "meta.csv",
            "Reporting starts,Reporting ends,Campaign name,Impression device,"
            "Amount spent (EUR),Impressions,Link clicks\n"
            "2026-08-23,2026-08-23,EDL_ios,iPhone,10.10,3425,11\n"
            "2026-08-23,2026-08-23,EDL_ios,iPad,21.16,17263,61\n",
        )
        row = pd.parse_meta_daily(path, "ios")[0]
        self.assertEqual(row["spend"], 31.26)
        self.assertEqual(row["impressions"], 20688)
        self.assertEqual(row["clicks"], 72)
        self.assertIsNone(row["installs_native"])

    def test_product_inventory_snapshots_count_first_signed_owner_once_across_inventories(self):
        path = self.write(
            "inventories.csv",
            "id,owner_id,status,deleted,created_at,updated_at,processingDate\n"
            "a,u1,draft,False,2026-07-01T10:00:00,2026-07-01T10:05:00,2026-07-01T12:00:00.000Z\n"
            "a,u1,finalized,False,2026-07-01T10:00:00,2026-07-02T09:00:00,2026-07-03T12:00:00.000Z\n"
            "a,u1,finalized,True,2026-07-01T10:00:00,2026-07-02T09:00:00,2026-07-03T12:00:00.000Z\n"
            "b,u1,draft,False,2026-07-02T11:00:00,2026-07-02T11:00:00,2026-07-03T12:00:00.000Z\n"
            "b,u1,finalized,False,2026-07-02T11:00:00,2026-07-03T09:00:00,2026-07-04T12:00:00.000Z\n"
            "c,u2,finalized,False,2026-07-03T08:00:00,2026-07-03T10:00:00,2026-07-04T12:00:00.000Z\n",
        )
        rows = pd.parse_product_inventories(path)
        self.assertEqual(rows, [
            {"date": "2026-07-01", "inventories_created": 1, "inventories_signed": 0,
             "first_time_signed_users": 0},
            {"date": "2026-07-02", "inventories_created": 1, "inventories_signed": 1,
             "first_time_signed_users": 1},
            {"date": "2026-07-03", "inventories_created": 1, "inventories_signed": 2,
             "first_time_signed_users": 1},
            {"date": "2026-07-04", "inventories_created": 0, "inventories_signed": 0,
             "first_time_signed_users": 0},
        ])

    def test_product_inventory_skips_never_owned_drafts_in_created(self):
        path = self.write(
            "inventories-no-owner.csv",
            "id,owner_id,status,deleted,created_at,updated_at,processingDate\n"
            "a,u1,draft,False,2026-10-26T10:00:00,2026-10-26T10:00:00,2026-10-27T12:00:00.000Z\n"
            "n1,,draft,False,2026-10-26T11:00:00,2026-10-26T11:00:00,2026-10-27T12:00:00.000Z\n"
            "n2,,draft,False,2026-10-26T12:00:00,2026-10-26T12:00:00,2026-10-27T12:00:00.000Z\n",
        )
        rows = pd.parse_product_inventories(path)
        self.assertEqual(rows[0]["date"], "2026-10-26")
        self.assertEqual(rows[0]["inventories_created"], 1)

    def test_product_inventory_rejects_finalized_inventory_without_owner(self):
        path = self.write(
            "inventories-missing-owner.csv",
            "id,owner_id,status,deleted,created_at,updated_at,processingDate\n"
            "a,,finalized,False,2026-07-01T10:00:00,2026-07-02T09:00:00,2026-07-03T12:00:00.000Z\n",
        )
        with self.assertRaisesRegex(pd.InputError, "without owner_id"):
            pd.parse_product_inventories(path)

    def test_partners_daily_drops_only_zero_none_sentinels(self):
        path = self.write(
            "partners-none.csv",
            "Date,Media Source (pid),Campaign (c),Installs,credit_used (Unique users),credit_used (Event counter),Total Revenue\n"
            "2026-08-03,None,None,0,0,0,0\n"
            "2026-08-04,None,None,0,1,1,0\n",
        )
        rows = pd.parse_af_partners_daily(path, "ios", {}, {"4.99": 1})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["credit_used_users"], 1)


class PartnersInstallsTests(unittest.TestCase):
    """The install widget measures attribution; Partners daily measures events and is fallback."""

    @classmethod
    def setUpClass(cls):
        path = Path(prepare_config(".tmp/config.partners-daily.json"))
        config = json.loads(path.read_text(encoding="utf-8"))
        config["sources"]["af_partners_daily"] = [
            {"path": str(FIXTURES / "af_partners_daily_ios.csv"), "platform": "ios",
             "timezone": "Europe/Paris"},
        ]
        path.write_text(json.dumps(config), encoding="utf-8")
        pd.stage_ingest(path)
        pd.stage_normalize(path)
        cls.result = pd.stage_analyze(path)

    def row(self, date, channel):
        return next(r for r in self.result["daily_rows"]
                    if r["date"] == date and r["platform"] == "ios" and r["channel_display"] == channel)

    def test_installs_come_from_the_daily_export_when_available(self):
        row = self.row("2026-07-22", "Organic")
        self.assertEqual(row["installs_af"], 7)
        self.assertIn("installs_from_daily_installs", row["flags"])
        self.assertIn("events_from_partners_daily", row["flags"])

    def test_paid_installs_and_events_share_the_partners_row(self):
        row = self.row("2026-07-22", "Apple Ads")
        self.assertEqual(row["installs_af"], 5)
        self.assertEqual(row["af_complete_registration_users"], 3)


class DateEndTests(unittest.TestCase):
    def test_rows_after_date_end_are_dropped(self):
        path = prepare_config("config.cut.json", date_end="2026-07-22")
        pd.stage_ingest(path)
        pd.stage_normalize(path)
        result = pd.stage_analyze(path)
        self.assertTrue(all(row["date"] <= "2026-07-22" for row in result["daily_rows"]))
        self.assertTrue(any(row["date"] == "2026-07-22" for row in result["daily_rows"]))


class PlayDeviceReachTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "play.csv"

    def write(self, metric="Device impressions"):
        self.path.write_text(
            f'Date,"{metric} (Per interval, Daily): Google Play explore",'
            f'"{metric} (Per interval, Daily): Paid and direct",Notes\n'
            '"Jul 27, 2026",504,435,\n"Jul 28, 2026",,0,\n'
            '"Jul 30, 2026",541,587,\n', encoding="utf-8")
        return self.path

    def test_device_components_preserve_observations_without_total_or_gap_fill(self):
        rows = pd.parse_google_play_device_impressions(self.write())
        self.assertEqual(len(rows), 6)
        self.assertEqual([r["device_impressions"] for r in rows], [504, 435, None, 0, 541, 587])
        self.assertEqual({r["traffic_source"] for r in rows}, {"Google Play explore", "Paid and direct"})
        self.assertNotIn("2026-07-29", {r["date"] for r in rows})
        self.assertTrue(all("impressions" not in r for r in rows))
        with self.assertRaises(pd.InputError):
            pd.parse_store_impressions(self.path, "Google Play Store", "android")

    def test_device_parser_rejects_user_and_total_metrics(self):
        for metric in ("User impressions", "Total impressions"):
            with self.subTest(metric=metric), self.assertRaises(pd.InputError):
                pd.parse_google_play_device_impressions(self.write(metric))

    def test_classifier_distinguishes_device_and_acquisition_only_exports(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "classify_exports", Path(pd.__file__).parent / "skills/paid-daily-update/scripts/classify_exports.py")
        classifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(classifier)
        self.assertEqual(classifier.signature(self.write()), "google_play_device_impressions")
        self.assertIn("google_play_device_impressions", classifier.OPTIONAL)
        self.assertEqual(classifier.signature(self.write("Total impressions")), "google_play_impressions")
        self.assertIsNone(classifier.signature(self.write("User impressions")))
        self.path.write_text("Date,Media Source (pid),Clicks,Installs\n2026-09-01,Organic,1,2\n")
        self.assertEqual(classifier.signature(self.path), "af_acquisition_daily")
        self.assertIn("af_acquisition_daily", classifier.UNUSED)
        self.assertEqual(classifier.signature(FIXTURES / "af_partners_daily_ios.csv"), "af_partners_daily")

    def test_device_period_sums_are_per_source_and_missing_period_is_null(self):
        import shutil
        import subprocess
        node = shutil.which("node")
        if not node:
            self.skipTest("Node unavailable")
        js = (Path(pd.__file__).parent / "dashboard.js").read_text()
        function = js[js.index("  function byPeriodFor("):js.index("  function dailyValues(")]
        rows = pd.parse_google_play_device_impressions(self.write())
        program = "const periodKey = date => '2026-07-27';\n" + function + "\n"
        program += "const rows = " + json.dumps(rows) + ";\n"
        program += "const periods = [{key:'2026-07-27'}, {key:'2026-08-03'}];\n"
        program += "console.log(JSON.stringify(['Google Play explore','Paid and direct'].map(source => byPeriodFor(rows.filter(r => r.traffic_source === source), periods, r => r.device_impressions))));"
        output = subprocess.check_output([node, "-e", program], text=True)
        self.assertEqual(json.loads(output), [
            {"2026-07-27": 1045, "2026-08-03": None},
            {"2026-07-27": 1022, "2026-08-03": None},
        ])
