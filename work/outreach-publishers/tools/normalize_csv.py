"""
Normalizes the 3 market CSVs (IT, ES, FR) into a single unified JSON for the dashboard.

Input:  work/outreach-publishers/input/DB Journalists - {flag} General DB.csv
Output: work/outreach-publishers/dashboard/data.js

Run:    python3 work/outreach-publishers/tools/normalize_csv.py

The output is a JS file that assigns `window.DASHBOARD_DATA = {...}` so the
dashboard HTML can load it with a simple <script> tag. No server needed.
"""

import csv
import json
import re
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).parent.parent
INPUT_DIR = ROOT / "input"
OUTPUT_JS = ROOT / "dashboard" / "data.js"
OUTPUT_JSON = ROOT / "dashboard" / "data.json"

IT_CSV = INPUT_DIR / "DB Journalists - 🇮🇹 General DB.csv"
ES_CSV = INPUT_DIR / "DB Journalists - 🇪🇸 General DB.csv"
FR_CSV = INPUT_DIR / "DB Journalists - 🇫🇷 General DB (1).csv"


def clean(val: str) -> str:
    """Strip whitespace, collapse internal whitespace, normalize dashes."""
    if not val:
        return ""
    val = val.strip()
    if val in ("-", "—", "–", "N/A", "n/a", "NA", "-\n"):
        return ""
    return val


def parse_date(raw: str) -> str:
    """Parse DD/MM/YYYY → YYYY-MM-DD. Returns empty string on failure."""
    raw = clean(raw)
    if not raw:
        return ""
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def parse_int(raw: str) -> int:
    """Parse string to int, return 0 on failure."""
    raw = clean(raw)
    if not raw:
        return 0
    try:
        return int(float(raw))
    except (ValueError, TypeError):
        return 0


def parse_topics(raw: str) -> list[str]:
    """Split comma-separated topics, clean each, deduplicate preserving order."""
    raw = clean(raw)
    if not raw:
        return []
    seen = set()
    result = []
    for t in re.split(r"[,;/]", raw):
        t = t.strip().title()
        if t and t.lower() not in seen and t != "-":
            seen.add(t.lower())
            result.append(t)
    return result


# ── IT Parser ──────────────────────────────────────────────────────────

def parse_it() -> list[dict]:
    rows = []
    last_pub = {"publisher": "", "domain": "", "dr": 0, "topic_newspaper": ""}

    with open(IT_CSV, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip header

        for row in reader:
            if len(row) < 10:
                continue

            # Forward-fill publisher info
            pub = clean(row[1])
            if pub:
                last_pub = {
                    "publisher": pub,
                    "domain": clean(row[2]),
                    "dr": parse_int(row[3]),
                    "topic_newspaper": clean(row[4]) if len(row) > 4 else "",
                }

            first_name = clean(row[5]) if len(row) > 5 else ""
            last_name = clean(row[6]) if len(row) > 6 else ""

            # Skip rows with no name and no email
            email = clean(row[9]) if len(row) > 9 else ""
            if not first_name and not email:
                continue

            entry = {
                "market": "IT",
                "publisher": last_pub["publisher"],
                "domain": last_pub["domain"],
                "dr": last_pub["dr"],
                "media_group": "",
                "media_type": "",
                "region": clean(row[21]) if len(row) > 21 else "",
                "first_name": first_name,
                "last_name": last_name,
                "job_title": "",
                "email": email,
                "email_type": clean(row[8]) if len(row) > 8 else "",
                "email_status": clean(row[7]) if len(row) > 7 else "",
                "response_status": clean(row[10]) if len(row) > 10 else "",
                "linkedin": clean(row[20]) if len(row) > 20 else "",
                "author_page": clean(row[19]) if len(row) > 19 else "",
                "twitter": "",
                "phone": clean(row[18]) if len(row) > 18 else "",
                "topics": parse_topics(row[14] if len(row) > 14 else ""),
                "main_topic": clean(last_pub["topic_newspaper"]),
                "reports_sent": parse_topics(row[12] if len(row) > 12 else ""),
                "reports_count": parse_int(row[13] if len(row) > 13 else ""),
                "last_contacted": parse_date(row[15] if len(row) > 15 else ""),
                "priority": "",
                "notes": clean(row[17]) if len(row) > 17 else "",
                "linkedin_status": clean(row[22]) if len(row) > 22 else "",
                "contacted_by": "",
            }
            rows.append(entry)

    return rows


# ── ES Parser ──────────────────────────────────────────────────────────

def parse_es() -> list[dict]:
    rows = []
    last_pub = {"publisher": "", "domain": "", "dr": 0, "authority": "", "media_type": ""}

    with open(ES_CSV, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip header

        for row in reader:
            if len(row) < 9:
                continue

            pub = clean(row[0])
            if pub:
                last_pub = {
                    "publisher": pub,
                    "domain": clean(row[1]),
                    "dr": parse_int(row[3]),
                    "authority": clean(row[2]),
                    "media_type": clean(row[21]) if len(row) > 21 else "",
                }

            first_name = clean(row[4]) if len(row) > 4 else ""
            last_name = clean(row[5]) if len(row) > 5 else ""
            email = clean(row[8]) if len(row) > 8 else ""
            if not first_name and not email:
                continue

            entry = {
                "market": "ES",
                "publisher": last_pub["publisher"],
                "domain": last_pub["domain"],
                "dr": last_pub["dr"],
                "media_group": "",
                "media_type": last_pub.get("media_type", ""),
                "region": "",
                "first_name": first_name,
                "last_name": last_name,
                "job_title": clean(row[19]) if len(row) > 19 else "",
                "email": email,
                "email_type": clean(row[7]) if len(row) > 7 else "",
                "email_status": clean(row[6]) if len(row) > 6 else "",
                "response_status": clean(row[9]) if len(row) > 9 else "",
                "linkedin": clean(row[15]) if len(row) > 15 else "",
                "author_page": clean(row[20]) if len(row) > 20 else "",
                "twitter": clean(row[18]) if len(row) > 18 else "",
                "phone": clean(row[23]) if len(row) > 23 else "",
                "topics": parse_topics(row[14] if len(row) > 14 else ""),
                "main_topic": "",
                "reports_sent": parse_topics(row[12] if len(row) > 12 else ""),
                "reports_count": parse_int(row[13] if len(row) > 13 else ""),
                "last_contacted": parse_date(row[10] if len(row) > 10 else ""),
                "priority": clean(row[22]) if len(row) > 22 else "",
                "notes": clean(row[24]) if len(row) > 24 else "",
                "linkedin_status": clean(row[16]) if len(row) > 16 else "",
                "contacted_by": "",
            }
            rows.append(entry)

    return rows


# ── FR Parser ──────────────────────────────────────────────────────────

def parse_fr() -> list[dict]:
    rows = []
    last_pub = {"publisher": "", "domain": "", "dr": 0, "media_group": "", "region": ""}

    with open(FR_CSV, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip group header row
        next(reader)  # skip column header row

        for row in reader:
            if len(row) < 9:
                continue

            # FR has media_group in col 0, publisher in col 1
            media_group = clean(row[0])
            pub = clean(row[1])
            if pub:
                last_pub = {
                    "publisher": pub,
                    "domain": clean(row[2]),
                    "dr": parse_int(row[4]),
                    "media_group": media_group if media_group else last_pub.get("media_group", ""),
                    "region": clean(row[5]) if len(row) > 5 else "",
                }
            elif media_group:
                last_pub["media_group"] = media_group

            first_name = clean(row[6]) if len(row) > 6 else ""
            last_name = clean(row[7]) if len(row) > 7 else ""
            email = clean(row[9]) if len(row) > 9 else ""
            if not first_name and not email:
                continue

            entry = {
                "market": "FR",
                "publisher": last_pub["publisher"],
                "domain": last_pub["domain"],
                "dr": last_pub["dr"],
                "media_group": last_pub.get("media_group", ""),
                "media_type": "",
                "region": last_pub.get("region", ""),
                "first_name": first_name,
                "last_name": last_name,
                "job_title": clean(row[8]) if len(row) > 8 else "",
                "email": email,
                "email_type": clean(row[10]) if len(row) > 10 else "",
                "email_status": clean(row[11]) if len(row) > 11 else "",
                "response_status": "",
                "linkedin": clean(row[12]) if len(row) > 12 else "",
                "author_page": "",
                "twitter": "",
                "phone": clean(row[21]) if len(row) > 21 else "",
                "topics": parse_topics(row[16] if len(row) > 16 else ""),
                "main_topic": clean(row[18]) if len(row) > 18 else "",
                "reports_sent": parse_topics(row[20] if len(row) > 20 else ""),
                "reports_count": len(parse_topics(row[20] if len(row) > 20 else "")),
                "last_contacted": parse_date(row[22] if len(row) > 22 else ""),
                "priority": "",
                "notes": "",
                "linkedin_status": clean(row[14]) if len(row) > 14 else "",
                "contacted_by": clean(row[15]) if len(row) > 15 else "",
            }
            rows.append(entry)

    return rows


# ── Aggregation ────────────────────────────────────────────────────────

def compute_stats(journalists: list[dict]) -> dict:
    """Compute dashboard KPI stats from journalist list."""
    markets = {"IT": [], "ES": [], "FR": []}
    for j in journalists:
        markets[j["market"]].append(j)

    publishers_per_market = {}
    for m, jlist in markets.items():
        publishers_per_market[m] = len({j["publisher"] for j in jlist if j["publisher"]})

    total_contacted = sum(1 for j in journalists if j["last_contacted"])
    total_with_reports = sum(1 for j in journalists if j["reports_count"] > 0)

    # Collect all unique topics
    all_topics = set()
    for j in journalists:
        all_topics.update(j["topics"])
        if j["main_topic"]:
            all_topics.add(j["main_topic"].title())

    return {
        "total_journalists": len(journalists),
        "total_publishers": sum(publishers_per_market.values()),
        "total_contacted": total_contacted,
        "total_with_reports": total_with_reports,
        "per_market": {
            m: {
                "journalists": len(jlist),
                "publishers": publishers_per_market[m],
                "contacted": sum(1 for j in jlist if j["last_contacted"]),
                "with_reports": sum(1 for j in jlist if j["reports_count"] > 0),
            }
            for m, jlist in markets.items()
        },
        "all_topics": sorted(all_topics),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }


# ── Main ───────────────────────────────────────────────────────────────

def main():
    print("Parsing IT...")
    it = parse_it()
    print(f"  → {len(it)} journalists, {len({j['publisher'] for j in it})} publishers")

    print("Parsing ES...")
    es = parse_es()
    print(f"  → {len(es)} journalists, {len({j['publisher'] for j in es})} publishers")

    print("Parsing FR...")
    fr = parse_fr()
    print(f"  → {len(fr)} journalists, {len({j['publisher'] for j in fr})} publishers")

    all_journalists = it + es + fr
    print(f"\nTotal: {len(all_journalists)} journalists")

    stats = compute_stats(all_journalists)

    data = {
        "_meta": stats,
        "journalists": all_journalists,
    }

    OUTPUT_JS.parent.mkdir(parents=True, exist_ok=True)
    js_content = "// Auto-generated by normalize_csv.py — DO NOT EDIT\n"
    js_content += f"// Generated: {stats['generated']}\n"
    js_content += "window.DASHBOARD_DATA = "
    js_content += json.dumps(data, ensure_ascii=False, indent=None)
    js_content += ";\n"

    OUTPUT_JS.write_text(js_content, encoding="utf-8")

    # Also write pure JSON for skill/agent consumption
    json_content = json.dumps(data, ensure_ascii=False, indent=2)
    OUTPUT_JSON.write_text(json_content, encoding="utf-8")

    print(f"\n✅ Output: {OUTPUT_JS}")
    print(f"   JS size:   {OUTPUT_JS.stat().st_size / 1024:.1f} KB")
    print(f"   JSON size: {OUTPUT_JSON.stat().st_size / 1024:.1f} KB")
    print(f"   Publishers: {stats['total_publishers']}")
    print(f"   Journalists: {stats['total_journalists']}")
    print(f"   Topics: {len(stats['all_topics'])}")


if __name__ == "__main__":
    main()
