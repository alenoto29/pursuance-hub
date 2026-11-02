"""Daily paid table: native cost + AppsFlyer attribution/events, merged by hand (no ROI360).

All logic lives here; 00_ingest.py .. 03_render.py are thin wrappers.
Rules that the tests defend:
  - a division by zero or by a missing denominator yields None, never 0
  - a source that was not supplied is `not_available`, never zero performance
  - media_source_raw is preserved verbatim; channel_display is derived
  - nothing is inferred silently: every inference leaves a flag on the row
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
TMP = ROOT / ".tmp"
OUT = ROOT / "outputs"

FORBIDDEN = ("appsflyer id", "customer user id", "advertising id", "idfa", "idfv",
             "imei", "android id", "ip address")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
EVENTS = ("af_complete_registration", "credit_used", "af_purchase")
PAID_CHANNELS = ("Apple Ads", "Google App Campaigns", "Meta")
STORE_IMPRESSION_SOURCES = {
    "Google Play Store": "android",
    "App Store": "ios",
}
EXCLUDED_MEDIA_SOURCES = frozenset({"internal", "1", "appsflyer_sdk_test_int"})
NO_CAMPAIGN = "__no_campaign__"


class InputError(ValueError):
    pass


# ---------------------------------------------------------------- primitives

def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("currency", "run_date", "catalogue", "thresholds", "sources"):
        if key not in config:
            raise InputError(f"config missing required field: {key}")
    if config["currency"] != "EUR":
        raise InputError("config currency must be EUR")
    return config


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def read_checkpoint(name, produced_by):
    path = TMP / name
    if not path.exists():
        raise InputError(f"missing checkpoint {name}; run {produced_by} first")
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(path):
    p = Path(path)
    if not p.exists():
        raise InputError(f"source does not exist: {p}")
    return {"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")}


def read_lines(path):
    raw = Path(path).read_bytes()
    for encoding in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            return raw.decode(encoding).splitlines()
        except UnicodeError:
            continue
    raise InputError(f"cannot decode file: {path}")


def read_table(path, header_startswith=None):
    """CSV reader tolerant of the preamble rows that Apple and Google put above the header."""
    lines = read_lines(path)
    start = 0
    if header_startswith:
        start = next((i for i, line in enumerate(lines) if line.lstrip('"').startswith(header_startswith)), None)
        if start is None:
            raise InputError(f"{Path(path).name}: header starting with {header_startswith!r} not found")
    rows = list(csv.DictReader(lines[start:]))
    return [r for r in rows if any((v or "").strip() for v in r.values())]


def require(row, fields, label):
    missing = [f for f in fields if f not in row]
    if missing:
        raise InputError(f"{label} missing columns: {', '.join(missing)}")


def num(value, field="value"):
    """EUR/percent/thousand-separated text -> float. Missing or N/A -> None (never 0)."""
    if value is None:
        return None
    text = str(value).strip().replace("€", "").replace("%", "").replace(",", "").replace("\xa0", "").strip()
    if text in ("", "--", "-", "—", "N/A", "n/a", "None", "null"):
        return None
    try:
        return float(text)
    except ValueError:
        raise InputError(f"invalid numeric {field}: {value!r}")


def num0(value, field="value"):
    """Same as num() but a measured blank counts as a measured zero (native delivery grids)."""
    parsed = num(value, field)
    return 0.0 if parsed is None else parsed


DATE_FORMATS = ("%Y-%m-%d", "%b %d, %Y", "%d/%m/%Y", "%m/%d/%Y", "%m/%d/%y",
                "%Y-%m-%d %H:%M:%S")


def parse_date(value, field="date"):
    if value in (None, ""):
        raise InputError(f"empty {field}")
    text = str(value).strip().strip('"')
    text = re.sub(r"^[A-Za-z]{3}, ", "", text)  # "Mon, Jul 27, 2026"
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text[:19] if fmt.endswith("%S") else text, fmt).date().isoformat()
        except ValueError:
            continue
    raise InputError(f"invalid {field}: {value!r}")


def safe_div(a, b, digits=4):
    if a is None or not b:
        return None
    return round(a / b, digits)


def channel_display(media_source):
    """Derived only. media_source_raw is never rewritten."""
    m = (media_source or "").strip().lower()
    if m in ("", "organic", "seo"):
        return "Organic", False
    if "apple" in m or "search ads" in m:
        return "Apple Ads", True
    if "google" in m or "adwords" in m:
        return "Google App Campaigns", True
    if m in ("meta", "facebook", "instagram", "facebook ads"):
        return "Meta", True
    return (media_source or "").strip(), False


def excluded_media_source(media_source):
    """Explicit source exclusion; the raw value is checked, never rewritten."""
    return (media_source or "").strip().casefold() in EXCLUDED_MEDIA_SOURCES


def campaign_key(campaign_id, campaign_name, aliases):
    """Campaign ID when present, else the normalized name. Aliases fold ID/name variants together."""
    for candidate in (campaign_id, campaign_name):
        text = (candidate or "").strip()
        if not text or text.lower() in ("none", "n/a"):
            continue
        normalized = re.sub(r"\s+", " ", text).casefold()
        return aliases.get(text, aliases.get(normalized, normalized))
    return NO_CAMPAIGN


def catalogue_credits(revenue, catalogue):
    if revenue is None:
        return None, False
    for price, credits in catalogue.items():
        if abs(float(price) - revenue) < 0.01:
            return int(credits), False
    return None, True


# ------------------------------------------------------------------ parsers

def parse_apple_daily(path):
    """Apple Ads 'Campaign <id> date Report': preamble carries campaign id/name/timezone."""
    lines = read_lines(path)
    head = "\n".join(lines[:8])
    if any(re.match(r'^\s*"?Ad Group:', line) for line in lines):
        raise InputError(f"{Path(path).name}: Apple ad-group report is not campaign daily delivery")
    match = re.search(r"Campaign:\s*(.+?)\s*\(ID:\s*(\d+)\)", head)
    if not match:
        raise InputError(f"{Path(path).name}: campaign name/ID header not found")
    name, campaign_id = match.group(1), match.group(2)
    tz_match = re.search(r"Time Zone:\s*(\S+)", head)
    rows = read_table(path, header_startswith="Period Start")
    if rows:
        require(rows[0], ("Period Start", "Spend", "Impressions", "Taps", "Installs (Total)"), "apple_daily")
    records = []
    for row in rows:
        day = parse_date(row["Period Start"], "apple date")
        if row.get("Period Final") and parse_date(row["Period Final"], "apple period final") != day:
            raise InputError(f"{Path(path).name}: Apple report must be daily (Period Start != Period Final)")
        records.append({
            "date": day,
            "platform": "ios", "channel": "Apple Ads",
            "campaign_id": campaign_id, "campaign_name": name,
            "spend": num0(row["Spend"], "apple spend"),
            "impressions": num0(row["Impressions"]), "clicks": num0(row["Taps"]),
            "installs_native": num0(row["Installs (Total)"]),
            "cost_grain": "campaign_day",
            "timezone": (tz_match.group(1) if tz_match else "unknown"),
        })
    return records, {"campaign_id": campaign_id, "campaign_name": name,
                     "timezone": tz_match.group(1) if tz_match else "unknown"}


def parse_google_daily(paths, platform_declared):
    """Google Ads time-series chart export: one row per day, account level (no campaign column)."""
    merged = {}
    for path in paths:
        for row in read_table(path, header_startswith="Date"):
            require(row, ("Date",), "google_daily")
            day = parse_date(row["Date"], "google date")
            record = merged.setdefault(day, {
                "date": day, "platform": platform_declared, "channel": "Google App Campaigns",
                "campaign_id": None, "campaign_name": None,
                "spend": None, "impressions": None, "clicks": None, "installs_native": None,
                "cost_per_install": None, "cost_grain": "account_day",
                "timezone": "account_default", "source_flags": [],
            })
            for column, field in (("Cost", "spend"), ("Impr.", "impressions"),
                                  ("Clicks", "clicks"), ("Installs", "installs_native"),
                                  ("Cost / Install", "cost_per_install")):
                if column in row:
                    value = num(row[column], f"google {column}")
                    if value is not None:
                        record[field] = value
    for record in merged.values():
        # `Conversions` is not an install metric: on Android it includes in-app
        # actions. When the daily chart omits Installs, its explicit Cost / Install
        # metric reconstructs the integer count and is checked against the exact
        # campaign-period install total by the update workflow.
        if record["installs_native"] is None:
            spend = record["spend"]
            cpi = record.pop("cost_per_install")
            if spend == 0:
                record["installs_native"] = 0.0
            elif spend is not None and cpi:
                record["installs_native"] = float(round(spend / cpi))
                record["source_flags"].append("installs_derived_from_cost_per_install")
            elif spend is not None:
                record["installs_native"] = 0.0
        else:
            record.pop("cost_per_install")
    return sorted(merged.values(), key=lambda r: r["date"])


def parse_google_campaign_period(path, campaign_platform, window, platform_declared=None):
    """Google Ads campaign report: campaign level, but aggregated over the whole export window."""
    rows = read_table(path, header_startswith="Campaign status")
    records = []
    for row in rows:
        name = (row.get("Campaign") or "").strip()
        if not name or (row.get("Campaign status") or "").startswith("Total") or name.startswith("Total"):
            continue
        platform = platform_declared or campaign_platform.get(name)
        records.append({
            "period_start": window[0], "period_end": window[1],
            "platform": platform or "unknown", "channel": "Google App Campaigns",
            "campaign_id": None, "campaign_name": name,
            "spend": num(row.get("Cost"), "google cost"),
            "installs_native": num(row.get("Installs")),
            "conversions": num(row.get("Conversions")),
            "cost_grain": "campaign_period",
            "platform_declared": bool(platform),
        })
    return records


def parse_af_daily_installs(path, platform_declared):
    """AppsFlyer dashboard column export: media source x date x installs (no campaign dimension)."""
    rows = read_table(path, header_startswith="Media source")
    if rows:
        require(rows[0], ("Media source", "Date"), "af_daily_installs")
        metric = next((name for name in ("Installs appsflyer", "Installs ssot") if name in rows[0]), None)
        if metric is None:
            raise InputError("af_daily_installs missing install metric: Installs appsflyer or Installs ssot")
    else:
        metric = "Installs appsflyer"
    records = []
    for row in rows:
        installs = num(row.get(metric))
        if installs is None:
            continue
        records.append({"date": parse_date(row["Date"], "af date"), "platform": platform_declared,
                        "media_source_raw": row["Media source"], "installs_af": installs})
    return records


def parse_af_credit_used(path, platform_declared):
    """AppsFlyer widget: credit_used event count by activity date and media source."""
    if platform_declared not in ("ios", "android"):
        raise InputError(
            f"af_credit_used platform must be ios or android, got {platform_declared!r}"
        )
    rows = read_table(path, header_startswith="Media source")
    if not rows:
        return []
    require(rows[0], ("Media source", "Date"), "af_credit_used")
    metric_columns = [
        column for column in rows[0]
        if "appsflyer credit_used" in column.strip().casefold()
    ]
    if len(metric_columns) != 1:
        raise InputError(
            "af_credit_used requires exactly one AppsFlyer credit_used count column"
        )
    metric = metric_columns[0]
    records = []
    for row in rows:
        count = num(row.get(metric), "AppsFlyer credit_used count")
        if count is None:
            continue
        if count < 0 or not count.is_integer():
            raise InputError(f"af_credit_used count must be a non-negative integer: {count}")
        records.append({
            "date": parse_date(row["Date"], "af_credit_used date"),
            "platform": platform_declared,
            "media_source_raw": row["Media source"],
            "credit_used_observed": int(count),
        })
    return records


def parse_af_partners(path, aliases, catalogue):
    """AppsFlyer partners report: campaign level, whole-window totals, all three events."""
    rows = read_table(path, header_startswith="Agency/PMD")
    if rows:
        require(rows[0], ("Media Source (pid)", "Campaign (c)", "Installs"), "af_partners")
    records = []
    for row in rows:
        source = row["Media Source (pid)"]
        display, is_paid = channel_display(source)
        record = {
            "media_source_raw": source, "channel": display, "is_paid": is_paid,
            "campaign_raw": row["Campaign (c)"],
            "campaign_key": campaign_key(None, row["Campaign (c)"], aliases),
            "impressions": num(row.get("Impressions")), "clicks": num(row.get("Clicks")),
            "installs_af": num(row.get("Installs")),
            "revenue_eur": num(row.get("Total Revenue")),
            "cost_appsflyer_side": num(row.get("Total Cost")),
        }
        for event in EVENTS:
            record[f"{event}_users"] = num(row.get(f"{event} (Unique users)"))
            record[f"{event}_events"] = num(row.get(f"{event} (Event counter)"))
        purchase_revenue = num(row.get("af_purchase (Sales in EUR)"))
        record["purchase_revenue_eur"] = purchase_revenue
        credits, mismatch = (catalogue_credits(purchase_revenue, catalogue)
                             if purchase_revenue and record["af_purchase_events"] == 1 else (None, False))
        record["purchased_credits_if_single"] = credits
        record["catalogue_mismatch"] = mismatch
        records.append(record)
    return records


def partners_metric_coverage(path, metric_windows=None):
    """Inclusive platform-independent windows for one Partners file.

    Explicit per-metric windows override header-based file-span inference. An empty
    declared list means unmeasured. Revenue uses the canonical key revenue_eur.
    """
    rows = read_table(path, header_startswith="Date")
    dates = sorted(parse_date(row["Date"]) for row in rows)
    columns = rows[0] if rows else {}
    coverage = {}
    declared = metric_windows or {}
    for metric in (*EVENTS, "revenue_eur"):
        available = ("Total Revenue" in columns if metric == "revenue_eur" else
                     any(f"{metric} ({suffix})" in columns for suffix in ("Unique users", "Event counter")))
        windows = declared.get(metric, [[dates[0], dates[-1]]] if dates and available else [])
        parsed = []
        for window in windows:
            if not isinstance(window, (list, tuple)) or len(window) != 2:
                raise InputError(f"metric_windows.{metric} requires [start, end] intervals")
            start, end = map(parse_date, window)
            if start > end:
                raise InputError(f"metric_windows.{metric} starts after its end")
            parsed.append([start, end])
        coverage[metric] = {"windows": sorted(parsed),
                            "basis": "declared" if metric in declared else "inferred_file_span"}
    return coverage


def metric_is_covered(coverage, platform, metric, day):
    return any(start <= day <= end for start, end in
               coverage.get(platform, {}).get(metric, {}).get("windows", []))


def parse_af_partners_daily(path, platform_declared, aliases, catalogue, metric_windows=None):
    """Partners report WITH a Date column: day x media source x campaign, one file per platform.

    Same shape as the period report but daily, and it reaches the paid channels the raw
    export cannot. Measured against the activity-days dashboard export the daily totals
    match (197 vs 200 over five weeks), so these rows sit on ACTIVITY dates like the rest
    of the table — not on attribution dates the way the transcribed charts did.

    Platform is declared in the manifest, never read off a campaign name. Column sets
    differ between platforms: an event with no columns at all is not_available, not zero.
    """
    rows = read_table(path, header_startswith="Date")
    if rows:
        require(rows[0], ("Date", "Media Source (pid)", "Campaign (c)", "Installs"), "af_partners_daily")
    records = []
    coverage = {platform_declared: partners_metric_coverage(path, metric_windows)}
    for row in rows:
        source = row["Media Source (pid)"]
        display, is_paid = channel_display(source)
        record = {
            "date": parse_date(row["Date"], "af partners daily date"),
            "platform": platform_declared,
            "media_source_raw": source, "channel": display, "is_paid": is_paid,
            "campaign_raw": row["Campaign (c)"],
            "campaign_key": campaign_key(None, row["Campaign (c)"], aliases),
            "impressions": num(row.get("Impressions")), "clicks": num(row.get("Clicks")),
            "installs_af": num(row.get("Installs")),
            "revenue_eur": num(row.get("Total Revenue")),
        }
        for event in EVENTS:
            users_column = f"{event} (Unique users)"
            counter_column = f"{event} (Event counter)"
            covered = metric_is_covered(coverage, platform_declared, event, record["date"])
            record[f"{event}_users"] = num0(row[users_column]) if covered and users_column in row else None
            record[f"{event}_events"] = num0(row[counter_column]) if covered and counter_column in row else None
        if not metric_is_covered(coverage, platform_declared, "revenue_eur", record["date"]):
            record["revenue_eur"] = None
        purchase_revenue = num(row.get("af_purchase (Sales in EUR)"))
        # Aggregate sales are a bundle price only when exactly one purchase is measured.
        single_purchase = record["af_purchase_events"] == 1
        credits, mismatch = (catalogue_credits(purchase_revenue, catalogue)
                             if purchase_revenue and single_purchase else (None, False))
        if record["af_purchase_events"] == 0 and purchase_revenue in (None, 0):
            credits = 0
        record["purchased_credits"] = credits
        record["catalogue_mismatch"] = mismatch
        # AppsFlyer sometimes emits empty sentinel rows with the literal strings
        # `None`/`None`. They are not an acquisition source and only create a fake
        # dashboard filter. Preserve any non-zero row for investigation.
        measured = [record["installs_af"], record["revenue_eur"]]
        for event in EVENTS:
            measured.extend((record[f"{event}_users"], record[f"{event}_events"]))
        if (source.strip().casefold() == "none"
                and row["Campaign (c)"].strip().casefold() == "none"
                and all(value in (None, 0) for value in measured)):
            continue
        records.append(record)
    return records


def parse_store_impressions(path, source_declared, platform_declared):
    """Strict daily-total contract for Google Play/App Store discovery impressions.

    Store exports have a different grain from paid campaign rows, so they stay in a
    separate dataset. Clicks, visitors and page views are deliberately not accepted as
    aliases for impressions.
    """
    expected_platform = STORE_IMPRESSION_SOURCES.get(source_declared)
    if expected_platform is None:
        raise InputError(f"store_impressions unknown source: {source_declared!r}")
    if platform_declared != expected_platform:
        raise InputError(
            f"store_impressions {source_declared} must declare platform {expected_platform}"
        )
    rows = read_table(path, header_startswith="Date")
    if not rows:
        return []
    columns = set(rows[0])
    wrong_metrics = {
        "Unique user install clicks", "Store listing visitors", "Product Page Views",
        "Device impressions", "User impressions",
    }
    found_wrong = sorted(columns & wrong_metrics)
    metric = next((name for name in ("Total impressions", "Impressions", "impressions")
                   if name in columns), None)
    split_metrics = sorted(
        name for name in columns
        if name.startswith("Total impressions (Per interval, Daily):")
    )
    date_column = "Date" if "Date" in columns else ("date" if "date" in columns else None)
    if metric is None and not split_metrics:
        detail = f"; found wrong metric(s): {', '.join(found_wrong)}" if found_wrong else ""
        raise InputError(f"store_impressions requires Total impressions/Impressions{detail}")
    if date_column is None:
        raise InputError("store_impressions missing Date column")
    unsupported_dimensions = columns & {
        "Traffic source", "Country/region", "Country", "Search term", "UTM source",
        "UTM campaign", "Page Type", "Source Type",
    }
    if unsupported_dimensions:
        raise InputError(
            "store_impressions must be a daily total without breakdown columns: "
            + ", ".join(sorted(unsupported_dimensions))
        )
    parsed = []
    for row in rows:
        raw_date = row[date_column].strip()
        try:
            day = datetime.strptime(raw_date, "%m/%d/%Y").date().isoformat()
        except ValueError:
            day = parse_date(raw_date, "store impression date")
        parsed.append({
            "date": day,
            "source_display": source_declared,
            "platform": platform_declared,
            "impressions": (
                num0(row[metric], "store impressions") if metric
                else sum(num0(row[name], f"store impressions: {name}") for name in split_metrics)
            ),
        })
    return parsed


def parse_google_play_device_impressions(path):
    """Daily unique devices per traffic source; sources must never be added together."""
    rows = read_table(path, header_startswith="Date")
    if not rows:
        return []
    prefix = "Device impressions (Per interval, Daily): "
    columns = set(rows[0])
    metrics = sorted(name for name in columns if name.startswith(prefix))
    if not metrics or columns - {"Date", "Notes", *metrics}:
        raise InputError("Google Play device reach requires daily Device impressions components only")
    records = []
    seen = set()
    for row in rows:
        raw_date = row["Date"].strip()
        try:
            day = datetime.strptime(raw_date, "%m/%d/%Y").date().isoformat()
        except ValueError:
            day = parse_date(raw_date, "Google Play device reach date")
        if day in seen:
            raise InputError(f"Duplicate Google Play device reach date: {day}")
        seen.add(day)
        for metric in metrics:
            records.append({
                "date": day, "platform": "android",
                "source_display": "Google Play Store",
                "traffic_source": metric[len(prefix):],
                "device_impressions": num(row[metric], "device impressions"),
            })
    return records


def parse_meta_daily(path, platform_declared):
    """Aggregate Meta's device-grain export to campaign × day.

    The platform is declared in the manifest because device labels are not a stable OS
    contract. Results are deliberately ignored: their indicator is blank in the current
    export and cannot be treated as installs.
    """
    if platform_declared not in ("ios", "android"):
        raise InputError("meta_daily must declare platform ios or android")
    rows = read_table(path, header_startswith="Reporting starts")
    if not rows:
        return []
    require(rows[0], ("Reporting starts", "Reporting ends", "Campaign name",
                      "Amount spent (EUR)", "Impressions", "Link clicks"), "meta_daily")
    buckets = defaultdict(lambda: {"spend": 0.0, "impressions": 0.0, "clicks": 0.0})
    for row in rows:
        start = parse_date(row["Reporting starts"], "Meta reporting date")
        end = parse_date(row["Reporting ends"], "Meta reporting end")
        if start != end:
            raise InputError("meta_daily requires one-day rows")
        key = (start, row["Campaign name"].strip())
        buckets[key]["spend"] += num0(row["Amount spent (EUR)"], "Meta spend")
        buckets[key]["impressions"] += num0(row["Impressions"], "Meta impressions")
        buckets[key]["clicks"] += num0(row["Link clicks"], "Meta link clicks")
    return [{
        "date": day, "platform": platform_declared, "channel": "Meta",
        "campaign_id": None, "campaign_name": campaign,
        "spend": round(values["spend"], 6),
        "impressions": values["impressions"], "clicks": values["clicks"],
        "installs_native": None, "cost_grain": "campaign_day", "timezone": "account_default",
        "manual": False, "source_flags": ["delivery_from_meta_native_export"],
    } for (day, campaign), values in sorted(buckets.items())]


def parse_product_inventories(path):
    """Aggregate BigQuery inventory snapshots without leaking IDs into outputs.

    One inventory is created on its earliest `created_at`. A completed signature is the
    earliest snapshot whose status is `finalized`, dated by that snapshot's `updated_at`.
    Each owner is counted once on their earliest completed signature across inventories.
    `signing` is intentionally not a completed signature. Historical events survive a
    later deletion flag. Inventories with no owner_id in any snapshot are not user-created
    (from 2026-10-19, never-finalized drafts) and are not counted as created.
    """
    rows = read_table(path, header_startswith="id")
    if not rows:
        return []
    require(rows[0], ("id", "owner_id", "status", "deleted", "created_at", "updated_at",
                      "processingDate"), "product_inventories")
    by_id = defaultdict(list)
    for row in rows:
        if not row["id"].strip():
            raise InputError("product_inventories contains an empty id")
        by_id[row["id"]].append(row)

    daily = defaultdict(lambda: {
        "inventories_created": 0,
        "inventories_signed": 0,
        "first_time_signed_users": 0,
    })
    first_signed_by_owner = {}
    for versions in by_id.values():
        owner_ids = {row["owner_id"].strip() for row in versions if row["owner_id"].strip()}
        finalized = [row for row in versions
                     if row["status"].strip().casefold() == "finalized" and row["updated_at"]]
        if owner_ids:
            created_at = min(row["created_at"] for row in versions if row["created_at"])
            daily[parse_date(created_at.replace("T", " "), "inventory created_at")]["inventories_created"] += 1
        if finalized:
            signed_at = min(row["updated_at"] for row in finalized)
            signed_date = parse_date(signed_at.replace("T", " "), "inventory finalized updated_at")
            daily[signed_date]["inventories_signed"] += 1
            if not owner_ids:
                raise InputError("product_inventories contains a finalized inventory without owner_id")
            if len(owner_ids) > 1:
                raise InputError("product_inventories contains one inventory with multiple owner_id values")
            owner_id = next(iter(owner_ids))
            if owner_id not in first_signed_by_owner or signed_at < first_signed_by_owner[owner_id]:
                first_signed_by_owner[owner_id] = signed_at
    for signed_at in first_signed_by_owner.values():
        signed_date = parse_date(signed_at.replace("T", " "), "owner first finalized updated_at")
        daily[signed_date]["first_time_signed_users"] += 1
    coverage_start = min(daily)
    processing_dates = [
        parse_date(row["processingDate"].replace("T", " ").replace("Z", ""),
                   "inventory processingDate")
        for row in rows if row["processingDate"]
    ]
    coverage_end = max(processing_dates) if processing_dates else max(daily)
    result = []
    cursor = datetime.fromisoformat(coverage_start).date()
    end = datetime.fromisoformat(coverage_end).date()
    while cursor <= end:
        day = cursor.isoformat()
        result.append({"date": day, **daily[day]})
        cursor += timedelta(days=1)
    return result


USER_AF_FIELDS = ("af_id", "af_status", "af_media_source", "af_campaign", "af_install_time")
CAMPAIGN_ATTRIBUTION_START = "2026-10-21"


def _day(value, field):
    return parse_date(value.replace("T", " ").replace("Z", ""), field)


def parse_campaign_attribution(users_path, inventories_path, start):
    """Aggregate BigQuery users' AppsFlyer columns with their owners' inventories.

    Output grain: activity day × (af_status, af_media_source, af_campaign). The device
    identifier af_id is only tested for presence: no user, owner, inventory or device
    identifier leaves this function. Each user takes the AppsFlyer values of its latest
    attributed snapshot. An owner absent from users counts as unattributed. Inventories
    follow parse_product_inventories: created on the earliest created_at, signed on the
    earliest finalized updated_at. Days before `start` are never aggregated.
    """
    unavailable = {"status": "not_available", "window": None, "groups": [], "coverage_rows": []}
    user_rows = read_table(users_path, header_startswith="id")
    if not user_rows or any(field not in user_rows[0] for field in USER_AF_FIELDS):
        return {**unavailable, "reason": "users_export_without_appsflyer_columns"}
    require(user_rows[0], ("id", "created_at", "processingDate"), "product_users")
    inventory_rows = read_table(inventories_path, header_startswith="id")
    if inventory_rows:
        require(inventory_rows[0], ("id", "owner_id", "status", "created_at", "updated_at",
                                    "processingDate"), "product_inventories")
    ends = [max(_day(row["processingDate"], "processingDate") for row in rows if row["processingDate"])
            for rows in (user_rows, inventory_rows) if rows]
    end = min(ends) if len(ends) == 2 else None
    if end is None or end < start:
        return {**unavailable, "reason": "no_days_since_attribution_start"}

    registered, attribution, with_af_id = {}, {}, set()
    for row in user_rows:
        uid = row["id"].strip()
        if not uid:
            raise InputError("product_users contains an empty id")
        if row["created_at"] and (uid not in registered or row["created_at"] < registered[uid]):
            registered[uid] = row["created_at"]
        if row["af_id"].strip():
            with_af_id.add(uid)
        if not (row["af_status"].strip() or row["af_id"].strip()):
            continue
        version = (row["processingDate"], row["updated_at"] or "")
        if uid not in attribution or version > attribution[uid][0]:
            attribution[uid] = (version, (row["af_status"].strip() or None,
                                          row["af_media_source"].strip() or None,
                                          row["af_campaign"].strip() or None))
    unattributed = (None, None, None)

    def group_of(uid):
        return attribution[uid][1] if uid in attribution else unattributed

    groups = defaultdict(lambda: {"new_users": 0, "inventories_created": 0, "inventories_signed": 0})
    coverage = defaultdict(lambda: {"new_users": 0, "new_users_with_af_id": 0})
    for uid, created_at in registered.items():
        day = _day(created_at, "user created_at")
        if start <= day <= end:
            groups[(day, *group_of(uid))]["new_users"] += 1
            coverage[day]["new_users"] += 1
            if uid in with_af_id:
                coverage[day]["new_users_with_af_id"] += 1

    by_id = defaultdict(list)
    for row in inventory_rows:
        by_id[row["id"]].append(row)
    for versions in by_id.values():
        owners = {row["owner_id"].strip() for row in versions if row["owner_id"].strip()}
        if not owners:
            continue  # not user-created: excluded like in parse_product_inventories
        owner = next(iter(owners)) if len(owners) == 1 else None
        created = _day(min(row["created_at"] for row in versions if row["created_at"]),
                       "inventory created_at")
        if start <= created <= end:
            groups[(created, *group_of(owner))]["inventories_created"] += 1
        finalized = [row["updated_at"] for row in versions
                     if row["status"].strip().casefold() == "finalized" and row["updated_at"]]
        if finalized:
            signed = _day(min(finalized), "inventory finalized updated_at")
            if start <= signed <= end:
                groups[(signed, *group_of(owner))]["inventories_signed"] += 1

    coverage_rows = []
    cursor, last = datetime.fromisoformat(start).date(), datetime.fromisoformat(end).date()
    while cursor <= last:
        day = cursor.isoformat()
        coverage_rows.append({"date": day, **coverage[day]})
        cursor += timedelta(days=1)
    return {
        "status": "available", "reason": None, "window": [start, end],
        "groups": [{"date": day, "af_status": status, "media_source_raw": source,
                    "campaign_raw": campaign, **values}
                   for (day, status, source, campaign), values in sorted(
                       groups.items(), key=lambda item: tuple(str(part) for part in item[0]))],
        "coverage_rows": coverage_rows,
    }


def parse_manual_cost(path):
    """Hand-entered cost rows for days the platform export does not cover yet."""
    rows = read_table(path, header_startswith="date")
    records = []
    for row in rows:
        require(row, ("date", "channel", "platform", "spend_eur"), "manual_cost")
        source_flags = ["cost_from_manual_source"]
        source_flags.extend(flag.strip() for flag in (row.get("flags") or "").split(";") if flag.strip())
        records.append({
            "date": parse_date(row["date"], "manual cost date"),
            "platform": row["platform"], "channel": row["channel"],
            "campaign_id": row.get("campaign_id") or None, "campaign_name": row.get("campaign_name") or None,
            "spend": num(row["spend_eur"], "manual spend"),
            "impressions": num(row.get("impressions")), "clicks": num(row.get("clicks")),
            "installs_native": num(row.get("installs_native")),
            "cost_grain": "campaign_day", "timezone": "manual", "manual": True,
            "source_flags": source_flags,
        })
    return records


def parse_manual_events(path):
    """Unique users per day/source/event, transcribed from the AppsFlyer dashboard charts.

    These charts plot ATTRIBUTION dates (the install date of the user), not activity dates.
    The basis travels with the rows so no output can pretend otherwise.
    """
    rows = read_table(path, header_startswith="date")
    records = []
    for row in rows:
        require(row, ("date", "media_source", "event", "unique_users"), "manual_events")
        if row["event"] not in EVENTS:
            raise InputError(f"manual_events: unknown event {row['event']!r}")
        records.append({"date": parse_date(row["date"], "manual event date"),
                        "media_source_raw": row["media_source"], "event": row["event"],
                        "users": num(row["unique_users"], "manual users"), "basis": "attribution_date"})
    return records


def parse_manual_revenue(path):
    rows = read_table(path, header_startswith="date")
    records = []
    for row in rows:
        require(row, ("date", "media_source", "revenue_eur"), "manual_revenue")
        records.append({"date": parse_date(row["date"], "manual revenue date"),
                        "media_source_raw": row["media_source"],
                        "revenue_eur": num(row["revenue_eur"], "manual revenue")})
    return records


def parse_af_purchase_daily(path):
    rows = read_table(path, header_startswith="Date")
    column = next((c for c in (rows[0] if rows else {}) if "af_purchase" in c), None)
    if rows and column is None:
        raise InputError("af_purchase daily export missing an af_purchase count column")
    return [{"date": parse_date(r["Date"], "af purchase date"), "purchase_events": num0(r[column])} for r in rows]


def parse_af_raw(path, kind, catalogue):
    """Raw user-level AppsFlyer export (organic only in the current permission set)."""
    rows = read_table(path)
    required = ("Install Time", "Media Source", "Platform", "Country Code", "AppsFlyer ID")
    if kind == "events":
        required += ("Event Time", "Event Name", "Event Revenue EUR")
    if rows:
        require(rows[0], required, f"af_raw_{kind}")
    records = []
    for row in rows:
        base = {"user_id": row["AppsFlyer ID"], "media_source_raw": row["Media Source"],
                "platform": (row["Platform"] or "").lower(), "country": row["Country Code"],
                "campaign_raw": row.get("Campaign") or "", "campaign_id": row.get("Campaign ID") or ""}
        if kind == "installs":
            base["date"] = parse_date(row["Install Time"], "install time")
        else:
            revenue = num(row["Event Revenue EUR"])
            credits, mismatch = catalogue_credits(revenue, catalogue) if row["Event Name"] == "af_purchase" else (None, False)
            base.update({"date": parse_date(row["Event Time"], "event time"), "event": row["Event Name"],
                         "event_time": row["Event Time"], "revenue_eur": revenue, "credits": credits,
                         "catalogue_mismatch": mismatch})
        records.append(base)
    return records


# ------------------------------------------------------------------- stages

def stage_ingest(config_path):
    config = load_config(config_path)
    sources = config["sources"]
    catalogue = config["catalogue"]
    manifest = {"run_date": config["run_date"], "lineage": {}, "counters": defaultdict(int), "data": {}, "notes": []}

    def lineage(key, path, rows, extra=None):
        manifest["lineage"][key] = {**fingerprint(path), "rows": rows, "status": "ready", **(extra or {})}

    aliases = {}
    apple = sources.get("apple_daily")
    manifest["data"]["apple_daily"] = []
    if apple:
        entries = apple if isinstance(apple, list) else [apple]
        seen = set()
        for entry in entries:
            digest = fingerprint(entry["path"])["sha256"]
            if digest in seen:
                manifest["counters"]["duplicate_files_skipped"] += 1
                continue
            seen.add(digest)
            records, meta = parse_apple_daily(entry["path"])
            aliases[meta["campaign_name"]] = meta["campaign_id"]
            aliases[re.sub(r"\s+", " ", meta["campaign_name"]).casefold()] = meta["campaign_id"]
            manifest["data"]["apple_daily"].extend(records)
            key = f"apple_daily::{meta['campaign_id']}" if isinstance(apple, list) else "apple_daily"
            lineage(key, entry["path"], len(records), {"timezone": meta["timezone"], "campaign": meta})
    else:
        manifest["lineage"]["apple_daily"] = {"status": "not_available"}
        manifest["data"]["apple_daily"] = []
    aliases.update(config.get("campaign_aliases", {}))
    manifest["campaign_aliases"] = aliases

    google_daily = sources.get("google_daily")
    if google_daily:
        # One group per platform: Google exports the chart per campaign filter, so the
        # platform is declared per group instead of once for the whole account.
        groups = google_daily if isinstance(google_daily, list) else [google_daily]
        records = []
        for group in groups:
            platform = group.get("platform", "unknown")
            group_records = parse_google_daily(group["paths"], platform)
            records.extend(group_records)
            for path in group["paths"]:
                lineage(f"google_daily::{Path(path).name}", path, len(group_records),
                        {"platform_declared": platform})
        manifest["data"]["google_daily"] = records
    else:
        manifest["lineage"]["google_daily"] = {"status": "not_available"}
        manifest["data"]["google_daily"] = []

    meta_daily = []
    for entry in sources.get("meta_daily", []):
        records = parse_meta_daily(entry["path"], entry["platform"])
        meta_daily.extend(records)
        lineage(f"meta_daily::{entry['platform']}", entry["path"], len(records),
                {"platform_declared": entry["platform"],
                 "timezone": entry.get("timezone", "account_default")})
    manifest["data"]["meta_daily"] = meta_daily
    if not meta_daily:
        manifest["lineage"]["meta_daily"] = {"status": "not_available"}

    google_period = sources.get("google_campaign_period")
    if google_period:
        entries = google_period if isinstance(google_period, list) else [google_period]
        records = []
        for entry in entries:
            entry_records = parse_google_campaign_period(entry["path"], config.get("campaign_platform", {}),
                                                         entry["window"], entry.get("platform"))
            records.extend(entry_records)
            lineage(f"google_campaign_period::{Path(entry['path']).name}", entry["path"], len(entry_records),
                    {"window": entry["window"], "platform_declared": entry.get("platform") or "from_campaign_map"})
        manifest["data"]["google_campaign_period"] = records
    else:
        manifest["lineage"]["google_campaign_period"] = {"status": "not_available"}
        manifest["data"]["google_campaign_period"] = []

    installs = []
    for entry in sources.get("af_daily_installs", []):
        records = parse_af_daily_installs(entry["path"], entry["platform"])
        installs.extend(records)
        lineage(f"af_daily_installs::{entry['platform']}", entry["path"], len(records),
                {"platform_declared": entry["platform"], "timezone": entry.get("timezone", "unknown")})
    manifest["data"]["af_daily_installs"] = installs
    if not installs:
        manifest["lineage"]["af_daily_installs"] = {"status": "not_available"}

    credit_used = []
    for entry in sources.get("af_credit_used", []):
        records = parse_af_credit_used(entry["path"], entry["platform"])
        credit_used.extend(records)
        lineage(f"af_credit_used::{entry['platform']}", entry["path"], len(records),
                {"platform_declared": entry["platform"],
                 "timezone": entry.get("timezone", "UTC"),
                 "grain": "activity day x media source"})
    manifest["data"]["af_credit_used"] = credit_used
    if not credit_used:
        manifest["lineage"]["af_credit_used"] = {"status": "not_available"}

    partners = sources.get("af_partners_period")
    if partners:
        records = parse_af_partners(partners["path"], aliases, catalogue)
        manifest["data"]["af_partners_period"] = records
        manifest["data"]["af_partners_window"] = partners["window"]
        lineage("af_partners_period", partners["path"], len(records),
                {"window": partners["window"], "timezone": partners.get("timezone", "unknown")})
    else:
        manifest["lineage"]["af_partners_period"] = {"status": "not_available"}
        manifest["data"]["af_partners_period"] = []
        manifest["data"]["af_partners_window"] = None

    for key, parser in (("manual_cost", parse_manual_cost), ("manual_events", parse_manual_events),
                        ("manual_revenue", parse_manual_revenue)):
        entry = sources.get(key)
        if not entry:
            manifest["lineage"][key] = {"status": "not_available"}
            manifest["data"][key] = []
            continue
        records = parser(entry["path"])
        manifest["data"][key] = records
        lineage(key, entry["path"], len(records), {"provenance": entry.get("provenance", "manual entry")})

    gathered, seen = [], set()
    manifest["metric_coverage"] = {}
    for entry in sources.get("af_partners_daily", []):
        digest = fingerprint(entry["path"])["sha256"]
        identity = (entry["platform"], digest)
        if identity in seen:
            manifest["counters"]["duplicate_files_skipped"] += 1
            continue
        seen.add(identity)
        file_coverage = partners_metric_coverage(entry["path"], entry.get("metric_windows"))
        platform_coverage = manifest["metric_coverage"].setdefault(entry["platform"], {})
        for metric, details in file_coverage.items():
            combined = platform_coverage.setdefault(metric, {"windows": [], "basis": details["basis"]})
            combined["windows"] = sorted({tuple(w) for w in combined["windows"] + details["windows"]})
            combined["windows"] = [list(w) for w in combined["windows"]]
            if combined["basis"] != details["basis"]:
                combined["basis"] = "mixed"
        records = parse_af_partners_daily(entry["path"], entry["platform"], aliases, catalogue,
                                         entry.get("metric_windows"))
        gathered.extend(records)
        lineage(f"af_partners_daily::{Path(entry['path']).name}", entry["path"], len(records),
                {"platform": entry["platform"], "timezone": entry.get("timezone", "unknown"),
                 "metric_coverage": file_coverage})
    manifest["data"]["af_partners_daily"] = gathered
    if not gathered:
        manifest["lineage"]["af_partners_daily"] = {"status": "not_available"}

    store_impressions = []
    for entry in sources.get("store_impressions", []):
        records = parse_store_impressions(
            entry["path"], entry["source"], entry["platform"]
        )
        store_impressions.extend(records)
        lineage(
            f"store_impressions::{entry['source']}", entry["path"], len(records),
            {"source_declared": entry["source"], "platform_declared": entry["platform"],
             "timezone": entry.get("timezone", "unknown")},
        )
    manifest["data"]["store_impressions"] = store_impressions
    if not store_impressions:
        manifest["lineage"]["store_impressions"] = {"status": "not_available"}

    device_reach = sources.get("google_play_device_impressions")
    manifest["data"]["google_play_device_impressions"] = []
    if device_reach:
        records = parse_google_play_device_impressions(device_reach["path"])
        manifest["data"]["google_play_device_impressions"] = records
        lineage("google_play_device_impressions", device_reach["path"], len(records), {
            "timezone": device_reach.get("timezone", "unknown"),
            "grain": "day × traffic source; unique devices within each day and source",
            "period_aggregation": "device-days; never unique devices for a week/month",
            "traffic_source_aggregation": "not additive; no total inferred",
        })
    else:
        manifest["lineage"]["google_play_device_impressions"] = {"status": "not_available"}

    product = sources.get("product_inventories")
    if product:
        records = parse_product_inventories(product["path"])
        manifest["data"]["product_inventories"] = records
        lineage("product_inventories", product["path"], len(records), {
            "timezone": product.get("timezone", "unknown"),
            "grain": "day; product-wide; aggregated before output",
        })
    else:
        manifest["lineage"]["product_inventories"] = {"status": "not_available"}
        manifest["data"]["product_inventories"] = []

    product_users = sources.get("product_users")
    if product_users:
        user_rows = read_table(product_users["path"], header_startswith="id")
        lineage("product_users", product_users["path"], len(user_rows), {
            "grain": "user snapshot history; aggregate-only cohort rendering",
        })
    attribution_start = config.get("campaign_attribution_start", CAMPAIGN_ATTRIBUTION_START)
    if product_users and product:
        manifest["data"]["campaign_attribution"] = parse_campaign_attribution(
            product_users["path"], product["path"], attribution_start)
    else:
        manifest["data"]["campaign_attribution"] = {
            "status": "not_available", "reason": "product_users_or_inventories_not_available",
            "window": None, "groups": [], "coverage_rows": []}

    purchases = sources.get("af_daily_purchase_count")
    if purchases:
        records = parse_af_purchase_daily(purchases["path"])
        manifest["data"]["af_daily_purchase_count"] = records
        lineage("af_daily_purchase_count", purchases["path"], len(records))
    else:
        manifest["lineage"]["af_daily_purchase_count"] = {"status": "not_available"}
        manifest["data"]["af_daily_purchase_count"] = []

    for kind in ("installs", "events"):
        key = f"af_raw_{kind}"
        gathered, seen = [], set()
        for entry in sources.get(key, []):
            digest = fingerprint(entry["path"])["sha256"]
            if digest in seen:
                manifest["counters"]["duplicate_files_skipped"] += 1
                continue
            seen.add(digest)
            records = parse_af_raw(entry["path"], kind, catalogue)
            gathered.extend(records)
            lineage(f"{key}::{Path(entry['path']).name}", entry["path"], len(records),
                    {"timezone": entry.get("timezone", "unknown"), "coverage": entry.get("coverage", "unknown")})
        manifest["data"][key] = gathered
        if not gathered:
            manifest["lineage"][key] = {"status": "not_available"}

    timezones = sorted({v.get("timezone") for v in manifest["lineage"].values() if v.get("timezone")})
    if len(timezones) > 1:
        manifest["notes"].append("timezone_mismatch across sources: " + ", ".join(timezones))
    manifest["counters"] = dict(manifest["counters"])
    write_json(TMP / "00_ingest.json", manifest)
    return manifest


def stage_normalize(config_path):
    config = load_config(config_path)
    ingest = read_checkpoint("00_ingest.json", "00_ingest.py")
    aliases = ingest["campaign_aliases"]
    counters = defaultdict(int)
    data = {}
    for key, value in ingest["data"].items():
        if not isinstance(value, list):
            data[key] = value
            continue
        kept = []
        for row in value:
            if isinstance(row, dict) and excluded_media_source(row.get("media_source_raw")):
                counters["excluded_media_source_rows"] += 1
                continue
            kept.append(row)
        data[key] = kept

    meta_native_keys = {(row["date"], row["platform"]) for row in data["meta_daily"]}
    manual_cost = [row for row in data["manual_cost"] if not (
        row["channel"] == "Meta" and (row["date"], row["platform"]) in meta_native_keys
    )]
    counters["manual_meta_rows_replaced_by_native"] = len(data["manual_cost"]) - len(manual_cost)
    cost_daily = []
    for row in data["apple_daily"] + data["google_daily"] + manual_cost + data["meta_daily"]:
        cost_daily.append({**row, "campaign_key": campaign_key(row.get("campaign_id"), row.get("campaign_name"), aliases)})

    # The AppsFlyer installs widget is authoritative for attributed installs. The Partners daily
    # report remains authoritative for events/revenue and only fills an install when the widget
    # has no row for that date × platform × displayed source.
    installs_daily = []
    widget_keys = set()
    for row in data["af_daily_installs"]:
        display, is_paid = channel_display(row["media_source_raw"])
        widget_keys.add((row["date"], row["platform"], display))
        if not row["installs_af"]:
            continue
        installs_daily.append({"date": row["date"], "platform": row["platform"],
                               "media_source_raw": row["media_source_raw"],
                               "installs_af": row["installs_af"], "layer": "daily_installs",
                               "channel": display, "is_paid": is_paid, "campaign_key": NO_CAMPAIGN})
    for row in data.get("af_partners_daily", []):
        if not row["installs_af"]:
            continue
        display, is_paid = channel_display(row["media_source_raw"])
        if (row["date"], row["platform"], display) in widget_keys:
            continue
        installs_daily.append({"date": row["date"], "platform": row["platform"],
                               "media_source_raw": row["media_source_raw"],
                               "installs_af": row["installs_af"], "layer": "partners_daily_fallback",
                               "channel": display, "is_paid": is_paid,
                               "campaign_key": row["campaign_key"], "campaign_raw": row["campaign_raw"]})

    # Raw user-level records give real daily events, deduplicated, FR + declared platforms only.
    scope_countries = config.get("scope", {}).get("countries", ["FR"])
    scope_platforms = config.get("scope", {}).get("platforms", ["ios", "android"])
    seen = set()
    events_daily = defaultdict(lambda: {"users": set(), "events": 0, "revenue": 0.0, "credits": 0, "mismatch": 0})
    for row in data["af_raw_events"]:
        if row["country"] not in scope_countries or row["platform"] not in scope_platforms:
            counters["raw_events_out_of_scope"] += 1
            continue
        signature = (row["user_id"], row["event_time"], row["event"], row["revenue_eur"])
        if signature in seen:
            counters["duplicate_events"] += 1
            continue
        seen.add(signature)
        display, _ = channel_display(row["media_source_raw"])
        bucket = events_daily[(row["date"], row["platform"], display, row["media_source_raw"], row["event"])]
        bucket["users"].add(row["user_id"])
        bucket["events"] += 1
        bucket["revenue"] += row["revenue_eur"] or 0.0
        if row["event"] == "af_purchase" and row["credits"] is None:
            bucket["credits"] = None
        elif bucket["credits"] is not None:
            bucket["credits"] += row["credits"] or 0
        bucket["mismatch"] += 1 if row["catalogue_mismatch"] else 0

    events_rows = []
    revenue_rows = []
    for (date, platform, display, raw_source, event), bucket in events_daily.items():
        events_rows.append({"date": date, "platform": platform, "channel": display, "media_source_raw": raw_source,
                            "event": event, "events": bucket["events"], "users": len(bucket["users"]),
                            "basis": "activity_date", "source": "raw_export"})
        if event == "af_purchase":
            revenue_rows.append({"date": date, "platform": platform, "channel": display,
                                 "media_source_raw": raw_source, "revenue_eur": round(bucket["revenue"], 2),
                                 "credits": bucket["credits"], "catalogue_mismatch": bucket["mismatch"],
                                 "source": "raw_export"})

    # Transcribed dashboard charts: unique users per day/source/event, on ATTRIBUTION dates.
    # They cover the paid channels the raw export cannot reach, so they replace the raw event
    # layer wholesale rather than sitting next to it on a different basis.
    if data["manual_events"]:
        events_rows = []
        for row in data["manual_events"]:
            display, _ = channel_display(row["media_source_raw"])
            platform = config.get("manual_platform_default", "ios")
            events_rows.append({"date": row["date"], "platform": platform, "channel": display,
                                "media_source_raw": row["media_source_raw"], "event": row["event"],
                                "events": None, "users": row["users"],
                                "basis": row["basis"], "source": "manual_transcription"})
    for row in data["manual_revenue"]:
        display, _ = channel_display(row["media_source_raw"])
        # A daily aggregate carries no transaction count, so it cannot identify a bundle.
        credits, mismatch = None, False
        revenue_rows.append({"date": row["date"], "platform": config.get("manual_platform_default", "ios"),
                             "channel": display, "media_source_raw": row["media_source_raw"],
                             "revenue_eur": row["revenue_eur"], "credits": credits,
                             "catalogue_mismatch": 1 if mismatch else 0, "source": "manual_transcription"})

    # The daily partners report measures every channel on activity dates, with the platform
    # declared per file. When it is supplied it replaces both earlier event layers wholesale:
    # mixing it with transcribed rows would double-count and mix bases.
    if data.get("af_partners_daily"):
        events_rows = []
        revenue_rows = []
        for row in data["af_partners_daily"]:
            for event in EVENTS:
                users = row[f"{event}_users"]
                if users is None and row[f"{event}_events"] is None:
                    continue
                events_rows.append({"date": row["date"], "platform": row["platform"],
                                    "channel": row["channel"], "media_source_raw": row["media_source_raw"],
                                    "event": event, "events": row[f"{event}_events"], "users": users,
                                    "basis": "activity_date", "source": "partners_daily",
                                    "campaign_key": row["campaign_key"], "campaign_raw": row["campaign_raw"]})
            if row["revenue_eur"] is not None:
                revenue_rows.append({"date": row["date"], "platform": row["platform"],
                                     "channel": row["channel"], "media_source_raw": row["media_source_raw"],
                                     "revenue_eur": row["revenue_eur"], "credits": row["purchased_credits"],
                                     "catalogue_mismatch": 1 if row["catalogue_mismatch"] else 0,
                                     "source": "partners_daily", "campaign_key": row["campaign_key"],
                                     "campaign_raw": row["campaign_raw"]})

    raw_installs_daily = defaultdict(lambda: {"users": set()})
    for row in data["af_raw_installs"]:
        if row["country"] not in scope_countries or row["platform"] not in scope_platforms:
            counters["raw_installs_out_of_scope"] += 1
            continue
        display, _ = channel_display(row["media_source_raw"])
        raw_installs_daily[(row["date"], row["platform"], display, row["media_source_raw"])]["users"].add(row["user_id"])
    raw_installs_rows = [{"date": d, "platform": p, "channel": c, "media_source_raw": s,
                          "installs_af_raw": len(v["users"])}
                         for (d, p, c, s), v in raw_installs_daily.items()]

    partners = []
    for row in data["af_partners_period"]:
        partners.append({**row, "campaign_key": campaign_key(None, row["campaign_raw"], aliases)})

    normalized = {
        "run_date": config["run_date"],
        "cost_daily": cost_daily,
        "installs_daily": installs_daily,
        "events_daily": events_rows,
        "revenue_daily": revenue_rows,
        "raw_installs_daily": raw_installs_rows,
        "partners_period": partners,
        "partners_window": data.get("af_partners_window"),
        "google_campaign_period": data["google_campaign_period"],
        "purchase_daily_total": data["af_daily_purchase_count"],
        "store_impressions": data.get("store_impressions", []),
        "google_play_device_impressions": data.get("google_play_device_impressions", []),
        "product_inventories": data.get("product_inventories", []),
        "campaign_attribution": data.get("campaign_attribution"),
        "campaign_aliases": aliases,
        "credit_used_observed": [{
            **row,
            "channel": channel_display(row["media_source_raw"])[0],
        } for row in data.get("af_credit_used", [])],
        "counters": dict(counters),
        "lineage": ingest["lineage"],
        "metric_coverage": ingest.get("metric_coverage", {}),
        "notes": ingest["notes"],
    }
    write_json(TMP / "01_normalize.json", normalized)
    return normalized


def estimate_credit_used(daily_rows, observed_rows, product_rows, date_end=None):
    """Model the full BigQuery signed total by authoritative install share.

    The model is fixed over the common measured window so browser filters cannot rewrite
    history. AppsFlyer credit-used source labels are retained only for the coverage
    comparison and never influence attribution. Meta and user_referral are ineligible
    because they have no authoritative install weight in this model.
    """
    observed_rows = [row for row in observed_rows if not excluded_media_source(row.get("media_source_raw"))]
    daily_rows = [row for row in daily_rows if not excluded_media_source(row.get("media_source_raw"))
                  and not excluded_media_source(row.get("channel_display"))]
    platforms = sorted({row["platform"] for row in observed_rows})
    spans = []
    for platform in platforms:
        dates = sorted(row["date"] for row in observed_rows if row["platform"] == platform)
        if dates:
            spans.append((dates[0], dates[-1]))
    unavailable = {
        "status": "not_available", "window": None, "observed_total": None,
        "bigquery_signed_total": None, "measurement_gap_total": None,
        "eligible_installs": None, "method": "full_bigquery_total_by_install_share_excluding_meta_and_referral",
    }
    if not spans or not product_rows:
        return [], unavailable

    start = max(span[0] for span in spans)
    end = min(span[1] for span in spans)
    product_dates = sorted(row["date"] for row in product_rows)
    start = max(start, product_dates[0])
    end = min(end, product_dates[-1])
    if date_end:
        end = min(end, date_end)
    if start > end:
        return [], unavailable

    observed = defaultdict(lambda: {"count": 0, "raw_sources": set()})
    for row in observed_rows:
        if not (start <= row["date"] <= end):
            continue
        key = (row["date"], row["platform"], row["channel"])
        observed[key]["count"] += row["credit_used_observed"]
        observed[key]["raw_sources"].add(row["media_source_raw"])

    install_weights = defaultdict(float)
    excluded = {"meta", "user_referral"}
    for row in daily_rows:
        channel = row["channel_display"]
        if not (start <= row["date"] <= end) or channel.casefold() in excluded:
            continue
        installs = row.get("installs")
        if installs is None or installs <= 0:
            continue
        install_weights[(row["date"], row["platform"], channel)] += installs

    observed_total = sum(bucket["count"] for bucket in observed.values())
    bigquery_total = sum(
        row["inventories_signed"] for row in product_rows if start <= row["date"] <= end
    )
    measurement_gap = bigquery_total - observed_total
    eligible_installs = sum(install_weights.values())
    result = []
    for date, platform, channel in sorted(set(observed) | set(install_weights)):
        observed_bucket = observed.get((date, platform, channel))
        observed_count = observed_bucket["count"] if observed_bucket else 0
        weight = install_weights.get((date, platform, channel), 0)
        estimated = bigquery_total * weight / eligible_installs if eligible_installs else 0.0
        raw_sources = sorted(observed_bucket["raw_sources"]) if observed_bucket else []
        result.append({
            "date": date,
            "platform": platform,
            "channel_display": channel,
            "media_source_raw": raw_sources[0] if len(raw_sources) == 1 else None,
            "credit_used_observed": observed_count,
            "credit_used_estimated": estimated,
            "allocation_installs": weight,
        })
    return result, {
        "status": "available" if eligible_installs else "blocked",
        "window": [start, end],
        "observed_total": observed_total,
        "bigquery_signed_total": bigquery_total,
        "measurement_gap_total": measurement_gap,
        "eligible_installs": eligible_installs,
        "method": "full_bigquery_total_by_install_share_excluding_meta_and_referral",
    }


def campaign_inventory_rows(attribution, cost_daily, google_period, campaign_platform, aliases,
                            start, date_end=None):
    """Join BigQuery AppsFlyer campaign aggregates to native spend, campaign × activity day.

    Apple/Meta spend is native campaign × day. Google is platform × day: it becomes one
    campaign's spend only when every campaign report covering that day lists exactly one
    campaign with spend on that platform; otherwise spend is None with a flag. Names join
    through campaign_key() and the declared aliases only, never fuzzy matching. Organic,
    unattributed and unmatched rows never carry a cost.
    """
    summary = {"status": attribution["status"], "reason": attribution.get("reason"),
               "attribution_start": start, "window": None, "coverage_rows": []}
    if attribution["status"] != "available":
        return [], summary
    window_end = attribution["window"][1]
    if date_end and date_end < window_end:
        window_end = date_end
    if window_end < start:
        summary.update(status="not_available", reason="no_days_since_attribution_start")
        return [], summary
    summary["window"] = [start, window_end]
    summary["coverage_rows"] = [row for row in attribution["coverage_rows"]
                                if start <= row["date"] <= window_end]

    def in_window(day):
        return start <= day <= window_end

    native = {}  # campaign_key -> (channel, platform, name)
    spend = defaultdict(float)
    google_spend = defaultdict(float)
    for row in cost_daily:
        if row["cost_grain"] == "campaign_day" and row["campaign_key"] != NO_CAMPAIGN:
            native.setdefault(row["campaign_key"], (row["channel"], row["platform"], row.get("campaign_name")))
            if in_window(row["date"]) and row["spend"] is not None:
                spend[(row["date"], row["campaign_key"])] += row["spend"]
        elif row["channel"] == "Google App Campaigns" and in_window(row["date"]) and row["spend"] is not None:
            google_spend[(row["date"], row["platform"])] += row["spend"]
    for name, platform in campaign_platform.items():
        native.setdefault(campaign_key(None, name, aliases), ("Google App Campaigns", platform, name))
    for row in google_period:
        native.setdefault(campaign_key(None, row["campaign_name"], aliases),
                          ("Google App Campaigns", row["platform"], row["campaign_name"]))

    out = {}

    def get(day, kind, key, channel, platform, name, source=None):
        composite = (day, kind, key)
        if composite not in out:
            out[composite] = {"date": day, "kind": kind, "platform": platform, "channel_display": channel,
                              "media_source_raw": source, "campaign_key": key, "campaign_name": name,
                              "spend_eur": None, "attributed_users": 0, "inventories_created": 0,
                              "inventories_signed": 0, "flags": []}
        return out[composite]

    for (day, key), value in spend.items():
        channel, platform, name = native[key]
        get(day, "campaign", key, channel, platform, name)["spend_eur"] = round(value, 6)

    google_status = {}
    for (day, platform), value in google_spend.items():
        reports = [row for row in google_period if row["platform"] == platform
                   and row["period_start"] <= day <= row["period_end"]]
        names = {row["campaign_name"] for row in reports if row["spend"]}
        if len(names) == 1:
            key = campaign_key(None, next(iter(names)), aliases)
            channel, _, name = native[key]
            row = get(day, "campaign", key, channel, platform, name)
            row["spend_eur"] = round(value, 6)
            row["flags"].append("google_platform_spend_single_campaign")
            google_status[(day, platform)] = None
        else:
            google_status[(day, platform)] = ("multi_campaign_unsplit" if names
                                              else "campaign_report_not_available")
            for name in names:
                key = campaign_key(None, name, aliases)
                get(day, "campaign", key, "Google App Campaigns", platform, native[key][2])

    for group in attribution["groups"]:
        day = group["date"]
        if not in_window(day):
            continue
        status = (group["af_status"] or "").casefold()
        if status == "organic":
            row = get(day, "organic", "__organic__", "Organic", "unknown", "Organic", group["media_source_raw"])
        elif not status:
            row = get(day, "unattributed", "__unattributed__", "No AppsFlyer attribution", "unknown",
                      "No AppsFlyer attribution")
        else:
            key = campaign_key(None, group["campaign_raw"], aliases)
            if key in native:
                channel, platform, name = native[key]
                row = get(day, "campaign", key, channel, platform, name, group["media_source_raw"])
            else:
                row = get(day, "unmatched", key, channel_display(group["media_source_raw"])[0], "unknown",
                          group["campaign_raw"] or "(no campaign)", group["media_source_raw"])
                row["flags"].append("campaign_unmatched")
        row["media_source_raw"] = row["media_source_raw"] or group["media_source_raw"]
        for field, source_field in (("attributed_users", "new_users"),
                                    ("inventories_created", "inventories_created"),
                                    ("inventories_signed", "inventories_signed")):
            row[field] += group[source_field]

    for row in out.values():
        flag = google_status.get((row["date"], row["platform"]))
        if row["kind"] == "campaign" and row["channel_display"] == "Google App Campaigns" and flag:
            row["spend_eur"] = None
            row["flags"].append(flag)
        if row["kind"] == "campaign" and row["spend_eur"] is None and not flag:
            row["flags"].append("campaign_spend_not_available")
        row["flags"] = sorted(set(row["flags"]))
    return sorted(out.values(), key=lambda r: (r["date"], r["kind"], r["campaign_key"])), summary


def _blank_row(date, platform, channel, key, is_paid):
    row = {"date": date, "platform": platform, "channel_display": channel, "campaign_key": key,
           "campaign_name": None, "media_source_raw": None, "is_paid": is_paid,
           "spend_eur": None, "impressions": None, "clicks": None,
           "installs_native": None, "installs_af": None, "cost_grain": None,
           "revenue_eur": None, "purchased_credits": None, "events_basis": None, "flags": []}
    for event in EVENTS:
        row[f"{event}_events"] = None
        row[f"{event}_users"] = None
    return row


def stage_analyze(config_path):
    config = load_config(config_path)
    n = read_checkpoint("01_normalize.json", "01_normalize.py")
    thresholds = config["thresholds"]
    run_date = config["run_date"]
    appsflyer_start = config.get("appsflyer_start")
    rows = {}

    def get(date, platform, channel, key, is_paid):
        composite = (date, platform, channel, key)
        if composite not in rows:
            rows[composite] = _blank_row(date, platform, channel, key, is_paid)
        return rows[composite]

    for cost in n["cost_daily"]:
        row = get(cost["date"], cost["platform"], cost["channel"], cost["campaign_key"], True)
        row["campaign_name"] = cost.get("campaign_name")
        row["spend_eur"] = cost["spend"]
        row["impressions"] = cost["impressions"]
        row["clicks"] = cost["clicks"]
        row["installs_native"] = cost["installs_native"]
        row["cost_grain"] = cost["cost_grain"]
        row["flags"].extend(cost.get("source_flags", []))
        if cost["cost_grain"] == "account_day":
            row["flags"].append("cost_grain_account_level")
        if cost.get("platform") == "unknown":
            row["flags"].append("platform_ambiguous")

    # Preserve declared campaign attribution. Source-only widgets can join a single
    # known native campaign, but are never split across multiple campaigns.
    single_campaign_join = config.get("join_when_single_campaign", True)

    def resolve_campaign(date, platform, channel, is_paid):
        if not (is_paid and single_campaign_join):
            return NO_CAMPAIGN, False
        candidates = {c["campaign_key"] for c in n["cost_daily"]
                      if c["date"] == date and c["platform"] == platform
                      and c["channel"] == channel and c["campaign_key"] != NO_CAMPAIGN}
        return (candidates.pop(), True) if len(candidates) == 1 else (NO_CAMPAIGN, False)

    def attribution_campaign(record, is_paid):
        key = record.get("campaign_key", NO_CAMPAIGN)
        if key != NO_CAMPAIGN:
            return key, False
        return resolve_campaign(record["date"], record["platform"], record["channel"], is_paid)

    def mark_campaign(row, record, joined, is_paid):
        if "campaign_raw" in record:
            row["campaign_raw"] = record["campaign_raw"]
        if joined:
            row["flags"].append("campaign_inferred_single")
        elif is_paid and row["campaign_key"] == NO_CAMPAIGN:
            row["flags"].append("attribution_campaign_not_available")

    for install in n["installs_daily"]:
        key, joined = attribution_campaign(install, install["is_paid"])
        row = get(install["date"], install["platform"], install["channel"], key, install["is_paid"])
        row["media_source_raw"] = install["media_source_raw"]
        row["installs_af"] = (row["installs_af"] or 0) + install["installs_af"]
        row["flags"].append(f"installs_from_{install['layer']}")
        mark_campaign(row, install, joined, install["is_paid"])

    for event in n["events_daily"]:
        is_paid = event["channel"] in PAID_CHANNELS
        key, joined = attribution_campaign(event, is_paid)
        row = get(event["date"], event["platform"], event["channel"], key, is_paid)
        mark_campaign(row, event, joined, is_paid)
        row["media_source_raw"] = row["media_source_raw"] or event["media_source_raw"]
        if event["events"] is not None:
            row[f"{event['event']}_events"] = (row[f"{event['event']}_events"] or 0) + event["events"]
        if event["users"] is not None:
            row[f"{event['event']}_users"] = (row[f"{event['event']}_users"] or 0) + event["users"]
        row["events_basis"] = event["basis"]
        row["flags"].append({
            "raw_export": "events_from_raw_export",
            "partners_daily": "events_from_partners_daily",
        }.get(event["source"], "events_transcribed_attribution_date"))

    for revenue in n["revenue_daily"]:
        is_paid = revenue["channel"] in PAID_CHANNELS
        key, joined = attribution_campaign(revenue, is_paid)
        row = get(revenue["date"], revenue["platform"], revenue["channel"], key, is_paid)
        mark_campaign(row, revenue, joined, is_paid)
        row["media_source_raw"] = row["media_source_raw"] or revenue["media_source_raw"]
        row["revenue_eur"] = round((row["revenue_eur"] or 0) + revenue["revenue_eur"], 2)
        if revenue["credits"] is None:
            row["purchased_credits"] = None
            row["flags"].append("purchased_credits_not_available")
        elif "purchased_credits_not_available" not in row["flags"]:
            row["purchased_credits"] = (row["purchased_credits"] or 0) + revenue["credits"]
        if revenue["catalogue_mismatch"]:
            row["flags"].append("catalogue_mismatch")
        if revenue["source"] == "manual_transcription":
            row["flags"].append("revenue_transcribed")

    for raw in n["raw_installs_daily"]:
        row = get(raw["date"], raw["platform"], raw["channel"], NO_CAMPAIGN, raw["channel"] in PAID_CHANNELS)
        row["media_source_raw"] = row["media_source_raw"] or raw["media_source_raw"]
        if row["installs_af"] is None:
            row["installs_af"] = raw["installs_af_raw"]
            row["flags"].append("installs_from_raw_export")

    attribution_dates = [i["date"] for i in n["installs_daily"]]
    attribution_window = (min(attribution_dates), max(attribution_dates)) if attribution_dates else None

    native_wins = config.get("native_is_source_of_truth", True)
    native_source_days = {(row["date"], row["platform"], row["channel_display"])
                          for row in rows.values() if row["installs_native"] is not None}

    finalized = []
    for row in rows.values():
        if not row["is_paid"]:
            row["spend_eur"] = None  # no cost is not zero cost
        spend = row["spend_eur"]
        # On a paid channel the platform's own export is the source of truth for delivery:
        # AppsFlyer is the attribution view, never additional paid delivery. Missing
        # native measurement stays unavailable. `installs_source` explains each row.
        if native_wins and row["is_paid"] and row["installs_native"] is not None:
            row["installs"], row["installs_source"] = row["installs_native"], "native"
        elif (native_wins and row["is_paid"] and
              (row["date"], row["platform"], row["channel_display"]) in native_source_days):
            row["installs"], row["installs_source"] = None, "native_total_elsewhere"
            row["flags"].append("native_installs_supplied_at_source_day")
        elif (native_wins and row["is_paid"] and row["date"] >
              config.get("retained_native_cutoffs", {}).get(
                  f"{row['channel_display']}::{row['platform']}", "9999-12-31")):
            row["installs"], row["installs_source"] = None, "native_not_available"
            row["flags"].append("outside_retained_native_window")
        elif native_wins and row["is_paid"]:
            row["installs"], row["installs_source"] = None, "native_not_available"
            row["flags"].append("native_installs_not_available")
        elif row["installs_af"] is not None:
            row["installs"], row["installs_source"] = row["installs_af"], "appsflyer"
        else:
            row["installs"], row["installs_source"] = row["installs_native"], (
                "native" if row["installs_native"] is not None else "none")
        row["cpi_eur"] = safe_div(spend, row["installs"])
        row["cpi_attributed_eur"] = safe_div(spend, row["installs_af"])
        for event in EVENTS:
            # event counts where the raw export supplies them, unique users where only the
            # transcribed charts do; `events_basis` says which reading a row carries
            denominator = row[f"{event}_events"]
            if denominator is None and event != "credit_used":
                denominator = row[f"{event}_users"]
            row[f"cost_per_{event}_eur"] = safe_div(spend, denominator)
        row["cost_per_credit_used_user_eur"] = safe_div(spend, row["credit_used_users"])
        row["roas_daily_activity"] = safe_div(row["revenue_eur"], spend)
        row["revenue_per_install_eur"] = safe_div(row["revenue_eur"], row["installs"])
        if row["installs_native"] and row["installs_af"] is not None:
            row["install_gap_pct"] = safe_div(row["installs_native"] - row["installs_af"], row["installs_native"])
        else:
            row["install_gap_pct"] = None
        gap = row["install_gap_pct"]
        if gap is not None and abs(gap) > thresholds["install_gap_pct"]:
            row["flags"].append("install_gap_high")
        if spend and row["installs_af"] is None and row["is_paid"]:
            # "we asked and got nothing" is a mismatch; "the attribution export never covered
            # this day" is a coverage hole, and conflating the two would cry wolf on every old day
            outside = attribution_window and not (attribution_window[0] <= row["date"] <= attribution_window[1])
            row["flags"].append("outside_attribution_export_window" if outside else "cost_without_attribution")
        if spend is None and row["installs_af"] and row["is_paid"]:
            row["flags"].append("attribution_without_cost")
        if all(row[f"{event}_events"] is None and row[f"{event}_users"] is None for event in EVENTS):
            row["flags"].append("events_daily_not_available")
        # Before AppsFlyer was measuring, an empty day is an absence of measurement, not a
        # day where nothing happened. Without this the dashboard would draw real zeros.
        if appsflyer_start and row["date"] < appsflyer_start:
            for event in EVENTS:
                row[f"{event}_events"] = None
                row[f"{event}_users"] = None
            row["installs_af"] = None
            row["install_gap_pct"] = None
            if row["installs_source"] == "appsflyer":
                # installs came from the attribution side, which was not measuring yet:
                # leaving the number behind would contradict the blanked installs_af
                row["installs"] = None
                row["installs_source"] = "not_available"
            row["flags"].append("before_appsflyer_start")
        delay = (datetime.fromisoformat(run_date).date() - datetime.fromisoformat(row["date"]).date()).days
        if delay < thresholds["cost_settlement_delay_days"] and spend is not None:
            row["flags"].append("cost_not_settled")
        measured = any(row[f"{event}_events"] is not None or row[f"{event}_users"] is not None for event in EVENTS)
        if spend or row["installs"] or measured:
            row["availability"] = "available"
        elif spend is None and row["installs"] is None:
            row["availability"] = "not_available"
        else:
            # the export covered this day and reported nothing happening on it
            row["availability"] = "no_activity"
        row["flags"] = sorted(set(row["flags"]))
        finalized.append(row)

    # The last day the sources actually agree on. Anything after it is partial by definition.
    date_end = config.get("date_end")
    if date_end:
        dropped = len([r for r in finalized if r["date"] > date_end])
        finalized = [r for r in finalized if r["date"] <= date_end]
        if dropped:
            n["counters"]["rows_after_date_end"] = dropped
    finalized.sort(key=lambda r: (r["date"], r["platform"], r["channel_display"], r["campaign_key"]))

    period = _period_table(n, config)
    daily_totals = _daily_totals(finalized)
    store_impression_rows = n.get("store_impressions", [])
    if date_end:
        store_impression_rows = [row for row in store_impression_rows if row["date"] <= date_end]
    store_impression_rows.sort(key=lambda row: (row["date"], row["platform"], row["source_display"]))
    device_reach_rows = [row for row in n.get("google_play_device_impressions", [])
                         if not date_end or row["date"] <= date_end]
    product_inventory_rows = n.get("product_inventories", [])
    if date_end:
        product_inventory_rows = [row for row in product_inventory_rows if row["date"] <= date_end]
    product_inventory_rows.sort(key=lambda row: row["date"])
    estimated_credit_rows, estimated_credit_summary = estimate_credit_used(
        finalized, n.get("credit_used_observed", []), product_inventory_rows, date_end
    )
    attribution = n.get("campaign_attribution") or {
        "status": "not_available", "reason": "product_users_or_inventories_not_available",
        "window": None, "groups": [], "coverage_rows": []}
    campaign_rows, campaign_summary = campaign_inventory_rows(
        attribution, n["cost_daily"], n["google_campaign_period"], config.get("campaign_platform", {}),
        n.get("campaign_aliases", {}), config.get("campaign_attribution_start", CAMPAIGN_ATTRIBUTION_START),
        date_end)
    result = {
        "run_date": run_date,
        "currency": "EUR",
        "scope": config.get("scope", {}),
        "daily_rows": finalized,
        "period_rows": period,
        "daily_totals": daily_totals,
        "store_impression_rows": store_impression_rows,
        "google_play_device_impression_rows": device_reach_rows,
        "product_inventory_rows": product_inventory_rows,
        "estimated_credit_rows": estimated_credit_rows,
        "estimated_credit_summary": estimated_credit_summary,
        "campaign_inventory_rows": campaign_rows,
        "campaign_inventory_summary": campaign_summary,
        "purchase_daily_total_crosscheck": n["purchase_daily_total"],
        "counters": n["counters"],
        "lineage": n["lineage"],
        "metric_coverage": n.get("metric_coverage", {}),
        "confirmed_purchase_rows": config.get("confirmed_purchases", []),
        "source_reuse_notes": config.get("source_reuse_notes", []),
        "notes": n["notes"],
        "coverage": _coverage(n, finalized, store_impression_rows),
        "limits": LIMITS,
    }
    write_json(TMP / "02_analyze.json", result)
    return result


def _period_table(n, config):
    """Campaign-level table over the partners-report window: the only grain where events exist for paid."""
    window = n.get("partners_window")
    rows = []
    if not window:
        return rows
    start, end = window
    spend_by_key = defaultdict(float)
    native_installs_by_key = defaultdict(float)
    has_native_installs = set()
    grain_by_key = {}
    for cost in n["cost_daily"]:
        if not (start <= cost["date"] <= end):
            continue
        key = (cost["channel"], cost["campaign_key"])
        if cost["spend"] is not None:
            spend_by_key[key] += cost["spend"]
            grain_by_key[key] = cost["cost_grain"]
        if cost["installs_native"] is not None:
            native_installs_by_key[key] += cost["installs_native"]
            has_native_installs.add(key)

    merged = {}
    for partner in n["partners_period"]:
        key = (partner["channel"], partner["campaign_key"])
        row = merged.get(key)
        if row is None:
            row = merged[key] = {"channel_display": partner["channel"], "campaign_key": partner["campaign_key"],
                                 "media_source_raw": partner["media_source_raw"], "is_paid": partner["is_paid"],
                                 "period_start": start, "period_end": end,
                                 "impressions": None, "clicks": None, "installs_af": None,
                                 "revenue_eur": None, "cost_appsflyer_side_eur": None,
                                 "campaign_variants": [], "flags": []}
            for event in EVENTS:
                row[f"{event}_events"] = None
                row[f"{event}_users"] = None
        else:
            row["flags"].append("campaign_alias_merged")
        row["campaign_variants"].append(partner["campaign_raw"])
        for field, source_field in (("impressions", "impressions"), ("clicks", "clicks"),
                                    ("installs_af", "installs_af"), ("revenue_eur", "revenue_eur"),
                                    ("cost_appsflyer_side_eur", "cost_appsflyer_side")):
            value = partner[source_field]
            if value is not None:
                row[field] = (row[field] or 0) + value
        for event in EVENTS:
            for suffix in ("events", "users"):
                value = partner[f"{event}_{suffix}"]
                if value is not None:
                    row[f"{event}_{suffix}"] = (row[f"{event}_{suffix}"] or 0) + value
        if partner["catalogue_mismatch"]:
            row["flags"].append("catalogue_mismatch")

    for (channel, key), row in merged.items():
        spend = spend_by_key.get((channel, key))
        if spend is None and row["is_paid"]:
            row["flags"].append("attribution_without_cost")
        row["native_spend_eur"] = round(spend, 2) if spend is not None else None
        row["cost_grain"] = grain_by_key.get((channel, key))
        native_installs = native_installs_by_key.get((channel, key)) if (channel, key) in has_native_installs else None
        row["installs_native"] = native_installs
        if config.get("native_is_source_of_truth", True) and row["is_paid"] and native_installs is not None:
            row["installs"], row["installs_source"] = native_installs, "native"
        else:
            row["installs"], row["installs_source"] = row["installs_af"], "appsflyer"
        row["cpi_eur"] = safe_div(row["native_spend_eur"], row["installs"])
        row["cpi_attributed_eur"] = safe_div(row["native_spend_eur"], row["installs_af"])
        for event in EVENTS:
            row[f"cost_per_{event}_eur"] = safe_div(row["native_spend_eur"], row[f"{event}_events"])
        row["cost_per_credit_used_user_eur"] = safe_div(row["native_spend_eur"], row["credit_used_users"])
        row["roas_period"] = safe_div(row["revenue_eur"], row["native_spend_eur"])
        row["revenue_per_install_eur"] = safe_div(row["revenue_eur"], row["installs"])
        if row["cost_appsflyer_side_eur"] is not None and row["native_spend_eur"]:
            row["cost_delta_vs_native_pct"] = safe_div(
                row["cost_appsflyer_side_eur"] - row["native_spend_eur"], row["native_spend_eur"])
            if row["cost_delta_vs_native_pct"] is not None and abs(row["cost_delta_vs_native_pct"]) > 0.05:
                row["flags"].append("appsflyer_cost_differs_from_native")
        else:
            row["cost_delta_vs_native_pct"] = None
        row["campaign_variants"] = sorted(set(row["campaign_variants"]))
        row["flags"] = sorted(set(row["flags"]))
        rows.append(row)
    rows.sort(key=lambda r: (not r["is_paid"], r["channel_display"], r["campaign_key"]))
    return rows


def _daily_totals(rows):
    totals = defaultdict(lambda: {"spend_eur": None, "installs_af": None, "revenue_eur": None})
    for row in rows:
        bucket = totals[row["date"]]
        for field in ("spend_eur", "installs_af", "revenue_eur"):
            if row[field] is not None:
                bucket[field] = round((bucket[field] or 0) + row[field], 4)
    return [{"date": date, **values} for date, values in sorted(totals.items())]


def _coverage(n, rows, store_impression_rows=None):
    """What is actually measurable today, per metric and grain. Drives the honest part of the dashboard."""
    store_impression_rows = store_impression_rows or []
    has_paid_daily_events = any(
        row["is_paid"] and any(
            row[f"{event}_events"] is not None or row[f"{event}_users"] is not None
            for event in EVENTS
        ) for row in rows
    )
    has_paid_daily_revenue = any(row["is_paid"] and row["revenue_eur"] is not None for row in rows)
    impression_sources = {row["source_display"] for row in store_impression_rows}
    has_meta_native = bool(n.get("cost_daily") and any(
        row["channel"] == "Meta" and "delivery_from_meta_native_export" in row.get("source_flags", [])
        for row in n["cost_daily"]
    ))
    has_product_inventories = bool(n.get("product_inventories"))
    return [
        {"metric": "spend", "grain": "day x campaign", "status": "partial",
         "detail": "Apple Ads daily per campaign; Google Ads daily only at account level, campaign split only as a period total."},
        {"metric": "impressions / clicks", "grain": "day x campaign", "status": "partial",
         "detail": "Apple Ads and Meta daily by campaign; Google Ads daily by platform."
                   if has_meta_native else
                   "Apple Ads daily by campaign; Google Ads daily by platform. Meta is unavailable."},
        {"metric": "store impressions", "grain": "day x store", "status": (
            "available" if impression_sources == set(STORE_IMPRESSION_SOURCES)
            else "partial" if impression_sources else "not_available"
         ), "detail": "Google Play Store: " + (
             "available" if "Google Play Store" in impression_sources else "not_available"
         ) + "; App Store: " + (
             "available" if "App Store" in impression_sources else "not_available"
         ) + ". Store clicks, visitors and page views are not substituted."},
        {"metric": "installs (native)", "grain": "day x campaign", "status": "partial",
         "detail": "Apple Installs (Total) daily. Google daily installs use the Installs column when present, otherwise the integer implied by Cost / Install; Conversions are never treated as installs."},
        {"metric": "installs (paid)", "grain": "day x campaign", "status": (
            "partial" if any(row["is_paid"] and row["installs_source"] == "native_not_available" for row in rows)
            else "available"
         ), "detail": "Taken only from native delivery. Missing native measurements remain unavailable; the AppsFlyer count is kept separately as attribution."},
        {"metric": "installs (organic)", "grain": "day x media source", "status": "available",
         "detail": "AppsFlyer only — organic has no native counterpart. The dashboard export carries no campaign dimension."},
        {"metric": "events (registration / credit_used / purchase)", "grain": "day",
         "status": "available_organic_only" if not has_paid_daily_events else "available",
         "detail": "AppsFlyer Partners daily supplies paid and organic events on activity dates." if has_paid_daily_events
                   else "Only organic raw events are available."},
        {"metric": "revenue", "grain": "day",
         "status": "available" if has_paid_daily_revenue else "available_organic_only",
         "detail": "AppsFlyer Partners daily supplies paid and organic gross revenue on activity dates." if has_paid_daily_revenue
                   else "Only organic revenue is available."},
        {"metric": "cost per credit_used", "grain": "period x campaign", "status": "available",
         "detail": "Native spend over the partners-report window divided by credit_used from AppsFlyer."},
        {"metric": "estimated cost per credit_used", "grain": "day x platform x media source",
         "status": "available" if n.get("credit_used_observed") and has_product_inventories else "blocked",
         "detail": "The full BigQuery signed-inventory total is modeled across date, platform and source by authoritative install share. AppsFlyer source labels do not influence the attribution; Meta and user_referral receive no estimate."},
        {"metric": "dashboard signed inventory costs", "grain": "day", "status": (
            "available" if has_product_inventories else "blocked"
         ), "detail": "Paid spend divided by BigQuery signed inventories or first-time signed owners. Denominators are not attributable to source or platform."
                   if has_product_inventories else "Needs the BigQuery inventory source."},
        {"metric": "inventory created / signed", "grain": "day, product-wide", "status": (
            "available" if has_product_inventories else "not_available"
         ), "detail": "BigQuery inventory snapshots, deduplicated by inventory ID. Created uses earliest created_at; signed uses earliest finalized snapshot updated_at. Not attributable to media source or platform."},
    ]


LIMITS = [
    "On paid channels the platform's own export is the source of truth for spend, impressions, clicks and installs; "
    "AppsFlyer is the attribution view. Paid installs and CPI use native measurements; missing native delivery stays "
    "unavailable rather than using attribution as a substitute. Organic has no native side and stays AppsFlyer.",
    "Revenue is gross: store fees, refunds, taxes and variable costs are not available.",
    "Attributed performance is not incrementality.",
    "roas_daily_activity divides revenue that happened on a day by spend on that day; the buyers were acquired on other days, so it is not a cohort ROAS.",
    "credit_used comes from AppsFlyer, so it covers only attributed users with an active SDK and consent, and carries no credit origin: a welcome or referral credit is indistinguishable from a purchased one.",
    "Estimated credit_used allocates the full BigQuery signed-inventory total by authoritative install share. AppsFlyer source labels are retained only for coverage comparison and do not influence modeled attribution. Meta and user_referral receive no estimate; fractional values are intentional.",
    "Sources declare different timezones (Apple and the dashboard exports in UTC, the partners and raw exports in Europe/Paris). Rows are not shifted; the divergence is reported, not silently corrected.",
    "Google Ads spend is daily only at account level and per campaign only as a period total, so no daily campaign CPI exists for Google.",
    "Product inventory created/signed counts are global product totals from BigQuery. They cannot be filtered or attributed by media source or platform and remain unchanged when acquisition filters move.",
]


# ------------------------------------------------------------------- render

def privacy_scan(text, label):
    hits = [token for token in FORBIDDEN if token in text.lower()]
    if EMAIL_RE.search(text):
        hits.append("email address")
    if hits:
        raise InputError(f"privacy scan blocked {label}; forbidden token(s): {', '.join(hits)}")


def _csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: (";".join(row[field]) if isinstance(row.get(field), list) else row.get(field))
                             for field in fields})


DAILY_FIELDS = ["date", "platform", "channel_display", "media_source_raw", "campaign_key", "campaign_name",
                "is_paid", "availability", "cost_grain", "spend_eur", "impressions", "clicks",
                "installs", "installs_source", "installs_native", "installs_af", "install_gap_pct",
                "af_complete_registration_events", "af_complete_registration_users",
                "credit_used_events", "credit_used_users", "af_purchase_events", "af_purchase_users",
                "revenue_eur", "purchased_credits", "events_basis", "cpi_eur", "cpi_attributed_eur",
                "cost_per_af_complete_registration_eur", "cost_per_credit_used_eur",
                "cost_per_credit_used_user_eur", "cost_per_af_purchase_eur",
                "revenue_per_install_eur", "roas_daily_activity", "flags"]

PERIOD_FIELDS = ["channel_display", "media_source_raw", "campaign_key", "campaign_variants", "is_paid",
                 "period_start", "period_end", "cost_grain", "native_spend_eur", "cost_appsflyer_side_eur",
                 "cost_delta_vs_native_pct", "impressions", "clicks", "installs", "installs_source",
                 "installs_native", "installs_af", "cpi_eur", "cpi_attributed_eur",
                 "af_complete_registration_events", "af_complete_registration_users",
                 "credit_used_events", "credit_used_users", "af_purchase_events", "af_purchase_users",
                 "revenue_eur", "cost_per_af_complete_registration_eur", "cost_per_credit_used_eur",
                 "cost_per_credit_used_user_eur", "cost_per_af_purchase_eur", "revenue_per_install_eur",
                 "roas_period", "flags"]


def stage_render(config_path):
    config = load_config(config_path)
    data = read_checkpoint("02_analyze.json", "02_analyze.py")
    OUT.mkdir(exist_ok=True)
    run_date = data["run_date"]

    _csv(OUT / "daily_latest.csv", data["daily_rows"], DAILY_FIELDS)
    _csv(OUT / f"daily_{run_date}.csv", data["daily_rows"], DAILY_FIELDS)
    _csv(OUT / "period_campaign.csv", data["period_rows"], PERIOD_FIELDS)
    write_json(OUT / "daily_latest.json", data)

    dashboard = build_dashboard(data, config)
    privacy_scan(dashboard, "dashboard.html")
    (OUT / "dashboard.html").write_text(dashboard, encoding="utf-8")
    (OUT / "index.html").write_text(dashboard, encoding="utf-8")

    if config["sources"].get("product_users"):
        from cohort_report import build_reports
        reports = build_reports(data, config)
    else:
        reports = {page: (ROOT / "static" / page).read_text(encoding="utf-8")
                   for page in ("cohort.html", "funnel-by-source.html")}
    for page, content in reports.items():
        privacy_scan(content, page)
        (OUT / page).write_text(content, encoding="utf-8")

    for artifact in sorted(OUT.iterdir()):
        if artifact.suffix in (".csv", ".json", ".html", ".md"):
            privacy_scan(artifact.read_text(encoding="utf-8"), artifact.name)
    return data


# --------------------------------------------------------------- dashboard

def _fmt(value, digits=2, dash="—"):
    if value is None:
        return dash
    if isinstance(value, float):
        return f"{value:,.{digits}f}"
    return str(value)


PANELS = [
    ("chart-installs", "Installs per day", "Paid from native platforms; Organic from AppsFlyer."),
    ("chart-spend", "Spend per day", "Native paid spend by channel."),
    ("chart-impressions", "Impressions per day", "Native ad-platform and store-console impressions."),
    ("chart-play-devices", "Google Play device reach per day", "Daily unique devices per traffic source. Week/Month show device-days, not unique period reach. Sources overlap and are never added; missing days remain gaps."),
    ("chart-money", "Spend, revenue & ROI", "Paid spend, revenue and activity ROI."),
    ("chart-gap", "AppsFlyer attribution coverage", "AppsFlyer attributed installs ÷ native paid installs."),
    ("chart-cpi", "CPI per day", "Paid spend ÷ native installs."),
    ("chart-registration-cost", "Cost per registration", "Paid spend ÷ paid registrations on activity date."),
    ("chart-events", "Users & inventories by funnel stage per day", "AppsFlyer users and BigQuery inventories."),
    ("chart-funnel-drop", "Install → inventory conversion per day", "Inventory users ÷ AppsFlyer installs."),
    ("chart-estimated-credit", "Cost per modeled credit used", "Paid channels only. Paid spend ÷ BigQuery signatures modeled by install share; Meta unavailable."),
    ("chart-credit", "Cost per signed inventory & first-time signed user", "Product-wide BigQuery costs; Source and Platform filters do not apply."),
]

# papernest CAT design system (work/seo/design-system/design_tokens.css): colours,
# Avenir stack, 4px spacing, radius and shadow scales. Chart series map onto CAT
# families so every entity keeps one stable, distinguishable colour.
STYLE = """
:root{
  --page:#f7f7f9; --surface:#ffffff; --surface-2:#f6f5ff; --ink:#212430; --ink-2:#383c4c;
  --muted:#63697f; --grid:#e7e5e4; --axis:#d6d3d1; --line:#dde2f7;
  --brand:#5a52ff; --brand-dark:#3e38b2; --brand-bg:#f6f5ff; --on-brand:#ffffff;
  --source-apple:#5a52ff; --source-google:#fd9a00; --source-meta:#0c68d3; --source-organic:#02c5ae;
  --store-play:#00bc7d; --store-app:#79716b;
  --event-install:#fd9a00; --event-registration:#029281; --event-inventory:#5a52ff; --event-purchase:#79716b;
  --product-created:#8a85ff; --product-signed:#00bc7d;
  --mixed:#2d297f; --metric-spend:#212430; --metric-revenue:#fd9a00; --muted-mark:#a6a09b;
  --warn:#fffbeb; --warn-line:#fee685; --good:#007a55; --bad:#c70036;
  --shadow-card:0 2px 12px 1px rgba(127,131,152,.20); --shadow-pop:0 10px 15px rgba(0,0,0,.10),0 4px 6px rgba(0,0,0,.05);
  --font:"Avenir Next",Avenir,"Helvetica Neue",Arial,sans-serif;
}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){
  --page:#110f32; --surface:#1b194d; --surface-2:#2d297f; --ink:#ffffff; --ink-2:#ceccff;
  --muted:#aca8ff; --grid:#2d297f; --axis:#443ec1; --line:#2d297f;
  --brand:#8a85ff; --brand-dark:#aca8ff; --brand-bg:#2d297f; --on-brand:#110f32;
  --source-apple:#8a85ff; --source-google:#ffba00; --source-meta:#20a8df; --source-organic:#4dd5c5;
  --store-play:#00d492; --store-app:#a6a09b;
  --event-install:#ffba00; --event-registration:#4dd5c5; --event-inventory:#8a85ff; --event-purchase:#a6a09b;
  --product-created:#aca8ff; --product-signed:#00d492;
  --mixed:#ceccff; --metric-spend:#ffffff; --metric-revenue:#ffba00; --muted-mark:#79716b;
  --warn:#461901; --warn-line:#973c00; --good:#5ee9b5; --bad:#ff637e;
  --shadow-card:0 2px 12px 1px rgba(0,0,0,.35);
}}
:root[data-theme=dark]{
  --page:#110f32; --surface:#1b194d; --surface-2:#2d297f; --ink:#ffffff; --ink-2:#ceccff;
  --muted:#aca8ff; --grid:#2d297f; --axis:#443ec1; --line:#2d297f;
  --brand:#8a85ff; --brand-dark:#aca8ff; --brand-bg:#2d297f; --on-brand:#110f32;
  --source-apple:#8a85ff; --source-google:#ffba00; --source-meta:#20a8df; --source-organic:#4dd5c5;
  --store-play:#00d492; --store-app:#a6a09b;
  --event-install:#ffba00; --event-registration:#4dd5c5; --event-inventory:#8a85ff; --event-purchase:#a6a09b;
  --product-created:#aca8ff; --product-signed:#00d492;
  --mixed:#ceccff; --metric-spend:#ffffff; --metric-revenue:#ffba00; --muted-mark:#79716b;
  --warn:#461901; --warn-line:#973c00; --good:#5ee9b5; --bad:#ff637e;
  --shadow-card:0 2px 12px 1px rgba(0,0,0,.35);
}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font:14px/1.5 var(--font);-webkit-font-smoothing:antialiased}
.wrap{max-width:1280px;margin:0 auto;padding:24px 20px 64px}
.brandbar{display:flex;align-items:center;gap:12px;margin:0 0 20px}
.brandbar svg{height:24px;width:auto;display:block}
.brandbar .logo-dark{display:none}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .brandbar .logo-light{display:none}
  :root:not([data-theme=light]) .brandbar .logo-dark{display:block}}
:root[data-theme=dark] .brandbar .logo-light{display:none}
:root[data-theme=dark] .brandbar .logo-dark{display:block}
.page-nav{display:flex;gap:8px;margin-bottom:20px}
.page-nav a{font-size:12px;font-weight:600;color:var(--ink-2);background:var(--surface);border:1px solid var(--line);
  border-radius:9999px;padding:8px 16px;text-decoration:none}
.page-nav a:hover{border-color:var(--brand);color:var(--brand)}
.page-nav a[aria-current=page]{color:var(--on-brand);background:var(--brand);border-color:var(--brand)}
h1{font-size:30px;font-weight:800;margin:0 0 8px;letter-spacing:-.01em;color:var(--ink)}
h2{font-size:18px;font-weight:800;margin:32px 0 12px}
.updated{display:inline-block;margin:0 0 12px;padding:4px 12px;border-radius:9999px;
  background:var(--brand-bg);color:var(--brand);font-size:12px;font-weight:600}
.controls{display:flex;flex-wrap:wrap;gap:16px;align-items:center;padding:12px 16px;
  border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow-card);
  margin-bottom:20px;position:sticky;top:8px;background:var(--surface);z-index:5}
.group{display:flex;gap:4px;align-items:center}
.group span.name{font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-right:4px}
button{font:inherit;font-size:13px;font-weight:500;color:var(--ink-2);background:var(--surface);border:1px solid var(--line);
  border-radius:9999px;padding:4px 12px;cursor:pointer}
button:hover{border-color:var(--brand);color:var(--brand)}
button:focus-visible{outline:none;box-shadow:0 0 0 2px rgba(90,82,255,.25)}
button.on{background:var(--brand);color:var(--on-brand);border-color:var(--brand)}
.source-group{flex-wrap:wrap}
.source-toggle{display:inline-flex;align-items:center;gap:8px}
.source-toggle.on{background:var(--brand-bg);color:var(--ink);border-color:var(--line)}
.source-toggle i,.source-name i{display:inline-block;width:8px;height:8px;border-radius:2px;flex:none}
.source-toggle:not(.on){opacity:.52;text-decoration:line-through}
.calendar{gap:4px}
.calendar label{font-size:12px;color:var(--muted)}
.calendar input{font:inherit;font-size:12px;color:var(--ink-2);background:var(--surface);
  border:1px solid var(--line);border-radius:8px;padding:4px 8px;min-width:128px;color-scheme:light dark}
.calendar input:hover,.calendar input:focus{border-color:var(--brand);outline:none;box-shadow:0 0 0 2px rgba(90,82,255,.25)}
.calendar input[aria-invalid=true]{border-color:var(--bad)}
.date-error{font-size:12px;color:var(--bad);min-height:16px}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin:0 0 24px}
@media(max-width:1100px){.kpis{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:560px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px;
  display:flex;flex-direction:column;gap:4px;box-shadow:var(--shadow-card);border-top:4px solid var(--brand)}
.kpi .label{font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.kpi .value{font-size:24px;font-weight:800;line-height:1.15;color:var(--ink)}
.kpi .note{font-size:12px;color:var(--muted)}
.kpi .delta{align-self:flex-start;font-size:12px;font-weight:600;font-variant-numeric:tabular-nums;color:var(--muted);
  background:var(--surface-2);border-radius:6px;padding:2px 8px}
.kpi .delta.good{color:var(--good);background:color-mix(in srgb,var(--good) 12%,transparent)}
.kpi .delta.bad{color:var(--bad);background:color-mix(in srgb,var(--bad) 12%,transparent)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px 16px 12px;
  min-width:0;box-shadow:var(--shadow-card)}
.panel h3{font-size:16px;font-weight:800;margin:0 0 4px}
.panel .sub{font-size:12px;color:var(--muted);margin:0 0 12px;max-width:62ch}
.plot{height:250px;width:100%;min-width:0}
#chart-money .plot,#chart-gap .plot{height:290px}
#chart-events .plot{height:280px}
.plot svg{display:block;max-width:100%}
.grid line.grid{stroke:var(--grid);stroke-width:1}
line.grid{stroke:var(--grid);stroke-width:1}
line.axis{stroke:var(--axis);stroke-width:1}
text.tick{font-size:10px;fill:var(--muted);font-variant-numeric:tabular-nums}
text.value-label{font-size:10px;font-weight:600;font-variant-numeric:tabular-nums}
rect.hit{fill:transparent;outline:none}
rect.hit.hot{fill:var(--brand);fill-opacity:.06}
rect.hit:focus-visible{fill:var(--brand);fill-opacity:.1}
circle.dot{stroke:var(--surface);stroke-width:2}
.keys{display:flex;flex-wrap:wrap;gap:4px;margin-top:12px}
.key{display:inline-flex;align-items:center;gap:8px;font-size:12px;padding:4px 8px;border-radius:9999px;
  border:1px solid var(--line);background:transparent;color:var(--ink-2)}
.key i{width:8px;height:8px;border-radius:2px;display:inline-block}
.key.off{opacity:.4;text-decoration:line-through}
#tooltip{position:fixed;top:0;left:0;pointer-events:none;z-index:50;background:var(--surface);
  border:1px solid var(--line);border-radius:8px;padding:8px 12px;min-width:150px;box-shadow:var(--shadow-pop)}
.tt-title{font-size:12px;color:var(--muted);margin-bottom:4px;font-variant-numeric:tabular-nums}
.tt-row{display:flex;align-items:center;gap:8px;font-size:13px;line-height:1.7}
.tt-key{width:12px;height:2px;border-radius:2px;flex:none}
.tt-row strong{font-variant-numeric:tabular-nums}
.tt-label{color:var(--ink-2)}
.data-status{color:var(--ink-2);font-size:13px}
.callout{background:var(--warn);border:1px solid var(--warn-line);border-radius:12px;padding:12px 16px;margin:20px 0}
.callout ul{margin:8px 0 0;padding-left:20px}.callout li{margin:4px 0}
.cover{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin-top:4px}
.cover div{background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:12px;font-size:13px}
.cover .st{font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.cover .blocked{border-color:var(--warn-line);background:var(--warn)}
details{margin:16px 0 0;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 16px}
details ul{margin:8px 0 0;padding-left:20px}details li{margin:4px 0}
summary{cursor:pointer;font-size:13px;font-weight:600;color:var(--brand)}
.summary-section{margin-top:24px;background:var(--surface);border:1px solid var(--line);border-radius:12px;
  padding:16px 16px 12px;box-shadow:var(--shadow-card)}
.summary-section h2{font-size:18px;margin:0 0 4px}
.summary-section .sub{font-size:12px;color:var(--muted);margin:0 0 12px;max-width:90ch}
#summary-table-host{overflow-x:auto;border-radius:8px}
#summary-table-host table{border-collapse:separate;border-spacing:0;width:100%;min-width:1040px;font-size:12px}
#summary-table-host th,#summary-table-host td{padding:8px 12px;border-bottom:1px solid var(--line);
  text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
#summary-table-host th{font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:#ffffff;
  background:#212430;position:sticky;top:0}
#summary-table-host th:first-child,#summary-table-host td:first-child{text-align:left;position:sticky;left:0;
  background:var(--surface);z-index:1}
#summary-table-host th:first-child{background:#212430}
#summary-table-host tbody tr:nth-child(even) td{background:var(--surface-2)}
#summary-table-host tbody tr:hover td{background:color-mix(in srgb,var(--brand) 10%,var(--surface))}
#summary-table-host tfoot td{font-weight:800;border-bottom:0;border-top:2px solid var(--brand)}
#campaign-inventory-host h3{font-size:13px;margin:16px 0 8px}
#campaign-inventory-host .table-scroll{overflow-x:auto;border-radius:8px}
#campaign-inventory-host table{border-collapse:separate;border-spacing:0;width:100%;min-width:900px;font-size:12px}
#campaign-inventory-host th,#campaign-inventory-host td{padding:8px 12px;border-bottom:1px solid var(--line);
  text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
#campaign-inventory-host th{font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:#ffffff;
  background:#212430}
#campaign-inventory-host th:first-child,#campaign-inventory-host td:first-child{text-align:left;position:sticky;left:0;
  background:var(--surface);z-index:1}
#campaign-inventory-host th:first-child{background:#212430}
#campaign-inventory-host td:last-child{text-align:left;color:var(--muted)}
.coverage-badge{display:inline-block;margin:0 0 4px;padding:4px 12px;border-radius:12px;font-size:12px;font-weight:600;
  background:var(--brand-bg);color:var(--brand-dark);border:1px solid var(--line)}
.coverage-badge.warn{background:var(--warn);border-color:var(--warn-line);color:var(--ink)}
.source-name{display:inline-flex;align-items:center;gap:8px;font-weight:600}
.metric-mixed{color:var(--mixed);font-weight:800}
.empty{color:var(--muted);font-size:13px;padding:24px 0}
footer{color:var(--muted);font-size:12px;margin-top:32px}
@media(max-width:720px){.calendar{flex-wrap:wrap}}
@media(max-width:560px){.grid{grid-template-columns:1fr}.plot{height:220px}
  #chart-money .plot,#chart-gap .plot,#chart-events .plot{height:250px}
  .controls{position:static}.calendar input{min-width:120px}h1{font-size:24px}}
"""


# Same CAT mapping for the cohort/funnel pages, whose template keeps its own
# variable names; appended after their style so only colours, font and accents change.
REPORT_BRAND_STYLE = """
:root{--paper:#f7f7f9;--surface:#ffffff;--surface-2:#f6f5ff;--ink:#212430;--ink-2:#383c4c;--ink-3:#63697f;
  --line:#dde2f7;--line-2:#d6d3d1;--s-apple:#5a52ff;--s-google:#fd9a00;--s-meta:#0c68d3;--s-organic:#02c5ae;
  --s-pooled:#5a52ff;--warn:#973c00;--warn-bg:#fffbeb;--brand:#5a52ff;--brand-bg:#f6f5ff;--on-brand:#ffffff;
  --sans:"Avenir Next",Avenir,"Helvetica Neue",Arial,sans-serif}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])){
  --paper:#110f32;--surface:#1b194d;--surface-2:#2d297f;--ink:#ffffff;--ink-2:#ceccff;--ink-3:#aca8ff;
  --line:#2d297f;--line-2:#443ec1;--s-apple:#8a85ff;--s-google:#ffba00;--s-meta:#20a8df;--s-organic:#4dd5c5;
  --s-pooled:#8a85ff;--warn:#ffba00;--warn-bg:#461901;--brand:#8a85ff;--brand-bg:#2d297f;--on-brand:#110f32}}
:root[data-theme="dark"]{
  --paper:#110f32;--surface:#1b194d;--surface-2:#2d297f;--ink:#ffffff;--ink-2:#ceccff;--ink-3:#aca8ff;
  --line:#2d297f;--line-2:#443ec1;--s-apple:#8a85ff;--s-google:#ffba00;--s-meta:#20a8df;--s-organic:#4dd5c5;
  --s-pooled:#8a85ff;--warn:#ffba00;--warn-bg:#461901;--brand:#8a85ff;--brand-bg:#2d297f;--on-brand:#110f32}
h1,h2{font-weight:800}
header{border-bottom:2px solid var(--brand)}
.card,.kpis{border-radius:12px;box-shadow:0 2px 12px 1px rgba(127,131,152,.20)}
.page-nav a[aria-current=page]{color:var(--on-brand);background:var(--brand);border-color:var(--brand)}
.brandbar{display:flex;align-items:center;gap:12px;margin:0 0 20px}
.brandbar svg{height:24px;width:auto;display:block}
.brandbar .logo-dark{display:none}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .brandbar .logo-light{display:none}
  :root:not([data-theme=light]) .brandbar .logo-dark{display:block}}
:root[data-theme=dark] .brandbar .logo-light{display:none}
:root[data-theme=dark] .brandbar .logo-dark{display:block}
"""


def _logo_svg(name, css_class):
    svg = (ROOT / "static" / name).read_text(encoding="utf-8")
    return svg.replace("<svg ", f"<svg class='{css_class}' role='img' aria-label='papernest' ", 1)


def brand_bar():
    """papernest wordmark (official blue/white files, swapped by theme)."""
    return ("<div class='brandbar'>" + _logo_svg("papernest-logo-blue.svg", "logo-light")
            + _logo_svg("papernest-logo-white.svg", "logo-dark") + "</div>")


def _panel_html(panel_id, title, subtitle):
    return (f"<section class='panel' id='{panel_id}'><h3>{html.escape(title)}</h3>"
            f"<p class='sub'>{html.escape(subtitle)}</p><div class='plot'></div><div class='keys'></div></section>")


def _long_date(value):
    """`2026-07-29` -> `29 July 2026`. Anything unparseable is returned verbatim."""
    try:
        parsed = datetime.fromisoformat(str(value)).date()
    except (TypeError, ValueError):
        return str(value or "—")
    return f"{parsed.day} {parsed.strftime('%B')} {parsed.year}"


def build_dashboard(data, config):
    rows = [
        row for row in data["daily_rows"]
        if str(row.get("channel_display", "")).casefold() != "user_referral"
    ]
    payload = json.dumps({
        "daily_rows": rows,
        "store_impression_rows": data.get("store_impression_rows", []),
        "google_play_device_impression_rows": data.get("google_play_device_impression_rows", []),
        "product_inventory_rows": data.get("product_inventory_rows", []),
        "estimated_credit_rows": [
            row for row in data.get("estimated_credit_rows", [])
            if str(row.get("channel_display", "")).casefold() != "user_referral"
        ],
        "estimated_credit_summary": data.get("estimated_credit_summary", {}),
        "campaign_inventory_rows": data.get("campaign_inventory_rows", []),
        "campaign_inventory_summary": data.get("campaign_inventory_summary", {}),
        "metric_coverage": data.get("metric_coverage", {}),
        "confirmed_purchase_rows": data.get("confirmed_purchase_rows", []),
    }, default=str).replace("</", "<\\/")
    runtime = (ROOT / "dashboard.js").read_text(encoding="utf-8")
    notes = [
        "Paid installs and costs come from Apple Ads / Google Ads; Organic installs and in-app "
        "events come from AppsFlyer. EUR · France · iOS and Android. Descriptive monitoring only — no verdicts.",
        *data.get("source_reuse_notes", []),
    ]
    data_notes = ("<details class='data-status data-notes'><summary>Data notes</summary><ul>"
                  + "".join(f"<li>{html.escape(note)}</li>" for note in notes) + "</ul></details>")
    panels = "".join(_panel_html(*panel) for panel in PANELS)
    impression_coverage = [
        item for item in data.get("coverage", [])
        if item.get("metric") in ("impressions / clicks", "store impressions")
    ]
    coverage_items = "".join(
        f"<li><strong>{html.escape(item['metric'])}:</strong> "
        f"{html.escape(item['detail'])}</li>"
        for item in impression_coverage
    )
    for source in ("App Store", "Google Play Store"):
        dates = [row["date"] for row in data.get("store_impression_rows", [])
                 if row["source_display"] == source]
        if dates:
            coverage_items += f"<li>{html.escape(source)} impressions through {max(dates)}.</li>"
    device_dates = [row["date"] for row in data.get("google_play_device_impression_rows", [])]
    if device_dates:
        coverage_items += f"<li>Google Play Device reach through {max(device_dates)}; later days are unmeasured.</li>"
    coverage_items += "<li>Purchase events have their own measurement windows; missing columns are not zero purchases.</li>"
    for platform, metrics in data.get("metric_coverage", {}).items():
        windows = metrics.get("af_purchase", {}).get("windows", [])
        label = "; ".join(f"{start} → {end}" for start, end in windows) or "not measured"
        coverage_items += f"<li>{html.escape(platform)} purchase-user coverage: {html.escape(label)}. Counts outside these windows are unavailable.</li>"
    coverage_note = (
        "<details class='data-status'><summary>Data coverage · impression gaps are explicit</summary>"
        f"<ul>{coverage_items}</ul></details>" if coverage_items else ""
    )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>App EDL performances</title><style>{STYLE}</style></head><body>
<div class='wrap'>
{brand_bar()}
<h1>App EDL performances</h1>
<p class='updated'>Last updated: {html.escape(_long_date(data['run_date']))} · Data through: {html.escape(_long_date(config.get('date_end')))}</p>
{coverage_note}

<div class='controls'>
  <div class='group'><span class='name'>Range</span>
    <button type='button' data-range='7'>7d</button>
    <button type='button' data-range='30' class='on'>30d</button>
    <button type='button' data-range='90'>90d</button>
    <button type='button' data-range='0'>All</button></div>
  <div class='group'><span class='name'>Grain</span>
    <button type='button' data-grain='day' class='on'>Day</button>
    <button type='button' data-grain='week'>Week</button>
    <button type='button' data-grain='month'>Month</button></div>
  <div class='group calendar'><span class='name'>Calendar</span>
    <label for='date-from'>From</label><input id='date-from' type='date'>
    <label for='date-to'>To</label><input id='date-to' type='date'>
    <span class='date-error' id='date-error' role='status'></span></div>
  <div class='group'><span class='name'>Platform</span>
    <button type='button' data-platform='all' class='on'>All</button>
    <button type='button' data-platform='ios'>iOS</button>
    <button type='button' data-platform='android'>Android</button></div>
  <div class='group source-group' id='source-filters'><span class='name'>Source</span></div>
</div>

<div class='kpis' id='kpis'></div>
<p class='data-status' id='purchase-reconciliation' hidden></p>
<div class='grid'>{panels}</div>
<section class='summary-section' id='campaign-inventory' aria-labelledby='campaign-inventory-title'>
  <h2 id='campaign-inventory-title'>Cost per inventory by campaign</h2>
  <p class='sub'>Owners attributed by AppsFlyer in BigQuery, all their inventories on activity date, against native spend of the same campaign and days. Measured from {html.escape(_long_date(data.get('campaign_inventory_summary', {}).get('attribution_start', CAMPAIGN_ATTRIBUTION_START)))} only; earlier days are not available, never zero. Follows Range and Platform; Source and Grain do not apply.</p>
  <div id='campaign-inventory-host'></div>
</section>
<section class='summary-section' aria-labelledby='summary-title'>
  <h2 id='summary-title'>Performance by media source</h2>
  <p class='sub'>AppsFlyer-style summary for the active filters. Event columns sum daily unique users; they do not claim cross-day deduplication. Total ROI uses all active-source revenue against active paid spend.</p>
  <div id='summary-table-host'></div>
</section>

{data_notes}
<footer>On paid channels the platform export is the source of truth for spend and installs; AppsFlyer under-attributes them. Organic is AppsFlyer only. Events and revenue come from the daily Partners reports on activity dates; event values are sums of daily unique users and are not deduplicated across days. ROI includes paid and Organic revenue against paid spend: it is an activity-date view, not cohort ROI, and stays unavailable when revenue is not measured. Data stops at {html.escape(str(config.get('date_end', '—')))}. Aggregate output only — no user-level record reaches this page.</footer>
</div>
<div id='tooltip' hidden></div>
<script>window.__PAID_DAILY__ = {payload};</script>
<script>{runtime}</script>
</body></html>"""


def run_date_of(data):
    return str(data.get("run_date", ""))
