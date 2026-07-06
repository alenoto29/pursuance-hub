"""
Normalizes all market CSVs (IT, ES, FR) into a single unified JSON for the dashboard.

Processes:
  1. General DB CSVs (position-based parsers, most complete data)
  2. Campaign-specific CSVs (header-based parser, adds campaign tag)

Deduplication: by email — General DB wins, campaigns enrich with campaign tags.

Input:  work/seo/outreach-publishers/input/DB Journalists - *.csv
Output: work/seo/outreach-publishers/dashboard/data.js + data.json

Run:    python3 work/seo/outreach-publishers/tools/normalize_csv.py
"""

import csv
import json
import re
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).parent.parent
INPUT_DIR = ROOT / "input"
ENTITIES_DIR = ROOT / "entities"
REFERENCES_DIR = ROOT / "references"
OUTPUT_JS = ROOT / "dashboard" / "data.js"
OUTPUT_JSON = ROOT / "dashboard" / "data.json"

IT_CSV = INPUT_DIR / "DB Journalists - 🇮🇹 General DB.csv"
ES_CSV = INPUT_DIR / "DB Journalists - 🇪🇸 General DB.csv"
FR_CSV = INPUT_DIR / "DB Journalists - 🇫🇷 General DB (1).csv"

SCOPE_OVERRIDES_FILE = REFERENCES_DIR / "publisher_scope_overrides.json"


def load_scope_overrides() -> dict:
    """Load european/global domain suffix overrides. Missing file → empty."""
    if not SCOPE_OVERRIDES_FILE.exists():
        return {"european": [], "global": []}
    try:
        data = json.loads(SCOPE_OVERRIDES_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {"european": [], "global": []}
    return {
        "european": [d.lower().strip() for d in data.get("european", []) if d],
        "global":   [d.lower().strip() for d in data.get("global", [])   if d],
    }


_SCOPE_OVERRIDES: dict | None = None


def infer_scope(domain: str) -> str:
    """Return 'global' | 'european' | 'national' based on domain suffix.

    'global' wins over 'european' when both would match.
    Domain match is suffix-based, so 'it.euronews.com' matches 'euronews.com'.
    Empty/missing domain → 'national' (safe default).
    """
    global _SCOPE_OVERRIDES
    if _SCOPE_OVERRIDES is None:
        _SCOPE_OVERRIDES = load_scope_overrides()

    if not domain:
        return "national"
    d = domain.lower().strip().lstrip("www.")
    for suffix in _SCOPE_OVERRIDES["global"]:
        if d == suffix or d.endswith("." + suffix):
            return "global"
    for suffix in _SCOPE_OVERRIDES["european"]:
        if d == suffix or d.endswith("." + suffix):
            return "european"
    return "national"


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
                "publisher_scope": infer_scope(last_pub["domain"]),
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
                # Extra fields
                "weeks_since_contact": parse_int(row[16] if len(row) > 16 else ""),
                "linkedin_conversation": clean(row[23]) if len(row) > 23 else "",
                "contact_count": 0,
                "authority": "",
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

            reports_sent = parse_topics(row[12] if len(row) > 12 else "")
            entry = {
                "market": "ES",
                "publisher": last_pub["publisher"],
                "domain": last_pub["domain"],
                "dr": last_pub["dr"],
                "publisher_scope": infer_scope(last_pub["domain"]),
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
                "reports_sent": reports_sent,
                "reports_count": len(reports_sent),
                "last_contacted": parse_date(row[10] if len(row) > 10 else ""),
                "priority": clean(row[22]) if len(row) > 22 else "",
                "notes": clean(row[24]) if len(row) > 24 else "",
                "linkedin_status": clean(row[16]) if len(row) > 16 else "",
                "contacted_by": "",
                # Extra fields
                "weeks_since_contact": parse_int(row[11] if len(row) > 11 else ""),
                "linkedin_conversation": clean(row[17]) if len(row) > 17 else "",
                "contact_count": parse_int(row[13] if len(row) > 13 else ""),
                "authority": last_pub.get("authority", ""),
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
                "publisher_scope": infer_scope(last_pub["domain"]),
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
                # Extra fields
                "authority": clean(row[3]) if len(row) > 3 else "",
                "weeks_since_contact": parse_int(row[23] if len(row) > 23 else ""),
                "linkedin_conversation": "",
                "contact_count": 0,
            }
            rows.append(entry)

    return rows


# ── Campaign CSV Parser (header-based) ────────────────────────────────

# Map normalized header names → schema fields
HEADER_MAP = {
    "newspaper name": "publisher",
    "newspaper": "publisher",
    "nom du média": "publisher",
    "domain newspaper": "domain",
    "domain": "domain",
    "domain newspaper": "domain",
    "dr": "dr",
    "name": "first_name",
    "surname": "last_name",
    "email": "email",
    "adresse mail": "email",
    "linkedin": "linkedin",
    "mobile": "phone",
    "téléphone": "phone",
    "topic they write about": "topics",
    "general topic they write about": "topics",
    "kw": "kw",
    "kw used": "kw",
    "status": "status",
    "type of email": "email_type",
    "source of the email": "email_type",
    "source of contact": "email_type",
    "region": "region",
    "región": "region",
    "département": "region",
    "ccaa": "ccaa",
    "batch": "batch",
    "batch date": "batch",
    "comments": "notes",
    "comments or feedback from journalist": "notes",
    "comentarios": "notes",
    "note": "notes",
    "note giornalista": "notes",
    "example article": "example_article",
    "author page": "author_page",
}


def _norm_header(raw: str) -> str:
    """Normalize a column header: first line, lowercase, strip."""
    return raw.split("\n")[0].strip().lower().rstrip(".")


def _detect_header_row(rows: list[list[str]]) -> tuple[int, list[str]]:
    """Find the row with the most mappable columns (within first 3 rows)."""
    best_idx, best_score, best_mapped = 0, 0, []
    for i, row in enumerate(rows[:3]):
        mapped = []
        for col in row:
            norm = _norm_header(col)
            field = HEADER_MAP.get(norm)
            mapped.append(field)
        score = sum(1 for m in mapped if m is not None)
        if score > best_score:
            best_idx, best_score, best_mapped = i, score, mapped
    return best_idx, best_mapped


def _detect_market(filename: str) -> str:
    """Extract market from filename flag emoji."""
    if "🇮🇹" in filename:
        return "IT"
    if "🇪🇸" in filename:
        return "ES"
    if "🇫🇷" in filename:
        return "FR"
    if "🇬🇧" in filename:
        return "UK"
    if "🇵🇹" in filename:
        return "PT"
    return ""


def _extract_campaign(filename: str) -> str:
    """Extract campaign name from filename (part after flag).

    'DB Journalists - 🇪🇸 Regional DB bono social.csv' → 'Regional DB bono social'
    """
    for flag in ("🇮🇹 ", "🇪🇸 ", "🇫🇷 ", "🇬🇧 ", "🇵🇹 "):
        if flag in filename:
            return filename.split(flag, 1)[1].replace(".csv", "").strip()
    return filename.replace("DB Journalists - ", "").replace(".csv", "").strip()


def parse_campaign_csv(filepath: Path) -> list[dict]:
    """Parse a campaign CSV using header-based column detection."""
    filename = filepath.name
    market = _detect_market(filename)
    campaign = _extract_campaign(filename)

    if not market:
        print(f"  ⚠ Skipping {filename}: cannot detect market")
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        first_rows = []
        for i, row in enumerate(reader):
            first_rows.append(row)
            if i >= 2:
                break

    if not first_rows:
        return []

    header_idx, field_map = _detect_header_row(first_rows)

    # Build column index: field_name → column_index
    col_idx = {}
    for i, field in enumerate(field_map):
        if field and field not in col_idx:  # first match wins
            col_idx[field] = i

    rows = []
    last_publisher = ""
    last_domain = ""
    last_dr = 0

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i <= header_idx:
                continue
            if len(row) < 3:
                continue

            def get(field: str) -> str:
                idx = col_idx.get(field)
                if idx is not None and idx < len(row):
                    return clean(row[idx])
                return ""

            # Forward-fill publisher info
            pub = get("publisher")
            if pub:
                last_publisher = pub
                last_domain = get("domain")
                last_dr = parse_int(get("dr"))
            elif not last_publisher:
                # For regional CSVs, publisher might be in a different position
                # Try "newspaper name" column directly
                for ci, val in enumerate(row):
                    v = clean(val)
                    if v and "." in v and ci != col_idx.get("email", -1):
                        # Looks like a domain
                        last_domain = v
                        break

            first_name = get("first_name")
            last_name = get("last_name")
            email = get("email")

            # Skip rows with no name AND no email
            if not first_name and not last_name and not email:
                continue

            topics_raw = get("topics")
            kw_raw = get("kw")
            topics = parse_topics(topics_raw)
            if kw_raw and kw_raw not in topics_raw:
                topics.extend(parse_topics(kw_raw))

            entry = {
                "market": market,
                "publisher": last_publisher,
                "domain": last_domain,
                "dr": last_dr,
                "publisher_scope": infer_scope(last_domain),
                "media_group": "",
                "media_type": "",
                "region": get("region") or get("ccaa"),
                "first_name": first_name,
                "last_name": last_name,
                "job_title": "",
                "email": email,
                "email_type": get("email_type"),
                "email_status": get("status"),
                "response_status": "",
                "linkedin": get("linkedin"),
                "author_page": get("author_page"),
                "twitter": "",
                "phone": get("phone"),
                "topics": topics,
                "main_topic": "",
                "reports_sent": [],
                "reports_count": 0,
                "last_contacted": "",
                "priority": "",
                "notes": get("notes"),
                "linkedin_status": "",
                "contacted_by": "",
                "campaigns": [campaign],
                # Extra fields
                "weeks_since_contact": 0,
                "linkedin_conversation": "",
                "contact_count": 0,
                "authority": "",
            }
            rows.append(entry)

    return rows


def parse_all_campaigns() -> list[dict]:
    """Parse all campaign CSVs (non-General DB files)."""
    all_rows = []
    for filepath in sorted(INPUT_DIR.glob("*.csv")):
        if "General DB" in filepath.name:
            continue
        print(f"  Parsing {filepath.name}...")
        rows = parse_campaign_csv(filepath)
        print(f"    → {len(rows)} entries")
        all_rows.extend(rows)
    return all_rows


# ── Deduplication ─────────────────────────────────────────────────────

def deduplicate(general: list[dict], campaigns: list[dict]) -> list[dict]:
    """Merge General DB + campaign entries. Dedup by email, General DB wins.

    - General DB entries get a 'campaigns' field added (empty list by default)
    - If a campaign entry shares an email with a General DB entry, the campaign
      name is appended to the General DB entry's campaigns list
    - Campaign-only entries (no email match in General DB) are added as new
    """
    # Add campaigns field to general entries
    for j in general:
        if "campaigns" not in j:
            j["campaigns"] = []

    # Index general by email (lowercase, non-empty only)
    email_index = {}
    for j in general:
        if j["email"]:
            key = j["email"].lower().strip()
            if key not in email_index:
                email_index[key] = j

    new_entries = []
    dupes = 0

    for c in campaigns:
        email = c["email"].lower().strip() if c["email"] else ""
        if email and email in email_index:
            # Enrich existing entry with campaign tag
            existing = email_index[email]
            for camp in c["campaigns"]:
                if camp not in existing["campaigns"]:
                    existing["campaigns"].append(camp)
            # Fill empty fields from campaign data
            for field in ("region", "topics", "linkedin", "phone", "authority"):
                if not existing.get(field) and c.get(field):
                    existing[field] = c[field]
            dupes += 1
        else:
            new_entries.append(c)

    print(f"\n  Dedup: {dupes} matched by email, {len(new_entries)} new from campaigns")
    return general + new_entries


# ── Enrichment merge ──────────────────────────────────────────────────

def merge_enrichment(journalists: list[dict]) -> int:
    """Read entities/*.json and merge enrichment data back into journalist entries.

    This ensures that re-running normalize_csv.py doesn't lose enrichment data
    from enrich_journalists.py (which lives in entity files).
    """
    if not ENTITIES_DIR.exists():
        return 0

    # Build index: email → enrichment dict + author_page
    enrichment_index = {}
    for market_dir in ENTITIES_DIR.iterdir():
        if not market_dir.is_dir():
            continue
        for entity_file in market_dir.glob("*.json"):
            try:
                entity = json.loads(entity_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
            for jid, jdata in entity.get("journalists", {}).items():
                enrichment = jdata.get("enrichment", {})
                if enrichment.get("status") in ("complete", "partial"):
                    email = jdata.get("email", jid).lower().strip()
                    enrichment_index[email] = {
                        "enrichment": enrichment,
                        "author_page": jdata.get("author_page", ""),
                    }

    merged = 0
    for j in journalists:
        email = j.get("email", "").lower().strip()
        if email and email in enrichment_index:
            j["enrichment"] = enrichment_index[email]["enrichment"]
            if not j.get("author_page") and enrichment_index[email]["author_page"]:
                j["author_page"] = enrichment_index[email]["author_page"]
            merged += 1

    return merged


# ── Aggregation ────────────────────────────────────────────────────────

def compute_stats(journalists: list[dict]) -> dict:
    """Compute dashboard KPI stats from journalist list."""
    markets = {"IT": [], "ES": [], "FR": [], "UK": [], "PT": []}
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

    # Collect all campaigns
    all_campaigns = set()
    for j in journalists:
        all_campaigns.update(j.get("campaigns", []))

    total_enriched = sum(1 for j in journalists
                         if j.get("enrichment", {}).get("status") in ("complete", "partial"))
    total_articles = sum(j.get("enrichment", {}).get("article_count", 0) for j in journalists)

    return {
        "total_journalists": len(journalists),
        "total_publishers": sum(publishers_per_market.values()),
        "total_contacted": total_contacted,
        "total_with_reports": total_with_reports,
        "total_enriched": total_enriched,
        "total_articles": total_articles,
        "per_market": {
            m: {
                "journalists": len(jlist),
                "publishers": publishers_per_market[m],
                "contacted": sum(1 for j in jlist if j["last_contacted"]),
                "with_reports": sum(1 for j in jlist if j["reports_count"] > 0),
                "enriched": sum(1 for j in jlist
                               if j.get("enrichment", {}).get("status") in ("complete", "partial")),
            }
            for m, jlist in markets.items()
        },
        "all_topics": sorted(all_topics),
        "all_campaigns": sorted(all_campaigns),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }


# ── Main ───────────────────────────────────────────────────────────────

def main():
    print("═══ General DB ═══")
    print("Parsing IT...")
    it = parse_it()
    print(f"  → {len(it)} journalists, {len({j['publisher'] for j in it})} publishers")

    print("Parsing ES...")
    es = parse_es()
    print(f"  → {len(es)} journalists, {len({j['publisher'] for j in es})} publishers")

    print("Parsing FR...")
    fr = parse_fr()
    print(f"  → {len(fr)} journalists, {len({j['publisher'] for j in fr})} publishers")

    general = it + es + fr
    print(f"\nGeneral DB total: {len(general)} journalists")

    print("\n═══ Campaign CSVs ═══")
    campaigns = parse_all_campaigns()
    print(f"\nCampaign total: {len(campaigns)} entries")

    print("\n═══ Merging ═══")
    all_journalists = deduplicate(general, campaigns)
    print(f"\nFinal total: {len(all_journalists)} journalists")

    print("\n═══ Enrichment merge ═══")
    merged = merge_enrichment(all_journalists)
    print(f"  Enrichment merged: {merged} journalists (from entities/)")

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
    print(f"   Enriched: {stats['total_enriched']}")
    print(f"   Articles: {stats['total_articles']}")
    print(f"   Campaigns: {len(stats['all_campaigns'])}")
    if stats['all_campaigns']:
        print(f"   → {', '.join(stats['all_campaigns'])}")


if __name__ == "__main__":
    main()
