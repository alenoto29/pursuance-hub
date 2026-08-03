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
from datetime import date, datetime, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
STAGING_ROOT = Path.home() / "paid-daily-exports"
EXPORT_START = "2026-05-01"          # native spend history (Apple/Google)
APPSFLYER_START = "2026-06-29"        # first install AppsFlyer actually recorded; earlier days are not_available
WINDOW_IN_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})_{1,2}(\d{4}-\d{2}-\d{2})")
GOOGLE_WINDOW = re.compile(r"([A-Z][a-z]+ \d{1,2}, \d{4})\s*-\s*([A-Z][a-z]+ \d{1,2}, \d{4})")
APPLE_WINDOW = re.compile(r"(?:Start|End) Date:\s*([A-Z][a-z]+ \d{1,2}, \d{4})")

# Sources that decide numbers: missing one stops the run.
REQUIRED = (
    "apple_daily", "google_daily_clicks", "google_daily_impr", "google_campaign_period",
    "af_daily_installs_ios", "af_daily_installs_android",
    "af_partners_daily_ios", "af_partners_daily_android",
)
# Read when supplied, absent without drama. The three manual CSVs became obsolete on
# 2026-08-03: Apple's export now reaches date_end, and the daily partners report carries
# the events and revenue that used to be transcribed from charts.
OPTIONAL = (
    "af_partners_period", "af_daily_purchase_count",
    "af_raw_organic_installs", "af_raw_organic_events",
    "manual_apple_cost", "manual_events", "manual_revenue",
)
# Exports Alessandro also downloads but the pipeline does not read: named so the
# report says "not used" instead of crying "unknown file".
UNUSED = {
    "af_table_source_campaign": "Media source × Campaign table — superseded by the partners report",
    "af_table_source": "Media source totals table — superseded by the partners report",
    "af_bar_installs": "assisted installs bar widget — not part of the daily table",
}
# Files that look right but carry the wrong grain: reported and never used.
REJECTED = {
    "apple_ad_group": "Apple ad-group report: covers one ad group, not the campaign. "
                      "Re-download the campaign-level report per date.",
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
    first, second, _third = _peek(path)
    if first.startswith("Campaign:") and "(ID:" in first:
        # An ad-group report also opens with `Campaign:`; its rows cover one ad group,
        # not the campaign. The pipeline would read it as campaign-level and undercount.
        return "apple_ad_group" if second.startswith("Ad Group:") else "apple_daily"
    if first.strip() == "Campaign report":
        return "google_campaign_period"

    cols = _header_set(first)
    # Partners report first: it also carries Date and Clicks, and would otherwise be
    # mistaken for a Google chart export. A Date column makes it the daily variant.
    if any(cell.startswith("Media Source (pid)") for cell in cols):
        return "af_partners_daily" if "Date" in cols else "af_partners_period"
    # Google splits the chart across two exports because it will not give clicks and
    # impressions together. Which columns come along varies; `Impr.` decides.
    if {"Date", "Cost", "Impr."} <= cols:
        return "google_daily_impr"
    if {"Date", "Clicks"} <= cols and "Impr." not in cols:
        return "google_daily_clicks"
    if cols == {"Media source", "Date", "Installs appsflyer"}:
        return "af_daily_installs"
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

    Returns (platform, reason_when_undecidable). A file holding both paid sources is
    the unfiltered All-platforms export: its totals are the sum of the other two and
    using it as either one would double-count.
    """
    sources = _column_values(path, "Media source")
    apple, google = "apple search ads" in sources, "googleadwords_int" in sources
    if apple and google:
        return None, "holds both paid sources: this is the All-platforms export, not iOS or Android"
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

def collect(source_dir):
    """Classify every CSV in source_dir. Newest mtime wins when a key repeats."""
    found, unknown, ambiguous, unused, rejected, not_wired = {}, [], [], [], [], []
    rejected_ad_hoc = []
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
        if key == "af_raw":
            key, why = disambiguate_raw(path)
            if key is None:
                bucket = ambiguous if "mixed" in why else rejected_ad_hoc
                bucket.append((path, "af_raw", why))
                continue
        previous = found.get(key)
        if previous is None or path.stat().st_mtime > previous.stat().st_mtime:
            found[key] = path
    rejected.extend((key, path, why) for path, key, why in rejected_ad_hoc)
    return found, unknown, ambiguous, unused, rejected, not_wired


DATE_COLUMN = {
    "apple_daily": "Period Start", "google_daily_clicks": "Date", "google_daily_impr": "Date",
    "af_daily_installs_ios": "Date", "af_daily_installs_android": "Date",
    "af_daily_purchase_count": "Date", "manual_apple_cost": "date",
    "manual_events": "date", "manual_revenue": "date",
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
    for fmt in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y", "%a, %b %d, %Y", "%a, %B %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def coverage(found, date_end):
    """Which sources stop before date_end — a stale download mixed in with fresh ones."""
    spans, stale = {}, []
    for key, path in found.items():
        column = DATE_COLUMN.get(key)
        if not column:
            continue
        span = _dates_in(path, column)
        if span is None:
            continue
        spans[key] = span
    for key, span in spans.items():
        if span[1] >= date_end:
            continue
        # Apple settles spend a few days late by design; manual_apple_cost exists to
        # cover exactly that tail. Only flag it when the tail is uncovered too.
        if key == "apple_daily":
            manual = spans.get("manual_apple_cost")
            if manual and manual[1] >= date_end:
                continue
        stale.append((key, span[1], found[key].name))
    return spans, stale


def google_vintage_conflict(found):
    """The two Google chart exports must be the same download vintage.

    Google restates cost and conversions: two exports taken days apart disagree on
    the same day, and merging them mixes vintages without any flag downstream.
    """
    if not {"google_daily_clicks", "google_daily_impr"} <= found.keys():
        return []
    def costs(path):
        with path.open(encoding="utf-8-sig", errors="replace") as handle:
            rows = list(csv.DictReader(handle))
        if not rows or "Cost" not in rows[0]:
            return {}          # a clicks-only export carries no cost to compare
        return {(row["Date"] or "").strip(): (row.get("Cost") or "").strip() for row in rows}
    clicks, impr = costs(found["google_daily_clicks"]), costs(found["google_daily_impr"])
    return sorted(
        (day, clicks[day], impr[day])
        for day in clicks.keys() & impr.keys() if clicks[day] != impr[day]
    )


def stage(found, staging_dir, dry_run=False):
    """Copy the recognised files into a dated folder under canonical names."""
    staged = {}
    if not dry_run:
        staging_dir.mkdir(parents=True, exist_ok=True)
    for key, path in found.items():
        target = staging_dir / f"{key}.csv"
        if not dry_run and path.resolve() != target.resolve():
            shutil.copy2(path, target)
        staged[key] = target
    return staged


# ---------------------------------------------------------------- manifest

def _timezone_of(path):
    """The partners export writes its timezone into the download name."""
    if "Europe_Paris" in path.name:
        return "Europe/Paris"
    return "UTC" if "_UTC" in path.name else "unknown"


def build_manifest(staged, found, run_date, date_end, partners_window=None):
    google_window = window_of("google_campaign_period", found["google_campaign_period"]) \
        if "google_campaign_period" in found else None

    template = json.loads((PROJECT / "config.example.json").read_text(encoding="utf-8"))
    config = dict(template)
    config["run_date"] = run_date
    config["date_end"] = date_end
    config["appsflyer_start"] = APPSFLYER_START
    config["sources"] = {
        "apple_daily": {"path": str(staged["apple_daily"])},
        "google_daily": {
            "paths": [str(staged["google_daily_clicks"]), str(staged["google_daily_impr"])],
            "platform": "android",
        },
        "google_campaign_period": {
            "path": str(staged["google_campaign_period"]),
            "window": google_window,
        },
        "af_daily_installs": [
            {"path": str(staged["af_daily_installs_ios"]), "platform": "ios", "timezone": "UTC"},
            {"path": str(staged["af_daily_installs_android"]), "platform": "android", "timezone": "UTC"},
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

    conflicts = google_vintage_conflict(found)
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
    # A rejected file never blocks: it is a download we correctly refuse to use, and if
    # refusing it left a real gap the missing-source check has already fired.
    if missing or ambiguous or conflicts:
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
    windows = {
        "af_partners_period": manifest["sources"]["af_partners_period"]["window"],
        "google_campaign_period": manifest["sources"]["google_campaign_period"]["window"],
    }
    for key, window in windows.items():
        print(f"window    {key}: {window[0]} → {window[1]}" if window
              else f"window    {key}: UNKNOWN")
    if windows["af_partners_period"] and windows["google_campaign_period"] \
            and windows["af_partners_period"] != windows["google_campaign_period"]:
        print("WARNING   the two period tables cover different windows — their totals "
              "are not comparable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
