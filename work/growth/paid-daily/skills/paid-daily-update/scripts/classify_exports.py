"""Classify freshly downloaded export CSVs by signature, stage them, write the manifest.

Alessandro downloads and renames nothing; every source is recognised by what is
inside the file, never by its filename. Rules the design defends:
  - a file whose signature is unknown is reported, never guessed into a slot
  - a source that cannot be told apart from its sibling is reported as ambiguous
  - a missing required source stops the run and is named
  - period windows are read from the file, or from the download name, never inferred

Usage:
    python3 classify_exports.py [--from ~/Downloads] [--date-end YYYY-MM-DD] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT))
from paid_daily import InputError, parse_apple_daily

STAGING_ROOT = Path.home() / "paid-daily-exports"
META_COST_ESTIMATE = STAGING_ROOT / "meta_daily_estimate.csv"
EXPORT_START = "2026-05-01"          # native spend history (Apple/Google)
APPSFLYER_START = "2026-06-29"        # first install AppsFlyer actually recorded; earlier days are not_available
WINDOW_IN_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})_{1,2}(\d{4}-\d{2}-\d{2})")
GOOGLE_WINDOW = re.compile(r"([A-Z][a-z]+ \d{1,2}, \d{4})\s*-\s*([A-Z][a-z]+ \d{1,2}, \d{4})")
APPLE_WINDOW = re.compile(r"(?:Start|End) Date:\s*([A-Z][a-z]+ \d{1,2}, \d{4})")

# Campaign to platform: declared once in config.example.json, never inferred from the name.
CAMPAIGN_PLATFORM = json.loads((PROJECT / "config.example.json").read_text(encoding="utf-8")).get(
    "campaign_platform", {})

# Sources that decide numbers: missing one stops the run.
REQUIRED = (
    "apple_daily",
    "google_daily_clicks_ios", "google_daily_impr_ios", "google_campaign_period_ios",
    "google_daily_clicks_android", "google_daily_impr_android", "google_campaign_period_android",
    "af_daily_installs_ios", "af_daily_installs_android",
    "af_credit_used_ios", "af_credit_used_android",
    "af_partners_daily_ios", "af_partners_daily_android",
    "google_play_impressions", "app_store_impressions", "meta_daily_ios",
    "product_inventories",
)
GOOGLE_POOLED = ("google_daily_clicks", "google_daily_impr", "google_campaign_period")
# Read when supplied, absent without drama. The three manual CSVs became obsolete on
# 2026-08-03: Apple's export now reaches date_end, and the daily partners report carries
# the events and revenue that used to be transcribed from charts.
OPTIONAL = (
    "af_partners_period", "af_daily_purchase_count",
    "af_raw_organic_installs", "af_raw_organic_events",
    "manual_apple_cost", "manual_events", "manual_revenue",
    "meta_daily_android", "google_play_device_impressions",
)
# Exports Alessandro also downloads but the pipeline does not read: named so the
# report says "not used" instead of crying "unknown file".
UNUSED = {
    "af_acquisition_daily": "Acquisition-only daily report — missing registration events or revenue",
    "af_table_source_campaign": "Media source × Campaign table — superseded by the partners report",
    "af_table_source": "Media source totals table — superseded by the partners report",
    "af_bar_installs": "assisted installs bar widget — not part of the daily table",
}
# Files that look right but carry the wrong grain: reported and never used.
REJECTED = {
    "apple_ad_group": "Apple ad-group report: covers one ad group, not the campaign. "
                      "Re-download the campaign-level report per date.",
    "apple_non_daily": "Apple report is not valid campaign daily delivery. "
                       "Re-download with daily periods (Period Start = Period Final).",
}


class ClassifyError(RuntimeError):
    pass


# ---------------------------------------------------------------- signatures

def _peek(path, lines=3):
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        return [handle.readline().rstrip("\n") for _ in range(lines)]


def _header_set(header):
    return {cell.strip() for cell in next(csv.reader([header]), [])}


def signature(path):
    """Return the canonical source key for a CSV, or None when unrecognised.

    `af_daily_installs_*` comes back without a platform: two files share this
    header and only their contents tell them apart (see disambiguate()).
    """
    peeked = _peek(path, 8)
    first, second = peeked[:2]
    if first.startswith("Campaign:") and "(ID:" in first:
        # An ad-group report also opens with `Campaign:`; its rows cover one ad group,
        # not the campaign. The pipeline would read it as campaign-level and undercount.
        if any(line.strip().lstrip('"').startswith("Ad Group:") for line in peeked):
            return "apple_ad_group"
        try:
            parse_apple_daily(path)
        except InputError:
            return "apple_non_daily"
        return "apple_daily"
    if first.strip() == "Campaign report":
        return "google_campaign_period"

    cols = _header_set(first)
    if {"id", "owner_id", "status", "created_at", "updated_at", "processingDate"} <= cols:
        return "product_inventories"
    if {"Reporting starts", "Reporting ends", "Campaign name", "Impression device",
            "Amount spent (EUR)", "Impressions"} <= cols:
        return "meta_daily"
    for line in peeked:
        candidate = _header_set(line)
        if "Date" in candidate and any(
                cell.startswith("Device impressions (Per interval, Daily):")
                for cell in candidate):
            return "google_play_device_impressions"
        if "Date" in candidate and any(
                cell == "Total impressions" or
                cell.startswith("Total impressions (Per interval, Daily):")
                for cell in candidate):
            return "google_play_impressions"
        if {"Date", "Impressions"} <= candidate and not any(
                cell.startswith("Media Source") for cell in candidate):
            return "app_store_impressions"
    # Partners report first: it also carries Date and Clicks, and would otherwise be
    # mistaken for a Google chart export. A Date column makes it the daily variant.
    if any(cell.startswith("Media Source (pid)") for cell in cols):
        if "Date" not in cols:
            return "af_partners_period"
        required_events = {"Total Revenue", "af_complete_registration (Unique users)",
                           "af_complete_registration (Event counter)"}
        return "af_partners_daily" if required_events <= cols else "af_acquisition_daily"
    # Google splits the chart across two exports because it will not give clicks and
    # impressions together. Which columns come along varies; `Impr.` decides.
    if {"Date", "Cost", "Impr."} <= cols:
        return "google_daily_impr"
    if {"Date", "Clicks"} <= cols and "Impr." not in cols:
        return "google_daily_clicks"
    if cols in ({"Media source", "Date", "Installs appsflyer"},
                {"Media source", "Date", "Installs ssot"}):
        return "af_daily_installs"
    if ("Media source" in cols and "Date" in cols
            and len([cell for cell in cols
                     if "appsflyer credit_used" in cell.casefold()]) == 1):
        return "af_credit_used"
    if cols == {"Date", "Count activity days appsflyer af_purchase"}:
        return "af_daily_purchase_count"
    if "Date" in cols and any("appsflyer" in cell for cell in cols):
        # Same widget, different metric: a daily event series. Only useful with the
        # Media source breakdown — without it paid and organic cannot be separated.
        metrics = sorted(cell for cell in cols if "appsflyer" in cell)
        if "Media source" not in cols:
            return f"af_daily_metric_flat::{'; '.join(metrics)}"
        return f"af_daily_metric::{'; '.join(metrics)}"
    if "Install Time" in cols and "Event Name" in cols:
        return "af_raw"
    if {"date", "channel", "platform", "campaign_id", "spend_eur"} <= cols:
        return "manual_apple_cost"
    if cols == {"date", "media_source", "event", "unique_users"}:
        return "manual_events"
    if cols == {"date", "media_source", "revenue_eur"}:
        return "manual_revenue"
    if cols == {"Media source", "Assisted installs appsflyer", "Installs appsflyer"}:
        return "af_bar_installs"
    if "Media source" in cols and "Campaign" in cols and "Installs appsflyer" in cols:
        return "af_table_source_campaign"
    if "Media source" in cols and "Installs appsflyer" in cols:
        return "af_table_source"
    return None


def _column_values(path, column):
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        return {(row.get(column) or "").strip().casefold() for row in csv.DictReader(handle)}


def disambiguate_installs(path):
    """iOS vs Android for the two install widgets: decided by the paid source present.

    Apple Search Ads can only occur in the iOS app export. Google Ads can occur in
    both app exports, so Apple + Google is still iOS; Google without Apple is Android.
    """
    sources = _column_values(path, "Media source")
    apple, google = "apple search ads" in sources, "googleadwords_int" in sources
    if apple:
        return "ios", None
    if google:
        return "android", None
    return None, "only organic rows: iOS or Android?"


def disambiguate_raw(path):
    """The two raw exports share one schema; only Event Name separates them.

    Returns (key, reason_when_undecidable).
    """
    events = _column_values(path, "Event Name")
    if not events:
        return None, "no rows: nothing was exported for that window"
    if events == {"install"}:
        return "af_raw_organic_installs", None
    if "install" not in events:
        return "af_raw_organic_events", None
    return None, "installs and events mixed in one file"


def disambiguate_meta(path):
    devices = _column_values(path, "Impression device") - {""}
    ios_devices = {"iphone", "ipad", "ipod"}
    if devices and devices <= ios_devices:
        return "ios", None
    campaigns = _column_values(path, "Campaign name")
    if campaigns and all(name.endswith("_android") for name in campaigns):
        return "android", None
    return None, "Meta export platform cannot be proven from its devices/campaigns"


# ---------------------------------------------------------------- windows

def _us_date(text):
    """Google writes `July 27, 2026`, Apple writes `Jul 26, 2026`."""
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    raise ClassifyError(f"unrecognised date in export preamble: {text!r}")


def window_of(key, path):
    """Read a period window from the file, else from the download name. Never inferred."""
    key = key.split("::", 1)[0]
    if key == "google_campaign_period":
        found = GOOGLE_WINDOW.search("\n".join(_peek(path, 3)))
        if found:
            return [_us_date(found.group(1)), _us_date(found.group(2))]
    if key == "apple_daily":
        found = APPLE_WINDOW.findall("\n".join(_peek(path, 5)))
        if len(found) == 2:
            return [_us_date(found[0]), _us_date(found[1])]
    found = WINDOW_IN_NAME.search(path.name)
    return [found.group(1), found.group(2)] if found else None


# ---------------------------------------------------------------- collection

# ------------------------------------------------------- google, platform by platform

def _money(text):
    """Google writes 20.57 as `€20.57` and 5274 as `"5,274"`."""
    cleaned = (text or "").strip().strip('"').replace("€", "").replace(",", "").replace("%", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _google_report(path):
    """Campaign names, totals and window of a Google campaign report."""
    window = window_of("google_campaign_period", path)
    names, totals = [], {"Cost": 0.0, "Clicks": 0.0, "Impr.": 0.0}
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        rows = list(csv.reader(handle))
    header, body = None, []
    for cells in rows:
        if header is None:
            if cells and cells[0].strip() == "Campaign status":
                header = [c.strip() for c in cells]
            continue
        body.append(cells)
    if header is None:
        return [], totals, window
    for cells in body:
        row = dict(zip(header, [c.strip() for c in cells]))
        name = (row.get("Campaign") or "").strip()
        if not name or name.startswith("Total") or (row.get("Campaign status") or "").startswith("Total"):
            continue
        names.append(name)
        for metric in totals:
            value = _money(row.get(metric))
            if value is not None:
                totals[metric] += value
    return names, totals, window


def _google_chart(path, window):
    """Totals of a time-series export, restricted to the campaign report window."""
    totals = {}
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        for row in csv.DictReader(handle):
            day = _loose_date(row.get("Date") or "")
            if window and day and not (window[0] <= day <= window[1]):
                continue
            for metric in ("Cost", "Clicks", "Impr."):
                value = _money(row.get(metric))
                if value is not None:
                    totals[metric] = totals.get(metric, 0.0) + value
    return totals


def _platform_of_report(names):
    """Declared, never inferred: the mapping lives in config.example.json."""
    platforms = {CAMPAIGN_PLATFORM.get(name) for name in names}
    if not names:
        return None, "the report lists no campaign row"
    if None in platforms:
        unknown = sorted(n for n in names if n not in CAMPAIGN_PLATFORM)
        return None, f"campaign not declared in campaign_platform: {', '.join(unknown)}"
    if len(platforms) > 1:
        return None, ("account-level report: it covers " + " + ".join(sorted(platforms))
                      + ". Export one report per platform.")
    return platforms.pop(), None


def resolve_google(pooled, found, ambiguous, rejected):
    """Assign each Google export to a platform: reports by declared campaign, charts by totals.

    A chart export carries no campaign column, so the platform cannot be read off the file.
    What it does carry is the same cost, clicks and impressions the campaign report totals,
    which makes the pairing arithmetic rather than a guess. A chart that matches no report
    is an older download of a different filter and is reported, never used.
    """
    reports = {}
    for path in sorted(pooled.get("google_campaign_period", []), key=lambda p: p.stat().st_mtime):
        names, totals, window = _google_report(path)
        platform, why = _platform_of_report(names)
        if platform is None:
            rejected.append((path, "google_campaign_period", why))
            continue
        reports[platform] = (path, totals, window)
    for platform, (path, _totals, _window) in reports.items():
        found[f"google_campaign_period_{platform}"] = path

    for kind in ("google_daily_clicks", "google_daily_impr"):
        best = {}
        for path in pooled.get(kind, []):
            scores = {}
            for platform, (_report_path, totals, window) in reports.items():
                chart = _google_chart(path, window)
                shared = [m for m in chart if totals.get(m)]
                if not shared:
                    continue
                scores[platform] = max(abs(chart[m] - totals[m]) / totals[m] for m in shared)
            ranked = sorted(scores.items(), key=lambda item: item[1])
            if not ranked or ranked[0][1] > 0.02:
                rejected.append((path, kind, "matches no campaign report total: older download "
                                             "or a different campaign filter"))
                continue
            if len(ranked) > 1 and ranked[1][1] < 0.10:
                ambiguous.append((path, kind, "totals match both platforms: which one is it?"))
                continue
            platform = ranked[0][0]
            previous = best.get(platform)
            if previous is None or path.stat().st_mtime > previous.stat().st_mtime:
                best[platform] = path
        for platform, path in best.items():
            found[f"{kind}_{platform}"] = path


def collect(source_dir):
    """Newest mtime wins per key; Apple keys retain every campaign separately."""
    found, unknown, ambiguous, unused, rejected, not_wired = {}, [], [], [], [], []
    rejected_ad_hoc, pooled = [], {}
    for path in sorted(Path(source_dir).expanduser().glob("*.csv")):
        try:
            key = signature(path)
        except (OSError, UnicodeError, StopIteration):
            key = None
        if key is None:
            unknown.append(path)
            continue
        if key in REJECTED:
            rejected.append((key, path, REJECTED[key]))
            continue
        if key in UNUSED:
            unused.append((key, path))
            continue
        if key == "apple_daily":
            _records, meta = parse_apple_daily(path)
            key = f"apple_daily::{meta['campaign_id']}"
        if key == "af_partners_daily":
            # The app identifier in the download name declares the platform; it is not
            # inferred from campaign names. iOS App Store id vs Android package name.
            if path.name.startswith("id"):
                key = "af_partners_daily_ios"
            elif path.name.startswith("com."):
                key = "af_partners_daily_android"
            else:
                ambiguous.append((path, "af_partners_daily",
                                  "the app identifier is missing from the name: which platform?"))
                continue
        if key.startswith("af_daily_metric"):
            flat = key.startswith("af_daily_metric_flat")
            not_wired.append((key.split("::", 1)[1], path, flat))
            continue
        if key == "af_daily_installs":
            platform, why = disambiguate_installs(path)
            if platform is None:
                # "both paid sources" is a known-bad file, not a question worth asking;
                # only a file with no paid source at all is genuinely undecidable.
                bucket = ambiguous if "only organic" in why else rejected_ad_hoc
                bucket.append((path, "af_daily_installs", why))
                continue
            key = f"af_daily_installs_{platform}"
        if key == "af_credit_used":
            platform, why = disambiguate_installs(path)
            if platform is None:
                ambiguous.append((path, "af_credit_used", why))
                continue
            key = f"af_credit_used_{platform}"
        if key == "af_raw":
            key, why = disambiguate_raw(path)
            if key is None:
                bucket = ambiguous if "mixed" in why else rejected_ad_hoc
                bucket.append((path, "af_raw", why))
                continue
        if key == "meta_daily":
            platform, why = disambiguate_meta(path)
            if platform is None:
                ambiguous.append((path, "meta_daily", why))
                continue
            key = f"meta_daily_{platform}"
        if key in GOOGLE_POOLED:
            # Google exports one chart per campaign filter, so the same key arrives
            # several times. Which platform each file is stays undecided until the
            # campaign reports are read, below.
            pooled.setdefault(key, []).append(path)
            continue
        previous = found.get(key)
        if previous is None or path.stat().st_mtime > previous.stat().st_mtime:
            found[key] = path
    resolve_google(pooled, found, ambiguous, rejected_ad_hoc)
    apple_keys = sorted(key for key in found if key.startswith("apple_daily::"))
    if apple_keys:
        # Compatibility alias for REQUIRED/report callers, never a second staged file.
        found["apple_daily"] = found[apple_keys[0]]
    rejected.extend((key, path, why) for path, key, why in rejected_ad_hoc)
    return found, unknown, ambiguous, unused, rejected, not_wired


DATE_COLUMN = {
    "apple_daily": "Period Start",
    "google_daily_clicks_ios": "Date", "google_daily_impr_ios": "Date",
    "google_daily_clicks_android": "Date", "google_daily_impr_android": "Date",
    "af_daily_installs_ios": "Date", "af_daily_installs_android": "Date",
    "af_credit_used_ios": "Date", "af_credit_used_android": "Date",
    "af_daily_purchase_count": "Date", "manual_apple_cost": "date",
    "manual_events": "date", "manual_revenue": "date",
    "google_play_device_impressions": "Date",
    "google_play_impressions": "Date", "app_store_impressions": "Date",
    "meta_daily_ios": "Reporting starts", "meta_daily_android": "Reporting starts",
}


def _dates_in(path, column):
    """Last date a file actually covers. Formats differ per tool, so parse loosely."""
    values = []
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        rows = csv.reader(handle)
        header, index = None, None
        for cells in rows:
            if header is None:
                if column in [c.strip() for c in cells]:
                    header = [c.strip() for c in cells]
                    index = header.index(column)
                continue
            if index is not None and index < len(cells):
                parsed = _loose_date(cells[index])
                if parsed:
                    values.append(parsed)
    return (min(values), max(values)) if values else None


def _loose_date(text):
    text = text.strip().strip('"')
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%b %d, %Y", "%B %d, %Y",
                "%a, %b %d, %Y", "%a, %B %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def coverage(found, date_end):
    """Which sources stop before date_end — a stale download mixed in with fresh ones."""
    spans, stale = {}, []
    for key, path in found.items():
        column = DATE_COLUMN.get(key.split("::", 1)[0])
        if not column:
            continue
        span = _dates_in(path, column)
        if span is None:
            continue
        spans[key] = span
    for key, span in spans.items():
        if key == "apple_daily" and any(k.startswith("apple_daily::") for k in spans):
            continue
        if span[1] >= date_end:
            continue
        # Apple settles spend a few days late by design; manual_apple_cost exists to
        # cover exactly that tail. Only flag it when the tail is uncovered too.
        if key.split("::", 1)[0] == "apple_daily":
            manual = spans.get("manual_apple_cost")
            if manual and manual[1] >= date_end:
                continue
        stale.append((key, span[1], found[key].name))
    return spans, stale


def google_vintage_conflict(found, date_end):
    """The two Google chart exports must be the same download vintage.

    Google restates cost and conversions: two exports taken days apart disagree on
    the same day, and merging them mixes vintages without any flag downstream.
    """
    pairs = [(f"google_daily_clicks_{platform}", f"google_daily_impr_{platform}")
             for platform in ("ios", "android")]
    pairs = [pair for pair in pairs if set(pair) <= found.keys()]
    if not pairs:
        return []
    def costs(path):
        with path.open(encoding="utf-8-sig", errors="replace") as handle:
            rows = list(csv.DictReader(handle))
        if not rows or "Cost" not in rows[0]:
            return {}          # a clicks-only export carries no cost to compare
        # The day in progress moves between one export and the next; the pipeline drops
        # it anyway, so comparing it would report a conflict that costs nothing.
        return {(row["Date"] or "").strip(): (row.get("Cost") or "").strip() for row in rows
                if (_loose_date(row.get("Date") or "") or "") <= date_end}
    conflicts = []
    for clicks_key, impr_key in pairs:
        clicks, impr = costs(found[clicks_key]), costs(found[impr_key])
        conflicts.extend((day, clicks[day], impr[day])
                         for day in clicks.keys() & impr.keys() if clicks[day] != impr[day])
    return sorted(conflicts)


def google_install_reconciliation(found):
    """Daily Cost / Install-derived counts must equal the period report's Installs."""
    issues = []
    for platform in ("ios", "android"):
        daily_key = f"google_daily_clicks_{platform}"
        period_key = f"google_campaign_period_{platform}"
        if daily_key not in found or period_key not in found:
            continue
        _names, _totals, window = _google_report(found[period_key])
        derived = 0
        with found[daily_key].open(encoding="utf-8-sig", errors="replace") as handle:
            for row in csv.DictReader(handle):
                day = _loose_date(row.get("Date") or "")
                if window and day and not (window[0] <= day <= window[1]):
                    continue
                installs = _money(row.get("Installs"))
                if installs is None:
                    cost = _money(row.get("Cost"))
                    cpi = _money(row.get("Cost / Install"))
                    installs = round(cost / cpi) if cost is not None and cpi else 0
                derived += installs
        with found[period_key].open(encoding="utf-8-sig", errors="replace") as handle:
            rows = list(csv.DictReader(list(handle)[2:]))
        exact = sum(_money(row.get("Installs")) or 0 for row in rows
                    if not (row.get("Campaign status") or "").strip().startswith("Total")
                    and not (row.get("Campaign") or "").startswith("Total"))
        if derived != exact:
            issues.append((platform, derived, exact))
    return issues


def stage(found, staging_dir, dry_run=False):
    """Copy the recognised files into a dated folder under canonical names."""
    staged = {}
    if not dry_run:
        staging_dir.mkdir(parents=True, exist_ok=True)
    for key, path in found.items():
        if key == "apple_daily" and any(k.startswith("apple_daily::") for k in found):
            continue
        target = staging_dir / f"{key.replace('::', '_')}.csv"
        if not dry_run and path.resolve() != target.resolve():
            shutil.copy2(path, target)
        staged[key] = target
    apple_keys = sorted(key for key in staged if key.startswith("apple_daily::"))
    if apple_keys:
        staged["apple_daily"] = staged[apple_keys[0]]
    return staged


# ---------------------------------------------------------------- manifest

def _timezone_of(path):
    """The partners export writes its timezone into the download name."""
    if "Europe_Paris" in path.name:
        return "Europe/Paris"
    return "UTC" if "_UTC" in path.name else "unknown"


def build_manifest(staged, found, run_date, date_end, partners_window=None):
    google_windows = {platform: window_of("google_campaign_period", found[key])
                      for platform in ("ios", "android")
                      for key in [f"google_campaign_period_{platform}"] if key in found}

    template = json.loads((PROJECT / "config.example.json").read_text(encoding="utf-8"))
    config = dict(template)
    config["run_date"] = run_date
    config["date_end"] = date_end
    config["appsflyer_start"] = APPSFLYER_START
    config["sources"] = {
        "apple_daily": [{"path": str(staged[key])}
                        for key in sorted(k for k in staged if k.startswith("apple_daily::"))]
                       or [{"path": str(staged["apple_daily"])}],
        "google_daily": [
            {"paths": [str(staged[f"google_daily_clicks_{platform}"]),
                       str(staged[f"google_daily_impr_{platform}"])],
             "platform": platform}
            for platform in ("ios", "android")
        ],
        "google_campaign_period": [
            {"path": str(staged[f"google_campaign_period_{platform}"]),
             "window": google_windows.get(platform),
             "platform": platform}
            for platform in ("ios", "android")
        ],
        "af_daily_installs": [
            {"path": str(staged["af_daily_installs_ios"]), "platform": "ios", "timezone": "UTC"},
            {"path": str(staged["af_daily_installs_android"]), "platform": "android", "timezone": "UTC"},
        ],
        "af_credit_used": [
            {"path": str(staged["af_credit_used_ios"]), "platform": "ios", "timezone": "UTC"},
            {"path": str(staged["af_credit_used_android"]), "platform": "android", "timezone": "UTC"},
        ],
        "af_partners_daily": [
            {"path": str(staged["af_partners_daily_ios"]), "platform": "ios",
             "timezone": _timezone_of(found["af_partners_daily_ios"])},
            {"path": str(staged["af_partners_daily_android"]), "platform": "android",
             "timezone": _timezone_of(found["af_partners_daily_android"])},
        ],
    }

    # Optional sources land in the manifest only when they were actually supplied: an
    # absent one must read as not_available downstream, never as an empty file.
    optional = config["sources"]
    if "af_partners_period" in staged:
        window = partners_window or window_of("af_partners_period", found["af_partners_period"])
        if window is None:
            raise ClassifyError(
                "af_partners_period carries no dates and its filename was renamed: the "
                "period window cannot be recovered. Re-download without renaming, pass "
                "--partners-window START:END, or drop it — the daily partners report "
                "supersedes it."
            )
        optional["af_partners_period"] = {
            "path": str(staged["af_partners_period"]), "window": window,
            "timezone": _timezone_of(found["af_partners_period"]),
        }
    if "af_daily_purchase_count" in staged:
        optional["af_daily_purchase_count"] = {"path": str(staged["af_daily_purchase_count"])}
    for key, target in (("af_raw_organic_installs", "af_raw_installs"),
                        ("af_raw_organic_events", "af_raw_events")):
        if key in staged:
            optional[target] = [{"path": str(staged[key]), "timezone": "Europe/Paris",
                                 "coverage": "organic only"}]
    for key, target, provenance in (
        ("manual_apple_cost", "manual_cost", "Apple Ads UI, days not yet in the export"),
        ("manual_events", "manual_events", "transcribed from AppsFlyer dashboard charts"),
        ("manual_revenue", "manual_revenue", "transcribed from AppsFlyer revenue chart"),
    ):
        if key in staged:
            optional[target] = {"path": str(staged[key]), "provenance": provenance}
    if META_COST_ESTIMATE.exists() and "manual_cost" not in optional:
        optional["manual_cost"] = {
            "path": str(META_COST_ESTIMATE),
            "provenance": "Meta Ads Manager daily export for iOS; Android manual value retained",
        }
    store_impressions = []
    for key, source, platform in (
        ("google_play_impressions", "Google Play Store", "android"),
        ("app_store_impressions", "App Store", "ios"),
    ):
        if key in staged:
            store_impressions.append({
                "path": str(staged[key]), "source": source, "platform": platform,
                "timezone": "source_default",
            })
    if store_impressions:
        optional["store_impressions"] = store_impressions
    if "google_play_device_impressions" in staged:
        optional["google_play_device_impressions"] = {
            "path": str(staged["google_play_device_impressions"]),
            "timezone": "source_default",
        }
    meta_daily = []
    for platform in ("ios", "android"):
        key = f"meta_daily_{platform}"
        if key in staged:
            meta_daily.append({
                "path": str(staged[key]), "platform": platform,
                "timezone": "account_default",
            })
    if meta_daily:
        optional["meta_daily"] = meta_daily
    if "product_inventories" in staged:
        optional["product_inventories"] = {
            "path": str(staged["product_inventories"]),
            "timezone": "source_timestamp_no_offset",
        }
    return config


# ---------------------------------------------------------------- reporting

def report(found, unknown, ambiguous, unused, rejected, not_wired, missing, spans):
    got = len([key for key in REQUIRED if key in found])
    lines = [f"recognised: {got}/{len(REQUIRED)} required sources, "
             f"{len([k for k in OPTIONAL if k in found])} optional"]
    for key in REQUIRED:
        mark = "ok  " if key in found else "MISS"
        origin = found[key].name if key in found else "—"
        span = spans.get(key)
        covers = f"  [{span[0]} → {span[1]}]" if span else ""
        lines.append(f"  [{mark}] {key:<28} {origin}{covers}")
    for key in OPTIONAL:
        if key in found:
            span = spans.get(key)
            covers = f"  [{span[0]} → {span[1]}]" if span else ""
            lines.append(f"  [opt ] {key:<28} {found[key].name}{covers}")
    for key in sorted(k for k in found if k.startswith("apple_daily::")):
        span = spans.get(key)
        covers = f"  [{span[0]} → {span[1]}]" if span else ""
        lines.append(f"  [ok  ] {key:<28} {found[key].name}{covers}")
    for key, path in unused:
        lines.append(f"  [skip] {key:<27} {path.name}  ({UNUSED[key]})")
    for key, path, why in rejected:
        lines.append(f"  [BAD ] {key:<27} {path.name}  ({why})")
    for metric, path, flat in not_wired:
        note = "  ← NO Media source breakdown: paid and organic cannot be split" if flat else ""
        lines.append(f"  [NEW ] daily metric by source     {metric}{note}")
    for path, key, why in ambiguous:
        lines.append(f"  [ASK ] {key:<28} {path.name}  ({why})")
    if unknown:
        lines.append(f"  [????] {len(unknown)} unrecognised CSV(s) ignored"
                     + (f", most recent: {max(unknown, key=lambda p: p.stat().st_mtime).name}"
                        if unknown else ""))
    if missing:
        lines.append("")
        lines.append("STOP — missing required sources: " + ", ".join(missing))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="source_dir", default="~/Downloads")
    parser.add_argument("--date-end", default=None, help="default: yesterday")
    parser.add_argument("--run-date", default=None, help="default: today")
    parser.add_argument("--partners-window", default=None, metavar="START:END",
                        help="only when the partners export was renamed and its window is lost")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    partners_window = args.partners_window.split(":") if args.partners_window else None

    run_date = args.run_date or date.today().isoformat()
    date_end = args.date_end or (date.fromisoformat(run_date) - timedelta(days=1)).isoformat()

    found, unknown, ambiguous, unused, rejected, not_wired = collect(args.source_dir)
    missing = [key for key in REQUIRED if key not in found]
    spans, stale = coverage(found, date_end)
    print(report(found, unknown, ambiguous, unused, rejected, not_wired, missing, spans))

    conflicts = google_vintage_conflict(found, date_end)
    install_issues = google_install_reconciliation(found)
    if stale or conflicts or rejected:
        print("")
    for key, last, name in stale:
        print(f"STALE     {key} stops at {last}, before date_end {date_end} — {name}")
    if conflicts:
        print(f"CONFLICT  the two Google chart exports disagree on {len(conflicts)} day(s): "
              "they are different download vintages, not two column sets.")
        for day, left, right in conflicts[:5]:
            print(f"            {day}  clicks-export {left}  vs  impr-export {right}")
        print("            Re-export both from the same screen in one go.")
    for platform, daily, period in install_issues:
        print(f"CONFLICT  Google {platform} daily installs resolve to {daily}, "
              f"but the campaign report says {period}.")
    # A rejected file never blocks: it is a download we correctly refuse to use, and if
    # refusing it left a real gap the missing-source check has already fired.
    if missing or ambiguous or conflicts or install_issues:
        return 1

    staging_dir = STAGING_ROOT / run_date
    staged = stage(found, staging_dir, dry_run=args.dry_run)
    try:
        manifest = build_manifest(staged, found, run_date, date_end, partners_window)
    except ClassifyError as error:
        print(f"\nSTOP — {error}")
        return 1
    manifest_path = PROJECT / ".tmp" / "manifest.local.json"
    if not args.dry_run:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"\nstaged in {staging_dir}")
    print(f"manifest  {manifest_path}")
    print(f"run_date {run_date} · date_end {date_end} · exports expected from {EXPORT_START}")
    windows = {}
    partners = manifest["sources"].get("af_partners_period")
    if partners:
        windows["af_partners_period"] = partners["window"]
    for entry in manifest["sources"].get("google_campaign_period", []):
        windows[f"google_campaign_period::{entry['platform']}"] = entry["window"]
    for key, window in windows.items():
        print(f"window    {key}: {window[0]} → {window[1]}" if window
              else f"window    {key}: UNKNOWN")
    google_windows = {tuple(window) for key, window in windows.items()
                      if key.startswith("google_campaign_period") and window}
    if len(google_windows) > 1:
        print("WARNING   the Google campaign reports cover different windows — iOS and "
              "Android totals are not comparable")
    partners_window_value = windows.get("af_partners_period")
    if partners_window_value and google_windows and tuple(partners_window_value) not in google_windows:
        print("WARNING   the two period tables cover different windows — their totals "
              "are not comparable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
