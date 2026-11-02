"""Cost per inventory by campaign: BigQuery AppsFlyer columns joined to native spend.

Run from the project root: python3 -m pytest tests/
"""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import paid_daily as pd

ROOT = Path(__file__).resolve().parents[1]
START = "2026-10-21"
USERS_HEADER = ("id,email,role,created_at,updated_at,deleted_at,unlimited,processingDate,"
                "af_id,af_status,af_media_source,af_campaign,af_install_time\n")
INVENTORY_HEADER = "id,owner_id,status,deleted,created_at,updated_at,processingDate\n"


class CampaignAttributionIngestTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.dir)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def inventories(self):
        return self.write("inventories.csv", INVENTORY_HEADER
            # u1 (Playstore): one inventory created 21, signed 22; one created 22, unsigned.
            + "a,u1,draft,False,2026-10-21T10:00:00,2026-10-21T10:05:00,2026-10-23T01:00:00.000Z\n"
            + "a,u1,finalized,False,2026-10-21T10:00:00,2026-10-22T09:00:00,2026-10-23T01:00:00.000Z\n"
            + "b,u1,draft,False,2026-10-22T11:00:00,2026-10-22T11:00:00,2026-10-23T01:00:00.000Z\n"
            # u3 is organic, u4 has no AppsFlyer attribution, u9 is missing from users.
            + "c,u3,draft,False,2026-10-21T12:00:00,2026-10-21T12:00:00,2026-10-23T01:00:00.000Z\n"
            + "d,u4,draft,False,2026-10-22T12:00:00,2026-10-22T12:00:00,2026-10-23T01:00:00.000Z\n"
            + "e,u9,draft,False,2026-10-22T13:00:00,2026-10-22T13:00:00,2026-10-23T01:00:00.000Z\n"
            # No owner in any snapshot: not user-created, never counted (not even unattributed).
            + "n,,draft,False,2026-10-22T14:00:00,2026-10-22T14:00:00,2026-10-23T01:00:00.000Z\n"
            # Created before the attribution start: never counted.
            + "f,u1,draft,False,2026-10-20T13:00:00,2026-10-20T13:00:00,2026-10-23T01:00:00.000Z\n")

    def test_old_users_export_without_appsflyer_columns_is_not_available(self):
        users = self.write("users.csv",
            "id,email,role,created_at,updated_at,deleted_at,unlimited,processingDate\n"
            "u1,a@x.fr,landlord,2026-10-21T09:00:00,2026-10-21T09:00:00,,false,2026-10-23T01:00:00.000Z\n")
        result = pd.parse_campaign_attribution(users, self.inventories(), START)
        self.assertEqual(result["status"], "not_available")
        self.assertEqual(result["reason"], "users_export_without_appsflyer_columns")
        self.assertEqual(result["groups"], [])
        self.assertEqual(result["coverage_rows"], [])

    def test_groups_count_owner_inventories_on_activity_date_without_device_ids(self):
        users = self.write("users.csv", USERS_HEADER
            # Attribution arrives on a later snapshot: the latest attributed snapshot wins.
            + "u1,a@x.fr,landlord,2026-10-21T09:00:00,2026-10-21T09:00:00,,false,2026-10-21T23:00:00.000Z,,,,,\n"
            + "u1,a@x.fr,landlord,2026-10-21T09:00:00,2026-10-21T09:30:00,,false,2026-10-22T23:00:00.000Z,"
              "DEVICE-SECRET-1,Non-organic,googleadwords_int,EDL- Playstore,2026-10-21T08:55:00\n"
            + "u2,b@x.fr,landlord,2026-10-22T09:00:00,2026-10-22T09:00:00,,false,2026-10-23T01:00:00.000Z,"
              "DEVICE-SECRET-2,Non-organic,Apple Search Ads,EDL - FR - Discovery,2026-10-22T08:00:00\n"
            + "u3,c@x.fr,landlord,2026-10-21T09:00:00,2026-10-21T09:00:00,,false,2026-10-23T01:00:00.000Z,"
              "DEVICE-SECRET-3,Organic,,,2026-10-21T08:00:00\n"
            + "u4,d@x.fr,landlord,2026-10-22T09:00:00,2026-10-22T09:00:00,,false,2026-10-23T01:00:00.000Z,,,,,\n"
            # Registered before the start: not a new user of the window.
            + "u5,e@x.fr,landlord,2026-10-19T09:00:00,2026-10-19T09:00:00,,false,2026-10-23T01:00:00.000Z,"
              "DEVICE-SECRET-5,Organic,,,2026-10-19T08:00:00\n")
        result = pd.parse_campaign_attribution(users, self.inventories(), START)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["window"], [START, "2026-10-23"])
        self.assertNotIn("DEVICE-SECRET", json.dumps(result))
        self.assertNotIn("u1", json.dumps(result))
        groups = {(g["date"], g["af_status"], g["campaign_raw"]): g for g in result["groups"]}
        playstore_21 = groups[("2026-10-21", "Non-organic", "EDL- Playstore")]
        self.assertEqual((playstore_21["new_users"], playstore_21["inventories_created"],
                          playstore_21["inventories_signed"]), (1, 1, 0))
        self.assertEqual(playstore_21["media_source_raw"], "googleadwords_int")
        playstore_22 = groups[("2026-10-22", "Non-organic", "EDL- Playstore")]
        self.assertEqual((playstore_22["new_users"], playstore_22["inventories_created"],
                          playstore_22["inventories_signed"]), (0, 1, 1))
        discovery = groups[("2026-10-22", "Non-organic", "EDL - FR - Discovery")]
        self.assertEqual((discovery["new_users"], discovery["inventories_created"]), (1, 0))
        organic = groups[("2026-10-21", "Organic", None)]
        self.assertEqual((organic["new_users"], organic["inventories_created"]), (1, 1))
        unattributed = groups[("2026-10-22", None, None)]
        # u4 plus the owner missing from users.
        self.assertEqual((unattributed["new_users"], unattributed["inventories_created"]), (1, 2))
        coverage = {row["date"]: row for row in result["coverage_rows"]}
        self.assertEqual(coverage["2026-10-21"], {"date": "2026-10-21", "new_users": 2,
                                                  "new_users_with_af_id": 2})
        self.assertEqual(coverage["2026-10-22"], {"date": "2026-10-22", "new_users": 2,
                                                  "new_users_with_af_id": 1})
        self.assertEqual(coverage["2026-10-23"]["new_users"], 0)

    def test_window_before_attribution_start_is_not_available(self):
        users = self.write("users.csv", USERS_HEADER
            + "u1,a@x.fr,landlord,2026-10-10T09:00:00,2026-10-10T09:00:00,,false,2026-10-14T01:00:00.000Z,,,,,\n")
        inventories = self.write("inv.csv", INVENTORY_HEADER
            + "a,u1,draft,False,2026-10-10T10:00:00,2026-10-10T10:05:00,2026-10-14T01:00:00.000Z\n")
        result = pd.parse_campaign_attribution(users, inventories, START)
        self.assertEqual(result["status"], "not_available")
        self.assertEqual(result["reason"], "no_days_since_attribution_start")


def group(date, status, source, campaign, users=0, created=0, signed=0):
    return {"date": date, "af_status": status, "media_source_raw": source, "campaign_raw": campaign,
            "new_users": users, "inventories_created": created, "inventories_signed": signed}


def cost(date, channel, platform, spend, campaign_name=None, campaign_id=None, grain="campaign_day"):
    key = pd.campaign_key(campaign_id, campaign_name, ALIASES) if grain == "campaign_day" else pd.NO_CAMPAIGN
    return {"date": date, "channel": channel, "platform": platform, "spend": spend,
            "campaign_id": campaign_id, "campaign_name": campaign_name, "cost_grain": grain,
            "campaign_key": key}


ALIASES = {"EDL - FR - Discovery": "2150000001", "edl - fr - discovery": "2150000001"}


class CampaignInventoryRowsTests(unittest.TestCase):
    def build(self, groups, costs, google_period, window=(START, "2026-10-22"), date_end="2026-10-22"):
        attribution = {"status": "available", "reason": None, "window": list(window),
                       "groups": groups, "coverage_rows": []}
        return pd.campaign_inventory_rows(attribution, costs, google_period,
                                          {"EDL- Playstore": "android", "EDL- IOS": "ios"},
                                          ALIASES, START, date_end)

    def period(self, name, spend, platform="android", window=("2026-10-20", "2026-10-31")):
        return {"campaign_name": name, "platform": platform, "spend": spend,
                "period_start": window[0], "period_end": window[1]}

    def test_apple_and_single_google_campaign_receive_native_spend(self):
        rows, summary = self.build(
            [group("2026-10-21", "Non-organic", "googleadwords_int", "EDL- Playstore", 4, 3, 1),
             group("2026-10-21", "Non-organic", "Apple Search Ads", "EDL - FR - Discovery", 1, 1, 0)],
            [cost("2026-10-21", "Google App Campaigns", "android", 20.0, grain="account_day"),
             cost("2026-10-21", "Apple Ads", "ios", 9.5, "EDL - FR - Discovery", "2150000001"),
             cost("2026-10-22", "Apple Ads", "ios", 7.0, "EDL - FR - Discovery", "2150000001")],
            [self.period("EDL- Playstore", 300.0), self.period("EDL- IOS", 0.0, "ios")],
        )
        self.assertEqual(summary["status"], "available")
        by_key = {(r["date"], r["campaign_key"]): r for r in rows}
        google = by_key[("2026-10-21", "edl- playstore")]
        self.assertEqual((google["kind"], google["platform"], google["spend_eur"],
                          google["attributed_users"], google["inventories_created"],
                          google["inventories_signed"]), ("campaign", "android", 20.0, 4, 3, 1))
        apple = by_key[("2026-10-21", "2150000001")]
        self.assertEqual((apple["platform"], apple["spend_eur"], apple["inventories_created"]),
                         ("ios", 9.5, 1))
        # A spend day without attributed inventories is a measured zero, not a missing day.
        apple_22 = by_key[("2026-10-22", "2150000001")]
        self.assertEqual((apple_22["spend_eur"], apple_22["inventories_created"]), (7.0, 0))

    def test_multiple_google_campaigns_with_spend_are_not_split(self):
        rows, _ = self.build(
            [group("2026-10-21", "Non-organic", "googleadwords_int", "EDL- Playstore", 2, 2, 0)],
            [cost("2026-10-21", "Google App Campaigns", "android", 20.0, grain="account_day")],
            [self.period("EDL- Playstore", 300.0), self.period("EDL- Playstore 2", 5.0)],
        )
        google = next(r for r in rows if r["campaign_key"] == "edl- playstore")
        self.assertIsNone(google["spend_eur"])
        self.assertIn("multi_campaign_unsplit", google["flags"])
        self.assertEqual(google["inventories_created"], 2)

    def test_unmatched_organic_and_unattributed_rows_carry_no_cost(self):
        rows, _ = self.build(
            [group("2026-10-21", "Non-organic", "Facebook Ads", "Meta FR new", 1, 1, 0),
             group("2026-10-21", "Organic", None, None, 3, 2, 1),
             group("2026-10-21", None, None, None, 1, 1, 0)],
            [], [],
        )
        kinds = {r["kind"]: r for r in rows}
        self.assertEqual(set(kinds), {"unmatched", "organic", "unattributed"})
        self.assertIn("campaign_unmatched", kinds["unmatched"]["flags"])
        self.assertEqual(kinds["unmatched"]["campaign_name"], "Meta FR new")
        for row in rows:
            self.assertIsNone(row["spend_eur"])

    def test_days_after_date_end_or_before_start_are_dropped(self):
        rows, summary = self.build(
            [group("2026-10-22", "Organic", None, None, 1, 1, 0)],
            [cost("2026-10-20", "Apple Ads", "ios", 5.0, "EDL - FR - Discovery", "2150000001")],
            [], date_end="2026-10-21",
        )
        self.assertEqual(summary["window"], [START, "2026-10-21"])
        self.assertTrue(all(START <= r["date"] <= "2026-10-21" for r in rows))

    def test_unavailable_attribution_produces_no_rows(self):
        rows, summary = pd.campaign_inventory_rows(
            {"status": "not_available", "reason": "users_export_without_appsflyer_columns",
             "window": None, "groups": [], "coverage_rows": []},
            [cost("2026-10-21", "Apple Ads", "ios", 5.0, "EDL - FR - Discovery", "2150000001")],
            [], {}, ALIASES, START, "2026-10-22")
        self.assertEqual(rows, [])
        self.assertEqual(summary["status"], "not_available")
        self.assertEqual(summary["reason"], "users_export_without_appsflyer_columns")


class CampaignInventoryDashboardTests(unittest.TestCase):
    def test_dashboard_has_section_below_inventory_costs_and_passes_privacy(self):
        rendered = pd.build_dashboard({
            "daily_rows": [], "run_date": "2026-10-23",
            "campaign_inventory_rows": [],
            "campaign_inventory_summary": {"status": "not_available",
                                           "reason": "users_export_without_appsflyer_columns",
                                           "attribution_start": START, "window": None,
                                           "coverage_rows": []},
        }, {"date_end": "2026-10-22"})
        pd.privacy_scan(rendered, "dashboard")
        self.assertIn("Cost per inventory by campaign", rendered)
        self.assertIn("id='campaign-inventory-host'", rendered)
        self.assertIn('"campaign_inventory_summary"', rendered)
        self.assertLess(rendered.index("id='chart-credit'"), rendered.index("id='campaign-inventory-host'"))


class CampaignInventoryRuntimeTests(unittest.TestCase):
    def evaluate(self, rows, summary, bounds, platform):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node unavailable")
        js = (ROOT / "dashboard.js").read_text()
        start = js.index("  function campaignInventoryView(")
        end = js.index("  // end campaignInventoryView")
        program = """
const num = value => value === null || value === undefined || value === '' ? null : Number(value);
const valuesMeasured = list => list.map(num).filter(v => v !== null);
const sumMeasured = list => { const m = valuesMeasured(list); return m.length ? m.reduce((a,b)=>a+b,0) : null; };
const div = (a, b) => a === null || a === undefined || !b ? null : a / b;
const later = (a,b) => a > b ? a : b, earlier = (a,b) => a < b ? a : b;
""" + js[start:end]
        program += f"\nconsole.log(JSON.stringify(campaignInventoryView({json.dumps(rows)}, " \
                   f"{json.dumps(summary)}, {json.dumps(bounds)}, {json.dumps(platform)})));"
        return json.loads(subprocess.check_output([node, "-e", program], text=True))

    SUMMARY = {"status": "available", "attribution_start": START, "window": [START, "2026-10-23"],
               "coverage_rows": [{"date": "2026-10-21", "new_users": 10, "new_users_with_af_id": 9},
                                 {"date": "2026-10-22", "new_users": 10, "new_users_with_af_id": 6}]}

    def row(self, date, kind, key, platform, spend, users, created, signed, flags=()):
        return {"date": date, "kind": kind, "campaign_key": key, "campaign_name": key,
                "platform": platform, "channel_display": "Apple Ads", "spend_eur": spend,
                "attributed_users": users, "inventories_created": created,
                "inventories_signed": signed, "flags": list(flags)}

    def test_range_before_attribution_start_is_not_available(self):
        view = self.evaluate([], self.SUMMARY, {"from": "2026-10-01", "to": "2026-10-20"}, "all")
        self.assertEqual(view["status"], "not_available")

    def test_costs_sum_range_and_platform_filter_and_split_other_rows(self):
        rows = [
            self.row("2026-10-21", "campaign", "apple", "ios", 10.0, 1, 2, 1),
            self.row("2026-10-22", "campaign", "apple", "ios", 10.0, 0, 2, 1),
            self.row("2026-10-21", "campaign", "play", "android", 20.0, 3, 4, 0),
            self.row("2026-10-21", "organic", "__organic__", "unknown", None, 5, 3, 1),
        ]
        view = self.evaluate(rows, self.SUMMARY, {"from": "2026-10-01", "to": "2026-10-22"}, "ios")
        self.assertEqual(view["status"], "available")
        self.assertEqual(view["from"], START)
        self.assertEqual([c["key"] for c in view["campaigns"]], ["apple"])
        apple = view["campaigns"][0]
        self.assertEqual((apple["spend"], apple["created"], apple["signed"]), (20.0, 4, 2))
        self.assertEqual((apple["costPerCreated"], apple["costPerSigned"]), (5.0, 10.0))
        self.assertEqual([o["kind"] for o in view["other"]], ["organic"])
        self.assertIsNone(view["other"][0]["spend"])
        self.assertEqual(view["coverage"]["withId"], 15)
        self.assertEqual(view["coverage"]["newUsers"], 20)
        self.assertTrue(view["coverage"]["warn"])

    def test_zero_signed_inventory_cost_is_none_not_zero(self):
        rows = [self.row("2026-10-21", "campaign", "play", "android", 20.0, 3, 4, 0)]
        view = self.evaluate(rows, self.SUMMARY, {"from": START, "to": START}, "all")
        self.assertIsNone(view["campaigns"][0]["costPerSigned"])
        self.assertFalse(view["coverage"]["warn"])


if __name__ == "__main__":
    unittest.main()
