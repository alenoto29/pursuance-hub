#!/usr/bin/env python3
"""
Seed SQLite DB from dashboard/data.json.

Usage:
    python3 migrations/002_seed_from_json.py [--db PATH] [--json PATH] [--wipe-first] [--dry-run]

Strategy:
- Publishers dedup by (name.lower(), market). Domain optional.
- Journalists dedup by email.lower(): first row creates, subsequent rows merge
  (union of topics, campaigns, reports_sent; scalar fields from first row).
- Placeholder rows filtered: publisher == 'Nom du Média', email without '@'.
"""

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = BACKEND_DIR / "db.sqlite"
DEFAULT_JSON = BACKEND_DIR.parent / "dashboard" / "data.json"
MIGRATION_001 = BACKEND_DIR / "migrations" / "001_initial.sql"

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+$")

# Known placeholder publisher names (exact match, case-insensitive)
PLACEHOLDER_PUBLISHERS = {"nom du média", "nom du media"}


def log(msg):
    print(f"[seed] {msg}", flush=True)


def clean(v):
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        return s if s else None
    return v


def valid_email(e):
    return bool(e and isinstance(e, str) and EMAIL_RE.match(e.strip()))


def apply_schema(conn):
    log("applying schema migration 001")
    sql = MIGRATION_001.read_text()
    conn.executescript(sql)
    conn.commit()


def int_or_none(v, lo=None, hi=None):
    try:
        if v is None or v == "":
            return None
        n = int(v)
        if lo is not None and n < lo:
            return None
        if hi is not None and n > hi:
            return None
        return n
    except (ValueError, TypeError):
        return None


def int_or_zero(v):
    try:
        return int(v) if v not in (None, "") else 0
    except (ValueError, TypeError):
        return 0


def seed(conn, data, dry_run=False):
    rows = data.get("journalists", [])
    log(f"loaded {len(rows)} rows from JSON")

    cur = conn.cursor()

    stats = {
        "total_rows": len(rows),
        "skipped_placeholder_publisher": 0,
        "skipped_no_email": 0,
        "skipped_invalid_email": 0,
        "skipped_invalid_market": 0,
        "publishers_created": 0,
        "journalists_created": 0,
        "journalists_merged": 0,
        "topics_created": 0,
        "journalist_topics_rows": 0,
        "campaigns_created": 0,
        "journalist_campaigns_rows": 0,
        "articles_created": 0,
        "articles_skipped_dupe_url": 0,
        "reports_sent_created": 0,
    }

    # --- Pre-pass: group rows by email (lowercase), detect dupes ---
    rows_by_email = {}
    for r in rows:
        p = (r.get("publisher") or "").strip().lower()
        if p in PLACEHOLDER_PUBLISHERS:
            stats["skipped_placeholder_publisher"] += 1
            continue
        email = (r.get("email") or "").strip()
        if not email:
            stats["skipped_no_email"] += 1
            continue
        if not valid_email(email):
            stats["skipped_invalid_email"] += 1
            continue
        market = (r.get("market") or "").strip()
        if market not in ("IT", "ES", "FR", "UK", "PT"):
            stats["skipped_invalid_market"] += 1
            continue
        key = email.lower()
        if key not in rows_by_email:
            rows_by_email[key] = {"base": r, "extras": []}
        else:
            rows_by_email[key]["extras"].append(r)
            stats["journalists_merged"] += 1

    log(f"unique journalists after dedup: {len(rows_by_email)}")

    # Caches
    pub_cache = {}  # (name_lower, market) -> id
    topic_cache = {}  # name_lower -> id
    campaign_cache = {}  # (name_lower, market) -> id

    def get_or_create_publisher(name, market, extra_row):
        if not name:
            return None
        key = (name.lower(), market)
        if key in pub_cache:
            return pub_cache[key]
        cur.execute(
            """INSERT INTO publishers
               (name, domain, dr, publisher_scope, media_group, media_type, market, region, updated_by)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                name,
                clean(extra_row.get("domain")),
                int_or_none(extra_row.get("dr"), 0, 100),
                clean(extra_row.get("publisher_scope")),
                clean(extra_row.get("media_group")),
                clean(extra_row.get("media_type")),
                market,
                clean(extra_row.get("region")),
                "seed",
            ),
        )
        pub_cache[key] = cur.lastrowid
        stats["publishers_created"] += 1
        return cur.lastrowid

    def get_or_create_topic(name):
        key = name.lower()
        if key in topic_cache:
            return topic_cache[key]
        cur.execute("INSERT OR IGNORE INTO topics (name) VALUES (?)", (name,))
        if cur.lastrowid:
            tid = cur.lastrowid
            stats["topics_created"] += 1
        else:
            tid = cur.execute(
                "SELECT id FROM topics WHERE name = ?", (name,)
            ).fetchone()[0]
        topic_cache[key] = tid
        return tid

    def get_or_create_campaign(name, market):
        key = (name.lower(), market)
        if key in campaign_cache:
            return campaign_cache[key]
        cur.execute(
            "INSERT OR IGNORE INTO campaigns (name, market, updated_by) VALUES (?,?,?)",
            (name, market, "seed"),
        )
        if cur.lastrowid:
            cid = cur.lastrowid
            stats["campaigns_created"] += 1
        else:
            cid = cur.execute(
                "SELECT id FROM campaigns WHERE name=? AND market=?",
                (name, market),
            ).fetchone()[0]
        campaign_cache[key] = cid
        return cid

    # --- Insert journalists + relations ---
    for idx, (email_key, bundle) in enumerate(rows_by_email.items()):
        base = bundle["base"]
        extras = bundle["extras"]
        all_rows = [base] + extras

        email = (base.get("email") or "").strip()
        market = base.get("market")

        # Publisher: from base row
        pub_name = clean(base.get("publisher")) or clean(base.get("domain"))
        publisher_id = get_or_create_publisher(pub_name, market, base) if pub_name else None

        enrichment = base.get("enrichment") or {}

        cur.execute(
            """INSERT INTO journalists
               (email, first_name, last_name, job_title, publisher_id, market,
                email_type, email_status, response_status,
                linkedin, author_page, twitter, phone,
                main_topic, priority, notes,
                linkedin_status, contacted_by, linkedin_conversation,
                contact_count, authority, last_contacted, weeks_since_contact, reports_count,
                enrichment_status, enrichment_last_scraped, enrichment_bio,
                updated_by)
               VALUES (?,?,?,?,?,?, ?,?,?, ?,?,?,?, ?,?,?, ?,?,?, ?,?,?,?,?, ?,?,?, ?)""",
            (
                email,
                clean(base.get("first_name")),
                clean(base.get("last_name")),
                clean(base.get("job_title")),
                publisher_id,
                market,
                clean(base.get("email_type")),
                clean(base.get("email_status")),
                clean(base.get("response_status")),
                clean(base.get("linkedin")),
                clean(base.get("author_page")),
                clean(base.get("twitter")),
                clean(base.get("phone")),
                clean(base.get("main_topic")),
                clean(base.get("priority")),
                clean(base.get("notes")),
                clean(base.get("linkedin_status")),
                clean(base.get("contacted_by")),
                clean(base.get("linkedin_conversation")),
                int_or_zero(base.get("contact_count")),
                clean(base.get("authority")),
                clean(base.get("last_contacted")),
                int_or_none(base.get("weeks_since_contact")),
                int_or_zero(base.get("reports_count")),
                clean(enrichment.get("status")),
                clean(enrichment.get("last_scraped")),
                clean(enrichment.get("bio")),
                "seed",
            ),
        )
        journalist_id = cur.lastrowid
        stats["journalists_created"] += 1

        # Union topics across all rows (base + extras)
        seen_topics = set()
        for r in all_rows:
            for t in r.get("topics") or []:
                t_name = clean(t)
                if not t_name or t_name.lower() in seen_topics:
                    continue
                seen_topics.add(t_name.lower())
                t_id = get_or_create_topic(t_name)
                cur.execute(
                    "INSERT OR IGNORE INTO journalist_topics (journalist_id, topic_id, source) VALUES (?,?,'csv')",
                    (journalist_id, t_id),
                )
                if cur.rowcount:
                    stats["journalist_topics_rows"] += 1

        # Union campaigns
        seen_camps = set()
        for r in all_rows:
            for c in r.get("campaigns") or []:
                c_name = clean(c)
                if not c_name or c_name.lower() in seen_camps:
                    continue
                seen_camps.add(c_name.lower())
                c_id = get_or_create_campaign(c_name, market)
                cur.execute(
                    "INSERT OR IGNORE INTO journalist_campaigns (journalist_id, campaign_id) VALUES (?,?)",
                    (journalist_id, c_id),
                )
                if cur.rowcount:
                    stats["journalist_campaigns_rows"] += 1

        # Union reports_sent (by name, dedup)
        seen_reports = set()
        for r in all_rows:
            for rep in r.get("reports_sent") or []:
                r_name = clean(rep)
                if not r_name or r_name.lower() in seen_reports:
                    continue
                seen_reports.add(r_name.lower())
                cur.execute(
                    "INSERT INTO reports_sent (journalist_id, report_name) VALUES (?,?)",
                    (journalist_id, r_name),
                )
                stats["reports_sent_created"] += 1

        # Articles (only from base row enrichment)
        for art in enrichment.get("recent_articles") or []:
            a_title = clean(art.get("title"))
            a_url = clean(art.get("url"))
            if not a_title or not a_url:
                continue
            topics_inferred = art.get("topics_inferred") or art.get("topics") or []
            topics_json = json.dumps(topics_inferred) if topics_inferred else None
            try:
                cur.execute(
                    """INSERT INTO articles (journalist_id, title, url, date, topics_inferred)
                       VALUES (?,?,?,?,?)""",
                    (
                        journalist_id,
                        a_title,
                        a_url,
                        clean(art.get("date")),
                        topics_json,
                    ),
                )
                stats["articles_created"] += 1
            except sqlite3.IntegrityError:
                stats["articles_skipped_dupe_url"] += 1

        if (idx + 1) % 500 == 0:
            log(f"processed {idx + 1}/{len(rows_by_email)} unique journalists")

    if dry_run:
        conn.rollback()
        log("DRY RUN: rolled back")
    else:
        conn.commit()

    return stats


def verify(conn, data):
    meta = data.get("_meta", {})
    cur = conn.cursor()
    n_j = cur.execute("SELECT COUNT(*) FROM journalists").fetchone()[0]
    n_p = cur.execute("SELECT COUNT(*) FROM publishers").fetchone()[0]
    n_a = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    n_c = cur.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
    n_t = cur.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
    n_r = cur.execute("SELECT COUNT(*) FROM reports_sent").fetchone()[0]

    log("=== Verification ===")
    log(f"journalists: {n_j} (meta says {meta.get('total_journalists')})")
    log(f"publishers:  {n_p} (meta says {meta.get('total_publishers')})")
    log(f"articles:    {n_a} (meta says {meta.get('total_articles')})")
    log(f"campaigns:   {n_c}")
    log(f"topics:      {n_t}")
    log(f"reports_sent:{n_r}")

    for m in ("IT", "ES", "FR", "UK", "PT"):
        nj = cur.execute(
            "SELECT COUNT(*) FROM journalists WHERE market=?", (m,)
        ).fetchone()[0]
        np = cur.execute(
            "SELECT COUNT(*) FROM publishers WHERE market=?", (m,)
        ).fetchone()[0]
        meta_m = meta.get("per_market", {}).get(m, {})
        log(
            f"  {m}: journalists={nj} (meta {meta_m.get('journalists')}), "
            f"publishers={np} (meta {meta_m.get('publishers')})"
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--json", default=str(DEFAULT_JSON))
    ap.add_argument("--wipe-first", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    db_path = Path(args.db)
    json_path = Path(args.json)

    if not json_path.exists():
        log(f"ERROR: data.json not found at {json_path}")
        sys.exit(1)

    if args.wipe_first and db_path.exists():
        log(f"wiping {db_path}")
        db_path.unlink()
        for ext in ("-wal", "-shm"):
            p = Path(str(db_path) + ext)
            if p.exists():
                p.unlink()

    log(f"opening {db_path}")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys=ON")

    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_version'"
    ).fetchone()
    if not row:
        apply_schema(conn)

    log(f"loading {json_path}")
    data = json.loads(json_path.read_text())

    stats = seed(conn, data, dry_run=args.dry_run)

    log("=== Stats ===")
    for k, v in stats.items():
        log(f"  {k}: {v}")

    verify(conn, data)
    conn.close()
    log("done")


if __name__ == "__main__":
    main()
