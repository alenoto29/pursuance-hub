"""Refresh integrity regressions; all exports and checkpoints are tempfile-isolated."""
import csv
import importlib.util
import json
import os
from pathlib import Path

import pytest

import paid_daily as pd


SCRIPT = pd.ROOT / "skills/paid-daily-update/scripts/classify_exports.py"
SPEC = importlib.util.spec_from_file_location("refresh_classifier", SCRIPT)
classifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(classifier)


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(pd, "TMP", tmp_path / "checkpoints")
    monkeypatch.setattr(classifier, "META_COST_ESTIMATE", tmp_path / "absent.csv")
    return tmp_path


def export_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return path


def apple(path, campaign="100", name="Campaign A", installs=10, final="2026-09-01", adgroup=False):
    path.write_text(
        f"Campaign: {name} (ID: {campaign})\n"
        + ("Ad Group: One group (ID: 10)\n" if adgroup else "")
        + "Time Zone: UTC\n"
        + "Period Start,Period Final,Spend,Impressions,Taps,Installs (Total)\n"
        + f"2026-09-01,{final},20,100,30,{installs}\n",
        encoding="utf-8",
    )
    return path


PARTNERS_COLUMNS = [
    "Date", "Media Source (pid)", "Campaign (c)", "Installs", "Total Revenue",
    "af_complete_registration (Unique users)", "af_complete_registration (Event counter)",
    "af_purchase (Unique users)", "af_purchase (Event counter)", "af_purchase (Sales in EUR)",
]


def partner_row(campaign="100", day="2026-09-01", source="Apple Search Ads", registrations=2,
                purchases=1, revenue=4.99, installs=2):
    return dict(zip(PARTNERS_COLUMNS, [day, source, campaign, installs, revenue,
                                     registrations, registrations, purchases, purchases, revenue]))


def pipeline(workspace, sources, **overrides):
    config = json.loads((pd.ROOT / "config.example.json").read_text())
    config.update(run_date="2026-09-08", date_end="2026-09-07", sources=sources)
    config.update(overrides)
    path = workspace / "config.json"
    path.write_text(json.dumps(config))
    ingest = pd.stage_ingest(path)
    normalized = pd.stage_normalize(path)
    analyzed = pd.stage_analyze(path)
    return ingest, normalized, analyzed


@pytest.mark.parametrize("kwargs,signature", [
    ({"final": "2026-09-07"}, "apple_non_daily"),
    ({"adgroup": True}, "apple_ad_group"),
])
def test_apple_wrong_grain_rejected_by_parser_and_classifier(workspace, kwargs, signature):
    path = apple(workspace / "bad.csv", **kwargs)
    with pytest.raises(pd.InputError):
        pd.parse_apple_daily(path)
    assert classifier.signature(path) == signature
    found, _, _, _, rejected, _ = classifier.collect(workspace)
    assert "apple_daily" not in found
    assert rejected[0][0] == signature


def test_classifier_keeps_newest_export_of_every_apple_campaign_and_stages_once(workspace):
    old = apple(workspace / "old.csv")
    latest = apple(workspace / "latest.csv", installs=11)
    second = apple(workspace / "second.csv", campaign="200", name="Campaign B", installs=20)
    os.utime(old, (1, 1))
    os.utime(latest, (2, 2))
    os.utime(second, (3, 3))
    found, unknown, ambiguous, unused, rejected, not_wired = classifier.collect(workspace)
    assert found["apple_daily::100"] == latest
    assert found["apple_daily::200"] == second
    assert found["apple_daily"] == latest
    spans, stale = classifier.coverage(found, "2026-09-01")
    assert not stale
    assert "apple_daily::200" in spans
    report = classifier.report(found, unknown, ambiguous, unused, rejected, not_wired, [], spans)
    assert "recognised: 1/" in report
    assert "apple_daily::200" in report
    staged = classifier.stage(found, workspace / "staged")
    assert len(list((workspace / "staged").glob("*.csv"))) == 2
    assert staged["apple_daily"] == staged["apple_daily::100"]
    # Supply placeholder paths for the unrelated required keys; manifest construction
    # only reads Google preambles and the template, not their data.
    google = workspace / "google.txt"
    google.write_text("Campaign report\nSeptember 1, 2026 - September 7, 2026\n")
    for key in classifier.REQUIRED:
        found.setdefault(key, google)
        staged.setdefault(key, google)
    manifest = classifier.build_manifest(staged, found, "2026-09-08", "2026-09-07")
    assert manifest["sources"]["apple_daily"] == [
        {"path": str(staged["apple_daily::100"])}, {"path": str(staged["apple_daily::200"])},
    ]


def test_coverage_checks_each_apple_campaign(workspace):
    first = apple(workspace / "first.csv")
    second = apple(workspace / "second.csv", campaign="200")
    second.write_text(second.read_text().replace("2026-09-01", "2026-08-31"))
    found, *_ = classifier.collect(workspace)
    _, stale = classifier.coverage(found, "2026-09-01")
    assert stale == [("apple_daily::200", "2026-08-31", "second.csv")]


def test_multi_campaign_delivery_and_partners_attribution_do_not_double_count(workspace):
    first = apple(workspace / "first.csv")
    second = apple(workspace / "second.csv", campaign="200", name="Campaign B", installs=20)
    widget = export_csv(workspace / "widget.csv", ["Media source", "Date", "Installs appsflyer"], [
        {"Media source": "Apple Search Ads", "Date": "2026-09-01", "Installs appsflyer": 12},
    ])
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(campaign="Campaign A", registrations=2),
        partner_row(campaign="200", registrations=3),
        partner_row(campaign="", registrations=4, purchases=0, revenue=0),
    ])
    ingested, normalized, result = pipeline(workspace, {
        "apple_daily": [{"path": str(first)}, {"path": str(second)}],
        "af_daily_installs": [{"path": str(widget), "platform": "ios"}],
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    assert len(ingested["data"]["apple_daily"]) == 2
    assert ingested["campaign_aliases"]["Campaign B"] == "200"
    assert {row["campaign_key"] for row in normalized["events_daily"]} == {"100", "200", pd.NO_CAMPAIGN}
    rows = {row["campaign_key"]: row for row in result["daily_rows"]}
    assert rows["100"]["af_complete_registration_users"] == 2
    assert rows["200"]["af_complete_registration_users"] == 3
    assert rows["100"]["campaign_raw"] == "Campaign A"
    assert rows["100"]["media_source_raw"] == "Apple Search Ads"
    assert rows["100"]["revenue_eur"] == rows["200"]["revenue_eur"] == 4.99
    unknown = rows[pd.NO_CAMPAIGN]
    assert unknown["installs_af"] == 12
    assert unknown["installs"] is None
    assert unknown["installs_source"] == "native_total_elsewhere"
    assert "attribution_campaign_not_available" in unknown["flags"]
    assert sum(row["installs"] or 0 for row in rows.values()) == 30
    assert sum(row["installs_af"] or 0 for row in rows.values()) == 12
    assert rows["100"]["installs_af"] is None
    assert rows["200"]["installs_af"] is None
    _, summary = pd.estimate_credit_used(list(rows.values()), [{
        "date": "2026-09-01", "platform": "ios", "channel": "Apple Ads",
        "media_source_raw": "Apple Search Ads", "credit_used_observed": 5,
    }], [{"date": "2026-09-01", "inventories_signed": 10}])
    assert summary["eligible_installs"] == 30


def test_single_dict_apple_and_unknown_campaign_inference_stay_compatible(workspace):
    native = apple(workspace / "apple.csv")
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [partner_row(campaign="")])
    _, _, result = pipeline(workspace, {
        "apple_daily": {"path": str(native)},
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    assert len(result["daily_rows"]) == 1
    row = result["daily_rows"][0]
    assert row["campaign_key"] == "100"
    assert "campaign_inferred_single" in row["flags"]
    assert row["installs_af"] == 2
    assert row["installs"] == 10


def test_retained_paid_native_series_never_promotes_late_attribution_to_delivery(workspace):
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(campaign="EDL- IOS", day="2026-09-03", source="googleadwords_int", installs=3),
    ])
    _, _, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    }, retained_native_cutoffs={"Google App Campaigns::ios": "2026-09-02"})
    row = result["daily_rows"][0]
    assert row["installs_af"] == 3
    assert row["installs"] is None
    assert row["installs_source"] == "native_not_available"
    assert "outside_retained_native_window" in row["flags"]


def test_paid_install_without_native_measurement_stays_attribution_only(workspace):
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(source="Facebook Ads", campaign="Meta", installs=3),
    ])
    _, _, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    row = result["daily_rows"][0]
    assert row["installs_af"] == 3
    assert row["installs"] is None
    assert "native_installs_not_available" in row["flags"]


@pytest.mark.parametrize("revenue,purchases,credits,mismatch", [
    (9.99, 1, None, True), (19.99, 2, None, False), (19.99, 1, 5, False), (0, 0, 0, False),
])
def test_purchase_credits_require_a_single_known_catalogue_purchase(workspace, revenue, purchases,
                                                                  credits, mismatch):
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(purchases=purchases, revenue=revenue),
    ])
    _, _, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    row = result["daily_rows"][0]
    assert row["revenue_eur"] == revenue
    assert row["purchased_credits"] == credits
    assert ("catalogue_mismatch" in row["flags"]) == mismatch


def test_declared_metric_windows_override_retained_historic_headers(workspace):
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(day="2026-08-31", purchases="", revenue=0),
        partner_row(day="2026-09-01", purchases="", revenue=4.99, registrations=3),
    ])
    windows = {
        "af_purchase": [["2026-07-01", "2026-08-31"]],
        "af_complete_registration": [["2026-07-01", "2026-09-07"]],
        "revenue_eur": [["2026-07-01", "2026-08-31"]],
    }
    ingest, normalized, result = pipeline(workspace, {
        "af_partners_daily": [
            {"path": str(partners), "platform": "ios", "metric_windows": windows},
            {"path": str(partners), "platform": "android"},
        ],
    })
    coverage = result["metric_coverage"]
    assert coverage == ingest["metric_coverage"] == normalized["metric_coverage"]
    assert coverage["ios"]["af_purchase"] == {"windows": [["2026-07-01", "2026-08-31"]], "basis": "declared"}
    assert coverage["android"]["af_purchase"]["basis"] == "inferred_file_span"
    rows = {(row["platform"], row["date"]): row for row in result["daily_rows"]}
    assert rows["ios", "2026-08-31"]["af_purchase_events"] == 0
    assert rows["ios", "2026-09-01"]["af_purchase_events"] is None
    assert rows["ios", "2026-09-01"]["af_purchase_users"] is None
    assert rows["ios", "2026-09-01"]["revenue_eur"] is None
    assert rows["ios", "2026-09-01"]["purchased_credits"] is None
    assert rows["ios", "2026-09-01"]["af_complete_registration_users"] == 3
    assert rows["android", "2026-09-01"]["af_purchase_events"] == 0


def test_missing_metric_columns_and_explicit_empty_windows_are_unmeasured(workspace):
    columns = [column for column in PARTNERS_COLUMNS if not column.startswith("af_purchase")]
    row = partner_row()
    partners = export_csv(workspace / "partners.csv", columns, [{key: row[key] for key in columns}])
    _, _, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios",
                               "metric_windows": {"af_complete_registration": []}}],
    })
    assert result["metric_coverage"]["ios"]["af_purchase"]["windows"] == []
    assert result["daily_rows"][0]["af_purchase_events"] is None
    assert result["daily_rows"][0]["af_complete_registration_users"] is None


def test_metric_interval_gaps_and_event_counter_only_are_preserved(workspace):
    columns = [column for column in PARTNERS_COLUMNS if column != "af_purchase (Unique users)"]
    rows = [partner_row(day=day) for day in ("2026-08-31", "2026-09-01", "2026-09-02")]
    partners = export_csv(workspace / "partners.csv", columns, [
        {key: row[key] for key in columns} for row in rows
    ])
    windows = [["2026-08-31", "2026-08-31"], ["2026-09-02", "2026-09-02"]]
    _, _, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios",
                               "metric_windows": {"af_purchase": windows}}],
    })
    by_day = {row["date"]: row for row in result["daily_rows"]}
    assert by_day["2026-08-31"]["af_purchase_events"] == 1
    assert by_day["2026-08-31"]["af_purchase_users"] is None
    assert by_day["2026-09-01"]["af_purchase_events"] is None
    assert by_day["2026-09-02"]["af_purchase_events"] == 1
    assert result["metric_coverage"]["ios"]["af_purchase"]["windows"] == windows


@pytest.mark.parametrize("reverse", [False, True])
def test_unknown_raw_purchase_credits_propagate_through_a_daily_total(workspace, reverse):
    columns = ["Install Time", "Media Source", "Platform", "Country Code", "AppsFlyer ID",
               "Event Time", "Event Name", "Event Revenue EUR"]
    rows = [dict(zip(columns, ["2026-09-01 10:00:00", "organic", "ios", "FR", f"user-{index}",
                              "2026-09-01 11:00:00", "af_purchase", revenue]))
            for index, revenue in enumerate((4.99, 9.99))]
    raw = export_csv(workspace / "raw.csv", columns, list(reversed(rows)) if reverse else rows)
    _, normalized, result = pipeline(workspace, {"af_raw_events": [{"path": str(raw)}]})
    assert normalized["revenue_daily"][0]["credits"] is None
    row = result["daily_rows"][0]
    assert row["revenue_eur"] == 14.98
    assert row["purchased_credits"] is None
    assert "catalogue_mismatch" in row["flags"]


def test_zero_widget_prevents_nonzero_partners_install_fallback(workspace):
    widget = export_csv(workspace / "widget.csv", ["Media source", "Date", "Installs appsflyer"], [
        {"Media source": "Apple Search Ads", "Date": "2026-09-01", "Installs appsflyer": 0},
    ])
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [partner_row(installs=5)])
    _, normalized, result = pipeline(workspace, {
        "af_daily_installs": [{"path": str(widget), "platform": "ios"}],
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    assert not any(row["layer"] == "partners_daily_fallback" for row in normalized["installs_daily"])
    assert sum(row["installs_af"] or 0 for row in result["daily_rows"]) == 0


def test_sdk_test_source_is_excluded_from_normalization_and_model(workspace):
    partners = export_csv(workspace / "partners.csv", PARTNERS_COLUMNS, [
        partner_row(source="appsflyer_sdk_test_int", campaign="", installs=100),
        partner_row(source="organic", campaign="", installs=10),
    ])
    _, normalized, result = pipeline(workspace, {
        "af_partners_daily": [{"path": str(partners), "platform": "ios"}],
    })
    assert normalized["counters"]["excluded_media_source_rows"] == 1
    assert all(row["media_source_raw"] != "appsflyer_sdk_test_int" for row in result["daily_rows"])
    assert all(row["media_source_raw"] != "appsflyer_sdk_test_int" for row in normalized["events_daily"])
    daily = result["daily_rows"] + [{
        "date": "2026-09-01", "platform": "ios", "channel_display": "appsflyer_sdk_test_int",
        "media_source_raw": "appsflyer_sdk_test_int", "installs": 100,
    }]
    observed = [
        {"date": "2026-09-01", "platform": "ios", "channel": "Organic", "media_source_raw": "organic",
         "credit_used_observed": 5},
        {"date": "2026-09-01", "platform": "ios", "channel": "appsflyer_sdk_test_int",
         "media_source_raw": "appsflyer_sdk_test_int", "credit_used_observed": 100},
    ]
    _, summary = pd.estimate_credit_used(daily, observed, [{
        "date": "2026-09-01", "inventories_signed": 10,
    }])
    assert summary["eligible_installs"] == 10
    assert summary["observed_total"] == 5
