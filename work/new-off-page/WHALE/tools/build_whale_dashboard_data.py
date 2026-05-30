#!/usr/bin/env python3
"""Build the Italian WHALE payload consumed by the outreach dashboard tab."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = ROOT.parent / "outreach-publishers" / "dashboard"

GROWTH_FILE = ROOT / "Growth SEO Dashboard.xlsx"
IT_DASHBOARD_FILE = ROOT / "IT - Dashboard off page 🇮🇹.xlsx"
PUBLISHERS_FILE = ROOT / "DB Publishers IT.xlsx"
IT_DB_FILE = ROOT / "🇮🇹 IT Off-page DB.xlsx"


def clean(value):
    if value is None:
        return None
    if isinstance(value, (datetime, date)):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        value = re.sub(r"\s+", " ", value).strip()
        return value or None
    return value


def as_number(value):
    value = clean(value)
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return None


def as_int(value, default=0):
    num = as_number(value)
    if num is None:
        return default
    return int(round(num))


def as_iso(value):
    value = clean(value)
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    return text


def domain_from_url(value):
    value = clean(value)
    if not value:
        return None
    if "@" in value and not value.startswith("http"):
        return value.split("@", 1)[1].lower()
    candidate = value if re.match(r"^https?://", value) else f"https://{value}"
    parsed = urlparse(candidate)
    host = parsed.netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    return host or None


def read_table(path, sheet_name, header_row=1, first_data_row=None, headers=None):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet_name]
    rows = []
    header_values = headers
    if first_data_row is None:
        first_data_row = header_row + 1
    for idx, row in enumerate(ws.iter_rows(values_only=True), 1):
        if header_values is None and idx == header_row:
            header_values = [clean(v) or "" for v in row]
            continue
        if idx < first_data_row:
            continue
        if header_values is None:
            continue
        item = {}
        for pos, name in enumerate(header_values):
            if not name or pos >= len(row):
                continue
            item[str(name)] = clean(row[pos])
        if any(v is not None for v in item.values()):
            rows.append(item)
    wb.close()
    return rows


def extract_placements():
    rows = read_table(GROWTH_FILE, "Total Data", header_row=1)
    placements = []
    for row in rows:
        market = (row.get("Market") or "").strip().lower()
        project_type = (row.get("Type of project") or "").strip().lower()
        if market not in {"italy", "italia", "it", "🇮🇹"}:
            continue
        if "whale" not in project_type:
            continue
        rp_url = clean(row.get("RP"))
        backlink_url = clean(row.get("BL"))
        campaign = clean(row.get("Campaign Name")) or "Unassigned"
        topic = clean(row.get("Campaign Topic")) or clean(row.get("General Topic")) or "Unclassified"
        placement = {
            "date": as_iso(row.get("Date")),
            "week": as_int(row.get("Week"), None),
            "campaign": campaign,
            "topic": topic,
            "rp_url": rp_url,
            "publisher_domain": domain_from_url(rp_url) or clean(row.get("RD")) or "unknown",
            "dr": as_int(row.get("DR"), None),
            "backlink_url": backlink_url,
            "destination_domain": domain_from_url(backlink_url) or clean(row.get("Domain")),
            "new_rd": clean(row.get("New RD")) or "Unknown",
        }
        placements.append(placement)
    return placements


def extract_week_history():
    rows = read_table(IT_DASHBOARD_FILE, "Week-History", header_row=3)
    output = []
    for row in rows:
        week = as_int(row.get("Week"), None)
        if week is None:
            continue
        output.append({
            "week": week,
            "campaigns": as_int(row.get("Campaigns Launched")),
            "backlinks": as_int(row.get("Total Backlinks")),
            "rp": as_int(row.get("Total RP")),
            "new_rp": as_int(row.get("New RP")),
            "avg_dr": round(as_number(row.get("AVG DR")) or 0, 1),
            "email_sent": as_int(row.get("Sent-Email")),
            "destinations": {
                "prontobolletta": as_int(row.get("prontobolletta")),
                "energia-luce": as_int(row.get("energia-luce")),
                "prestoenergia": as_int(row.get("prestoenergia")),
                "papernest.it": as_int(row.get("Papernest.it")),
                "internet-casa": as_int(row.get("internet-casa")),
            },
            "comments": clean(row.get("Comments")),
        })
    return sorted(output, key=lambda r: r["week"], reverse=True)


def extract_campaign_history():
    rows = read_table(IT_DASHBOARD_FILE, "Campaigns-History", header_row=3)
    output = []
    for row in rows:
        campaign = clean(row.get("Campaigns"))
        if not campaign:
            continue
        output.append({
            "week": as_int(row.get("Week"), None),
            "campaign": campaign,
            "backlinks": as_int(row.get("Total Backlinks")),
            "rp": as_int(row.get("Total RP")),
            "new_rp": as_int(row.get("New RP")),
            "avg_dr": round(as_number(row.get("AVG DR")) or 0, 1),
            "email_sent": as_int(row.get("Sent-Email")),
            "destinations": {
                "prontobolletta": as_int(row.get("prontobolletta")),
                "energia-luce": as_int(row.get("energia-luce")),
                "prestoenergia": as_int(row.get("prestoenergia")),
                "papernest.it": as_int(row.get("Papernest.it")),
                "internet-casa": as_int(row.get("internet-casa")),
            },
            "comments": clean(row.get("Comments")),
        })
    return sorted(output, key=lambda r: (r["week"] or 0, r["backlinks"]), reverse=True)


def extract_current_campaigns():
    rows = read_table(IT_DASHBOARD_FILE, "Campaigns", header_row=4)
    output = []
    for row in rows:
        campaign = clean(row.get("Campaign"))
        if not campaign or campaign.lower() == "total":
            continue
        output.append({
            "campaign": campaign,
            "backlinks": as_int(row.get("Total BL (Manual)")),
            "rp": as_int(row.get("RP (manual)")),
            "new_rp": as_int(row.get("New RP")),
            "avg_dr": round(as_number(row.get("Average DR")) or 0, 1),
            "email_sent": as_int(row.get("Email Sent")),
            "destinations": {
                "prontobolletta": as_int(row.get("prontobolletta")),
                "energia-luce": as_int(row.get("energia-luce")),
                "prestoenergia": as_int(row.get("prestoenergia")),
                "papernest.it": as_int(row.get("Papernest.it")),
                "internet-casa": as_int(row.get("internet-casa")),
            },
        })
    return output


def extract_publishers():
    publisher_rows = []

    def add_rows(rows, source, default_status=None):
        for row in rows:
            email = clean(row.get("Email"))
            domain = clean(row.get("Domain")) or domain_from_url(email)
            if not email and not domain:
                continue
            publisher_rows.append({
                "email": email,
                "status": clean(row.get("Subscribed?")) or default_status or "Unknown",
                "domain": domain,
                "dr": as_int(row.get("DR"), None),
                "backlinks": as_int(row.get("How many BL\nwe have from them") or row.get("How many BL we have from them")),
                "example_campaign": clean(row.get("Example campaign that they published")),
                "topic": clean(row.get("Topic")),
                "comment": clean(row.get("Comment")),
                "info": clean(row.get("NEW INFO")),
                "source": source,
            })

    add_rows(read_table(PUBLISHERS_FILE, "Publishers 2026 !!", header_row=1), "Publishers 2026")
    add_rows(read_table(PUBLISHERS_FILE, "Publishers CLEANED 2026", header_row=1), "Publishers cleaned")
    add_rows(
        read_table(
            PUBLISHERS_FILE,
            "Unsubscribed - aggiornato 1105",
            headers=["Email", "Subscribed?", "DR", "Domain", "How many BL\nwe have from them", "Example campaign that they published", "Topic", "Comment", "NEW INFO"],
            first_data_row=1,
        ),
        "Unsubscribed",
        "Unsubscribed",
    )
    add_rows(read_table(PUBLISHERS_FILE, "Not found Emails", header_row=1), "Not found")

    merged = {}
    for row in publisher_rows:
        key = (row.get("email") or row.get("domain") or "").lower()
        if not key:
            continue
        current = merged.get(key)
        if not current:
            merged[key] = row
            continue
        for field in ("domain", "email", "topic", "comment", "info", "example_campaign"):
            if not current.get(field) and row.get(field):
                current[field] = row[field]
        if row.get("dr") is not None and (current.get("dr") is None or row["dr"] > current["dr"]):
            current["dr"] = row["dr"]
        if row.get("backlinks") and row["backlinks"] > current.get("backlinks", 0):
            current["backlinks"] = row["backlinks"]
        if current.get("status") in {"Unknown", ""} and row.get("status"):
            current["status"] = row["status"]
    return sorted(merged.values(), key=lambda r: (r.get("status") != "Subscribed", -(r.get("dr") or 0), r.get("domain") or ""))


def extract_reports():
    rows = read_table(GROWTH_FILE, "✍️ Reports History", header_row=1)
    reports = []
    current = None
    for row in rows:
        markets = clean(row.get("Markets"))
        topic = clean(row.get("Topic"))
        if markets or topic:
            current = {
                "status": clean(row.get("Status")),
                "markets": markets,
                "topic": topic,
                "launch_date": as_iso(row.get("Date of launch")),
                "title": clean(row.get("Title")),
                "focus": clean(row.get("Focus")),
                "docs": clean(row.get("Docs")),
                "data_sheet": clean(row.get("Data Sheet")),
                "placements": [],
            }
            if markets and ("🇮🇹" in markets or "ital" in markets.lower() or markets.upper() == "IT"):
                reports.append(current)
            else:
                current = None
        if current and clean(row.get("Published (with backlink)")):
            current["placements"].append({
                "url": clean(row.get("Published (with backlink)")),
                "dr": as_int(row.get("DR"), None),
                "type": clean(row.get("BL / Mention")),
                "target": clean(row.get("Target")),
                "converted_by": clean(row.get("Converted by")),
                "publication_date": as_iso(row.get("Date of publication")),
            })
    return reports


def extract_resources():
    resources = []
    for sheet in ("THE WHALE", "REPORTING", "RISORSE COMPLETE"):
        for row in read_table(IT_DB_FILE, sheet, header_row=2):
            name = clean(row.get("FILE"))
            url = clean(row.get("URL"))
            if not name and not url:
                continue
            resources.append({
                "section": sheet,
                "name": name,
                "url": url,
                "description": clean(row.get("Contenuto")),
            })
    seen = set()
    deduped = []
    for item in resources:
        key = (item.get("name"), item.get("url"))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


def build_campaigns(placements, campaign_history):
    by_campaign = defaultdict(list)
    for placement in placements:
        by_campaign[placement["campaign"]].append(placement)

    history_by_campaign = defaultdict(list)
    for row in campaign_history:
        history_by_campaign[row["campaign"]].append(row)

    campaigns = []
    for name, rows in by_campaign.items():
        unique_rp = len({r["rp_url"] for r in rows if r.get("rp_url")})
        unique_publishers = len({r["publisher_domain"] for r in rows if r.get("publisher_domain")})
        dr_values = [r["dr"] for r in rows if isinstance(r.get("dr"), int)]
        date_values = sorted([r["date"] for r in rows if r.get("date")])
        topic = Counter(r["topic"] for r in rows if r.get("topic")).most_common(1)
        new_rd_count = sum(1 for r in rows if str(r.get("new_rd", "")).lower().startswith("yes"))
        history = history_by_campaign.get(name, [])
        email_sent = max([h["email_sent"] for h in history] or [0])
        campaigns.append({
            "name": name,
            "topic": topic[0][0] if topic else "Unclassified",
            "backlinks": len(rows),
            "unique_rp": unique_rp,
            "publishers": unique_publishers,
            "new_rd": new_rd_count,
            "avg_dr": round(sum(dr_values) / len(dr_values), 1) if dr_values else None,
            "first_date": date_values[0] if date_values else None,
            "last_date": date_values[-1] if date_values else None,
            "email_sent": email_sent,
            "weeks": sorted({h["week"] for h in history if h.get("week")}, reverse=True),
            "history": history[:8],
            "samples": [
                r["rp_url"]
                for r in sorted(rows, key=lambda r: (r.get("date") or "", r.get("dr") or 0), reverse=True)
                if r.get("rp_url")
            ][:5],
        })
    return sorted(campaigns, key=lambda c: (c["backlinks"], c["unique_rp"], c.get("avg_dr") or 0), reverse=True)


def compute_meta(placements, weekly, current_campaigns, campaigns, publishers, reports):
    dr_values = [p["dr"] for p in placements if isinstance(p.get("dr"), int)]
    unique_rp = {p["rp_url"] for p in placements if p.get("rp_url")}
    unique_publishers = {p["publisher_domain"] for p in placements if p.get("publisher_domain")}
    unique_destinations = {p["destination_domain"] for p in placements if p.get("destination_domain")}
    subscribed = sum(1 for p in publishers if str(p.get("status", "")).lower() == "subscribed")
    unsubscribed = sum(1 for p in publishers if "unsubscribe" in str(p.get("status", "")).lower())
    current_batch = {
        "campaigns": len(current_campaigns),
        "backlinks": sum(c["backlinks"] for c in current_campaigns),
        "rp": sum(c["rp"] for c in current_campaigns),
        "new_rp": sum(c["new_rp"] for c in current_campaigns),
        "email_sent": sum(c["email_sent"] for c in current_campaigns),
        "avg_dr": round(
            sum(c["avg_dr"] for c in current_campaigns if c.get("avg_dr")) /
            max(1, len([c for c in current_campaigns if c.get("avg_dr")])),
            1
        ),
    }
    return {
        "market": "Italy",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_backlinks": len(placements),
        "unique_published_articles": len(unique_rp),
        "unique_publishers": len(unique_publishers),
        "destination_domains": len(unique_destinations),
        "campaigns": len([c for c in campaigns if c["name"] != "Unassigned"]),
        "avg_dr": round(sum(dr_values) / len(dr_values), 1) if dr_values else 0,
        "new_rd": sum(1 for p in placements if str(p.get("new_rd", "")).lower().startswith("yes")),
        "email_sent_tracked": sum(w["email_sent"] for w in weekly),
        "weeks_tracked": len(weekly),
        "publisher_contacts": len(publishers),
        "subscribed_publishers": subscribed,
        "unsubscribed_publishers": unsubscribed,
        "reports_tracked": len(reports),
        "current_batch": current_batch,
    }


def build_payload():
    placements = extract_placements()
    weekly = extract_week_history()
    current_campaigns = extract_current_campaigns()
    campaign_history = extract_campaign_history()
    publishers = extract_publishers()
    reports = extract_reports()
    resources = extract_resources()
    campaigns = build_campaigns(placements, campaign_history)
    topics = Counter(p["topic"] for p in placements if p.get("topic"))
    destinations = Counter(p["destination_domain"] for p in placements if p.get("destination_domain"))
    return {
        "meta": compute_meta(placements, weekly, current_campaigns, campaigns, publishers, reports),
        "sources": [
            {"file": GROWTH_FILE.name, "sheets": ["Total Data", "✍️ Reports History"]},
            {"file": IT_DASHBOARD_FILE.name, "sheets": ["Week-History", "Campaigns-History"]},
            {"file": PUBLISHERS_FILE.name, "sheets": ["Publishers 2026 !!", "Publishers CLEANED 2026", "Unsubscribed - aggiornato 1105", "Not found Emails"]},
            {"file": IT_DB_FILE.name, "sheets": ["THE WHALE", "REPORTING", "RISORSE COMPLETE"]},
        ],
        "weekly": weekly,
        "current_campaigns": current_campaigns,
        "campaigns": campaigns,
        "campaign_history": campaign_history,
        "placements": sorted(placements, key=lambda r: (r.get("date") or "", r.get("dr") or 0), reverse=True),
        "publishers": publishers,
        "reports": reports,
        "resources": resources,
        "topics": [{"name": name, "count": count} for name, count in topics.most_common()],
        "destinations": [{"domain": name, "count": count} for name, count in destinations.most_common()],
    }


def main():
    payload = build_payload()
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    out = DASHBOARD_DIR / "whale_data.js"
    text = "window.WHALE_DATA = "
    text += json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str)
    text += ";\n"
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")
    print(json.dumps(payload["meta"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
