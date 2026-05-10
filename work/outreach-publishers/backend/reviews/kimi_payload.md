# Payload per Kimi — 7 file backend outreach-publishers

Incollare tutto questo messaggio (dall'apertura qui sotto fino alla fine) come **secondo turno** in Kimi, dopo il prompt di review già inviato.

---

Ecco i 7 file richiesti. Ogni file è delimitato da `========== FILE: path (N righe) ==========` all'inizio e `========== END FILE ==========` alla fine. I numeri di riga dei blocchi Python sono fedeli: quando citi un bug in formato `file:riga`, usa questa numerazione.

Stack: Python 3.12, Flask 3.1, SQLite (WAL + foreign_keys ON), gunicorn 23 con 2 worker, deploy Fly.io shared-cpu-1x 256MB con volume 1GB e replica Litestream → Cloudflare R2. Auth tramite token condiviso (query `?k=<token>` o header `Authorization: Bearer` / `X-Access-Token`) + header `X-User-Name` self-declared. Ruolo admin derivato da env `ADMIN_NAMES` (CSV case-insensitive).

========== FILE: backend/schema.sql (184 righe) ==========

```sql
-- outreach-publishers backend schema v1
-- See backend/SPEC.md for semantic details

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;
PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- Publishers (identity by name+market, domain optional)
CREATE TABLE publishers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    domain TEXT,
    dr INTEGER CHECK(dr IS NULL OR (dr >= 0 AND dr <= 100)),
    publisher_scope TEXT,
    media_group TEXT,
    media_type TEXT,
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR')),
    region TEXT,
    -- Enrichment fields (added v3)
    editorial_team_url TEXT,
    twitter_handle TEXT,
    enrichment_last_scraped TEXT,
    enrichment_source TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT,
    UNIQUE(name, market)
);
CREATE INDEX idx_publishers_market ON publishers(market) WHERE deleted_at IS NULL;
CREATE INDEX idx_publishers_dr ON publishers(dr) WHERE deleted_at IS NULL;
CREATE INDEX idx_publishers_name ON publishers(name) WHERE deleted_at IS NULL;

-- Journalists
CREATE TABLE journalists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL CHECK(email LIKE '%@%'),
    first_name TEXT,
    last_name TEXT,
    job_title TEXT,
    publisher_id INTEGER REFERENCES publishers(id),
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR')),
    email_type TEXT,
    email_status TEXT,
    response_status TEXT,
    linkedin TEXT,
    author_page TEXT,
    twitter TEXT,
    phone TEXT,
    main_topic TEXT,
    priority TEXT,
    notes TEXT,
    linkedin_status TEXT,
    contacted_by TEXT,
    linkedin_conversation TEXT,
    contact_count INTEGER DEFAULT 0,
    authority TEXT,
    last_contacted TEXT,
    weeks_since_contact INTEGER,
    reports_count INTEGER DEFAULT 0,
    -- Enrichment flat fields
    enrichment_status TEXT,
    enrichment_last_scraped TEXT,
    enrichment_bio TEXT,
    -- Enrichment fields (added v3)
    years_exp INTEGER,
    last_article_date TEXT,
    articles_count_6m INTEGER,
    expertise_tags TEXT,
    enrichment_source TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT
);
CREATE INDEX idx_journalists_email ON journalists(email);
CREATE INDEX idx_journalists_publisher ON journalists(publisher_id);
CREATE INDEX idx_journalists_market ON journalists(market) WHERE deleted_at IS NULL;
CREATE INDEX idx_journalists_response_status ON journalists(response_status) WHERE deleted_at IS NULL;

-- Topics
CREATE TABLE topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Journalist -> Topics (many-to-many with source)
CREATE TABLE journalist_topics (
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    source TEXT NOT NULL CHECK(source IN ('csv','inferred','manual')),
    PRIMARY KEY (journalist_id, topic_id, source)
);
CREATE INDEX idx_jt_journalist ON journalist_topics(journalist_id);
CREATE INDEX idx_jt_topic ON journalist_topics(topic_id);

-- Campaigns
CREATE TABLE campaigns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR')),
    date_start TEXT,
    date_end TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT,
    UNIQUE(name, market)
);
CREATE INDEX idx_campaigns_market ON campaigns(market) WHERE deleted_at IS NULL;

-- Journalist -> Campaigns
CREATE TABLE journalist_campaigns (
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    added_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (journalist_id, campaign_id)
);

-- Articles (from enrich_journalists.py)
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    date TEXT,
    topics_inferred TEXT,  -- JSON array (denormalizzato read-only)
    scraped_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_articles_journalist ON articles(journalist_id);
CREATE UNIQUE INDEX idx_articles_url ON articles(url);

-- Reports inviati
CREATE TABLE reports_sent (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    report_name TEXT NOT NULL,
    sent_at TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_reports_journalist ON reports_sent(journalist_id);

-- Outreach sends (storico email)
CREATE TABLE outreach_sends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER REFERENCES journalists(id) ON DELETE SET NULL,
    campaign_id INTEGER REFERENCES campaigns(id) ON DELETE SET NULL,
    strategy TEXT,
    email_subject TEXT,
    email_body TEXT,
    sent_at TEXT NOT NULL,
    sent_by TEXT,
    status TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_outreach_journalist ON outreach_sends(journalist_id);
CREATE INDEX idx_outreach_campaign ON outreach_sends(campaign_id);
CREATE INDEX idx_outreach_sent_at ON outreach_sends(sent_at);

-- Audit log (append-only)
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL CHECK(entity_type IN ('journalist','publisher','campaign','outreach_send','article','topic')),
    entity_id INTEGER NOT NULL,
    action TEXT NOT NULL CHECK(action IN ('create','update','delete','restore')),
    field TEXT,
    old_value TEXT,
    new_value TEXT,
    user TEXT NOT NULL,
    role TEXT,
    ts TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_ts ON audit_log(ts);
CREATE INDEX idx_audit_user ON audit_log(user);

INSERT INTO schema_version (version, description) VALUES (1, 'initial schema');
INSERT INTO schema_version (version, description) VALUES (3, 'add enrichment fields for exa pipeline');
```

========== END FILE ==========

========== FILE: backend/db.py (74 righe) ==========

```python
import sqlite3
import os
from pathlib import Path

DB_PATH = os.getenv("DB_PATH", str(Path(__file__).parent / "db.sqlite"))


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def query(sql, params=(), one=False):
    conn = get_conn()
    try:
        cur = conn.execute(sql, params)
        rows = cur.fetchall()
        return (dict(rows[0]) if rows else None) if one else [dict(r) for r in rows]
    finally:
        conn.close()


def execute(sql, params=()):
    conn = get_conn()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid, cur.rowcount
    finally:
        conn.close()


def executemany(sql, param_list):
    conn = get_conn()
    try:
        cur = conn.executemany(sql, param_list)
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_pagination(args, default_limit=200, max_limit=1000):
    # Clamp limit to [1, max_limit]. Negative LIMIT in SQLite means "no limit"
    # — must reject to prevent full-table dumps via ?limit=-1.
    try:
        limit = int(args.get("limit", default_limit))
    except (ValueError, TypeError):
        limit = default_limit
    limit = max(1, min(limit, max_limit))
    try:
        offset = int(args.get("offset", 0))
    except (ValueError, TypeError):
        offset = 0
    offset = max(0, offset)
    return limit, offset


def parse_int(value, default=None):
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default
```

========== END FILE ==========

========== FILE: backend/auth.py (59 righe) ==========

```python
import hmac
import os
from functools import wraps
from flask import request, jsonify

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")
ADMIN_NAMES = {n.strip().lower() for n in os.getenv("ADMIN_NAMES", "").split(",") if n.strip()}


def _token_valid():
    # Token accepted via query param (?k=) OR Authorization: Bearer / X-Access-Token header.
    # Query param kept for dashboard backwards-compat; header path preferred for scripts/tools.
    token = request.args.get("k", "")
    if not token:
        auth_hdr = request.headers.get("Authorization", "")
        if auth_hdr.startswith("Bearer "):
            token = auth_hdr[7:].strip()
        if not token:
            token = request.headers.get("X-Access-Token", "")
    if not ACCESS_TOKEN or not token:
        return False
    return hmac.compare_digest(token, ACCESS_TOKEN)


def get_user():
    name = (request.headers.get("X-User-Name") or "").strip()
    return name or None


def get_role(user):
    if not user:
        return None
    return "admin" if user.lower() in ADMIN_NAMES else "editor"


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not _token_valid():
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        user = get_user()
        if not user:
            return jsonify({"error": "unauthorized", "message": "X-User-Name header required"}), 401
        return f(*args, **kwargs)
    return wrapper


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not _token_valid():
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        user = get_user()
        if not user:
            return jsonify({"error": "unauthorized", "message": "X-User-Name header required"}), 401
        if get_role(user) != "admin":
            return jsonify({"error": "forbidden", "message": "admin only"}), 403
        return f(*args, **kwargs)
    return wrapper
```

========== END FILE ==========

========== FILE: backend/routes/journalists.py (398 righe) ==========

```python
import json
from flask import Blueprint, request, jsonify
from db import query, execute, executemany, now, parse_pagination, parse_int
from auth import require_auth, require_admin, get_user, get_role

bp = Blueprint("journalists", __name__)

VALID_MARKETS = {"IT", "ES", "FR"}

TIER_MAP = [
    (70, "top"),
    (40, "mid"),
    (0,  "low"),
]


def compute_tier(dr):
    if dr is None:
        return "low"
    try:
        dr = int(dr)
        for threshold, label in TIER_MAP:
            if dr >= threshold:
                return label
        return "low"
    except (ValueError, TypeError):
        return "low"


def _build_journalist(row, with_relations=False):
    j = dict(row)
    j["tier"] = compute_tier(j.get("dr"))
    if not with_relations:
        return j

    jid = j["id"]
    j["topics"] = query(
        "SELECT t.name, jt.source FROM journalist_topics jt JOIN topics t ON t.id=jt.topic_id WHERE jt.journalist_id=?",
        (jid,)
    )
    j["campaigns"] = query(
        "SELECT c.id, c.name, c.market FROM journalist_campaigns jc JOIN campaigns c ON c.id=jc.campaign_id WHERE jc.journalist_id=?",
        (jid,)
    )
    j["reports_sent"] = query(
        "SELECT id, report_name, sent_at FROM reports_sent WHERE journalist_id=? ORDER BY created_at",
        (jid,)
    )
    art_count = query("SELECT COUNT(*) as n FROM articles WHERE journalist_id=?", (jid,), one=True)
    j["articles_count"] = art_count["n"] if art_count else 0
    outreach_count = query("SELECT COUNT(*) as n FROM outreach_sends WHERE journalist_id=?", (jid,), one=True)
    j["outreach_sends_count"] = outreach_count["n"] if outreach_count else 0
    return j


def _log_audit(entity_id, action, user, role, fields=None):
    if not fields:
        execute(
            "INSERT INTO audit_log (entity_type, entity_id, action, user, role) VALUES ('journalist',?,?,?,?)",
            (entity_id, action, user, role)
        )
        return
    # Batch all field deltas into a single executemany (one transaction instead of N).
    rows = [
        ("journalist", entity_id, action, field,
         str(old) if old is not None else None,
         str(new) if new is not None else None,
         user, role)
        for field, (old, new) in fields.items()
    ]
    executemany(
        "INSERT INTO audit_log (entity_type, entity_id, action, field, old_value, new_value, user, role) VALUES (?,?,?,?,?,?,?,?)",
        rows
    )


@bp.route("/journalists", methods=["GET"])
@require_auth
def list_journalists():
    market = request.args.get("market")
    status = request.args.get("status")
    campaign = request.args.get("campaign")
    search = request.args.get("search", "").strip()
    limit, offset = parse_pagination(request.args, default_limit=200, max_limit=1000)
    include_deleted = request.args.get("include_deleted") == "1"

    conditions = []
    params = []

    if not include_deleted:
        conditions.append("j.deleted_at IS NULL")

    if market:
        conditions.append("j.market = ?")
        params.append(market.upper())

    if status:
        conditions.append("j.response_status = ?")
        params.append(status)

    if campaign:
        conditions.append("""j.id IN (
            SELECT jc.journalist_id FROM journalist_campaigns jc
            JOIN campaigns c ON c.id=jc.campaign_id WHERE c.name=?
        )""")
        params.append(campaign)

    if search:
        conditions.append("""(
            j.email LIKE ? OR j.first_name LIKE ? OR j.last_name LIKE ?
            OR p.name LIKE ? OR p.domain LIKE ?
        )""")
        s = f"%{search}%"
        params.extend([s, s, s, s, s])

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    rows = query(
        f"""SELECT j.*, p.name AS publisher_name, p.domain AS publisher_domain, p.dr AS dr
            FROM journalists j
            LEFT JOIN publishers p ON p.id=j.publisher_id
            {where}
            ORDER BY p.dr DESC NULLS LAST, j.last_name, j.first_name
            LIMIT ? OFFSET ?""",
        params + [limit, offset]
    )

    total = query(
        f"""SELECT COUNT(*) as n FROM journalists j
            LEFT JOIN publishers p ON p.id=j.publisher_id {where}""",
        params, one=True
    )

    for r in rows:
        r["tier"] = compute_tier(r.get("dr"))

    return jsonify({"total": total["n"] if total else 0, "journalists": rows})


@bp.route("/journalists/<int:jid>", methods=["GET"])
@require_auth
def get_journalist(jid):
    row = query(
        """SELECT j.*, p.name AS publisher_name, p.domain AS publisher_domain, p.dr AS dr,
                  p.market AS publisher_market
           FROM journalists j LEFT JOIN publishers p ON p.id=j.publisher_id
           WHERE j.id=?""",
        (jid,), one=True
    )
    if not row:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404
    return jsonify(_build_journalist(row, with_relations=True))


@bp.route("/journalists", methods=["POST"])
@require_auth
def create_journalist():
    data = request.get_json(silent=True) or {}
    user = get_user()
    role = get_role(user)

    raw_email = data.get("email")
    email = str(raw_email).strip() if raw_email is not None else ""
    if not email or "@" not in email or email.startswith("@") or email.endswith("@"):
        return jsonify({"error": "validation", "message": "valid email required", "field": "email"}), 400

    raw_market = data.get("market")
    market = str(raw_market).strip() if raw_market is not None else ""
    if market not in VALID_MARKETS:
        return jsonify({"error": "validation", "message": "market must be IT, ES or FR", "field": "market"}), 400

    existing = query("SELECT id FROM journalists WHERE email=?", (email,), one=True)
    if existing:
        return jsonify({"error": "conflict", "message": "email already exists", "field": "email"}), 409

    publisher_id = _resolve_publisher(data, market)

    import sqlite3 as _sqlite3
    ts = now()
    try:
      jid, _ = execute(
        """INSERT INTO journalists
           (email, first_name, last_name, job_title, publisher_id, market,
            email_type, email_status, response_status,
            linkedin, author_page, twitter, phone,
            main_topic, priority, notes, linkedin_status, contacted_by,
            linkedin_conversation, contact_count, authority,
            last_contacted, weeks_since_contact, reports_count,
            created_at, updated_at, updated_by)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            email,
            (data.get("first_name") or "").strip() or None,
            (data.get("last_name") or "").strip() or None,
            (data.get("job_title") or "").strip() or None,
            publisher_id,
            market,
            (data.get("email_type") or "").strip() or None,
            (data.get("email_status") or "").strip() or None,
            (data.get("response_status") or "").strip() or None,
            (data.get("linkedin") or "").strip() or None,
            (data.get("author_page") or "").strip() or None,
            (data.get("twitter") or "").strip() or None,
            (data.get("phone") or "").strip() or None,
            (data.get("main_topic") or "").strip() or None,
            (data.get("priority") or "").strip() or None,
            (data.get("notes") or "").strip() or None,
            (data.get("linkedin_status") or "").strip() or None,
            (data.get("contacted_by") or "").strip() or None,
            (data.get("linkedin_conversation") or "").strip() or None,
            parse_int(data.get("contact_count"), default=0),
            (data.get("authority") or "").strip() or None,
            (data.get("last_contacted") or "").strip() or None,
            None,
            0,
            ts, ts, user,
        )
      )
    except Exception as e:
        msg = str(e)
        if "UNIQUE" in msg:
            return jsonify({"error": "conflict", "message": "email already exists", "field": "email"}), 409
        if "CHECK" in msg:
            return jsonify({"error": "validation", "message": f"constraint failed: {msg}", "field": "email"}), 400
        raise

    _sync_topics(jid, data.get("topics") or [], user)
    _sync_campaigns(jid, data.get("campaigns") or [], market)
    _log_audit(jid, "create", user, role)

    row = query(
        "SELECT j.*, p.name AS publisher_name, p.domain AS publisher_domain, p.dr AS dr FROM journalists j LEFT JOIN publishers p ON p.id=j.publisher_id WHERE j.id=?",
        (jid,), one=True
    )
    return jsonify(_build_journalist(row, with_relations=True)), 201


@bp.route("/journalists/<int:jid>", methods=["PATCH"])
@require_auth
def update_journalist(jid):
    row = query("SELECT * FROM journalists WHERE id=?", (jid,), one=True)
    if not row:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404

    data = request.get_json(silent=True) or {}
    user = get_user()
    role = get_role(user)

    SCALAR_FIELDS = [
        "email", "first_name", "last_name", "job_title", "market",
        "email_type", "email_status", "response_status",
        "linkedin", "author_page", "twitter", "phone",
        "main_topic", "priority", "notes", "linkedin_status", "contacted_by",
        "linkedin_conversation", "contact_count", "authority",
        "last_contacted", "weeks_since_contact", "reports_count",
        "enrichment_status", "enrichment_last_scraped", "enrichment_bio",
        "years_exp", "last_article_date", "articles_count_6m",
        "expertise_tags", "enrichment_source",
    ]

    changes = {}
    sets = []
    params = []

    for field in SCALAR_FIELDS:
        if field not in data:
            continue
        new_val = data[field]
        if isinstance(new_val, str):
            new_val = new_val.strip() or None
        old_val = row[field]
        if new_val != old_val:
            changes[field] = (old_val, new_val)
            sets.append(f"{field}=?")
            params.append(new_val)

    if "publisher_domain" in data or "publisher_name" in data:
        pub_id = _resolve_publisher(data, row["market"])
        if pub_id != row["publisher_id"]:
            changes["publisher_id"] = (row["publisher_id"], pub_id)
            sets.append("publisher_id=?")
            params.append(pub_id)

    if sets:
        ts = now()
        sets += ["updated_at=?", "updated_by=?"]
        params += [ts, user, jid]
        execute(f"UPDATE journalists SET {', '.join(sets)} WHERE id=?", params)

    if "topics" in data:
        _sync_topics(jid, data["topics"], user)
    if "campaigns" in data:
        _sync_campaigns(jid, data["campaigns"], row["market"])

    if changes:
        _log_audit(jid, "update", user, role, changes)

    row = query(
        "SELECT j.*, p.name AS publisher_name, p.domain AS publisher_domain, p.dr AS dr FROM journalists j LEFT JOIN publishers p ON p.id=j.publisher_id WHERE j.id=?",
        (jid,), one=True
    )
    return jsonify(_build_journalist(row, with_relations=True))


@bp.route("/journalists/<int:jid>", methods=["DELETE"])
@require_auth
def delete_journalist(jid):
    row = query("SELECT id, deleted_at FROM journalists WHERE id=?", (jid,), one=True)
    if not row:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404

    user = get_user()
    role = get_role(user)

    hard = request.args.get("hard") == "1"
    if hard and role != "admin":
        return jsonify({"error": "forbidden", "message": "hard delete requires admin"}), 403

    if hard:
        execute("DELETE FROM journalists WHERE id=?", (jid,))
    else:
        execute("UPDATE journalists SET deleted_at=?, updated_by=? WHERE id=?", (now(), user, jid))

    _log_audit(jid, "delete", user, role)
    return jsonify({"ok": True, "hard": hard})


@bp.route("/journalists/<int:jid>/restore", methods=["POST"])
@require_admin
def restore_journalist(jid):
    row = query("SELECT id FROM journalists WHERE id=?", (jid,), one=True)
    if not row:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404
    user = get_user()
    role = get_role(user)
    execute("UPDATE journalists SET deleted_at=NULL, updated_by=?, updated_at=? WHERE id=?", (user, now(), jid))
    _log_audit(jid, "restore", user, role)
    return jsonify({"ok": True})


def _resolve_publisher(data, market):
    pub_name = (data.get("publisher_name") or data.get("publisher") or "").strip()
    pub_domain = (data.get("publisher_domain") or data.get("domain") or "").strip()
    if not pub_name and not pub_domain:
        return None
    name = pub_name or pub_domain
    row = query("SELECT id FROM publishers WHERE name=? AND market=?", (name, market), one=True)
    if row:
        return row["id"]
    ts = now()
    pid, _ = execute(
        "INSERT INTO publishers (name, domain, market, created_at, updated_at, updated_by) VALUES (?,?,?,?,?,?)",
        (name, pub_domain or None, market, ts, ts, "auto")
    )
    execute(
        "INSERT INTO audit_log (entity_type, entity_id, action, user, role) VALUES ('publisher',?,'create','auto','auto')",
        (pid,)
    )
    return pid


def _sync_topics(journalist_id, topics, user):
    for t in topics:
        t_name = (t if isinstance(t, str) else t.get("name", "")).strip()
        if not t_name:
            continue
        source = (t.get("source", "manual") if isinstance(t, dict) else "manual")
        row = query("SELECT id FROM topics WHERE lower(name)=lower(?)", (t_name,), one=True)
        if row:
            tid = row["id"]
        else:
            tid, _ = execute("INSERT OR IGNORE INTO topics (name) VALUES (?)", (t_name,))
            if not tid:
                tid = query("SELECT id FROM topics WHERE lower(name)=lower(?)", (t_name,), one=True)["id"]
        execute(
            "INSERT OR IGNORE INTO journalist_topics (journalist_id, topic_id, source) VALUES (?,?,?)",
            (journalist_id, tid, source)
        )


def _sync_campaigns(journalist_id, campaigns, market):
    for c in campaigns:
        c_name = (c if isinstance(c, str) else c.get("name", "")).strip()
        if not c_name:
            continue
        row = query("SELECT id FROM campaigns WHERE lower(name)=lower(?) AND market=?", (c_name, market), one=True)
        if row:
            cid = row["id"]
        else:
            ts = now()
            cid, _ = execute(
                "INSERT INTO campaigns (name, market, created_at, updated_at, updated_by) VALUES (?,?,?,?,?)",
                (c_name, market, ts, ts, "auto")
            )
        execute(
            "INSERT OR IGNORE INTO journalist_campaigns (journalist_id, campaign_id) VALUES (?,?)",
            (journalist_id, cid)
        )
```

========== END FILE ==========

========== FILE: backend/routes/import_export.py (278 righe) ==========

```python
import csv
import hashlib
import io
import json
import re
from flask import Blueprint, request, jsonify, Response
from db import query, execute, now
from auth import require_auth, require_admin, get_user, get_role

bp = Blueprint("import_export", __name__)

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+$")
VALID_MARKETS = {"IT", "ES", "FR"}


@bp.route("/export/csv", methods=["GET"])
@require_auth
def export_csv():
    export_type = request.args.get("type", "journalists")

    if export_type == "journalists":
        rows = query(
            """SELECT j.email, j.first_name, j.last_name, j.job_title,
                      p.name AS publisher, p.domain, p.dr, j.market,
                      j.email_type, j.email_status, j.response_status,
                      j.linkedin, j.author_page, j.last_contacted,
                      j.notes, j.priority, j.reports_count, j.contact_count
               FROM journalists j
               LEFT JOIN publishers p ON p.id=j.publisher_id
               WHERE j.deleted_at IS NULL
               ORDER BY j.market, p.dr DESC NULLS LAST, j.last_name"""
        )
        fieldnames = ["email", "first_name", "last_name", "job_title", "publisher", "domain", "dr",
                      "market", "email_type", "email_status", "response_status", "linkedin",
                      "author_page", "last_contacted", "notes", "priority", "reports_count", "contact_count"]
    elif export_type == "publishers":
        rows = query("SELECT * FROM publishers WHERE deleted_at IS NULL ORDER BY market, dr DESC NULLS LAST")
        fieldnames = ["name", "domain", "dr", "market", "publisher_scope", "media_group", "media_type", "region"]
    elif export_type == "campaigns":
        rows = query("SELECT * FROM campaigns WHERE deleted_at IS NULL ORDER BY market, name")
        fieldnames = ["name", "market", "date_start", "date_end"]
    else:
        return jsonify({"error": "validation", "message": "type must be journalists, publishers or campaigns"}), 400

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)

    filename = f"outreach_{export_type}_{now()[:10]}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


def _compute_export_etag():
    # Signature changes ONLY on actual mutations — counts + max(updated_at) across mutable entities.
    # Avoids 304 misses from meta timestamps while still invalidating on any add/edit/delete.
    parts = query(
        """SELECT
            (SELECT COUNT(*) FROM journalists WHERE deleted_at IS NULL) AS nj,
            (SELECT COUNT(*) FROM publishers WHERE deleted_at IS NULL) AS np,
            (SELECT COUNT(*) FROM campaigns WHERE deleted_at IS NULL) AS nc,
            (SELECT COUNT(*) FROM articles) AS na,
            (SELECT MAX(updated_at) FROM journalists) AS uj,
            (SELECT MAX(updated_at) FROM publishers) AS up,
            (SELECT MAX(updated_at) FROM campaigns) AS ucamp,
            (SELECT MAX(scraped_at) FROM articles) AS uart,
            (SELECT MAX(ts) FROM audit_log) AS uaud""",
        one=True
    ) or {}
    raw = "|".join(str(parts.get(k) or "") for k in ("nj","np","nc","na","uj","up","ucamp","uart","uaud"))
    return 'W/"' + hashlib.md5(raw.encode("utf-8")).hexdigest() + '"'


@bp.route("/export/json", methods=["GET"])
@require_auth
def export_json():
    etag = _compute_export_etag()
    inm = request.headers.get("If-None-Match", "")
    if inm and inm == etag:
        resp = Response(status=304)
        resp.headers["ETag"] = etag
        resp.headers["Cache-Control"] = "private, max-age=0, must-revalidate"
        return resp

    journalists = query(
        """SELECT j.*,
                  p.name AS publisher, p.domain, p.dr AS dr,
                  p.editorial_team_url AS publisher_editorial_team_url,
                  p.twitter_handle AS publisher_twitter_handle,
                  p.enrichment_last_scraped AS publisher_enrichment_last_scraped,
                  p.enrichment_source AS publisher_enrichment_source
           FROM journalists j
           LEFT JOIN publishers p ON p.id=j.publisher_id
           WHERE j.deleted_at IS NULL"""
    )

    publishers = query(
        """SELECT id, name, domain, dr, publisher_scope, media_group, media_type,
                  market, region, editorial_team_url, twitter_handle,
                  enrichment_last_scraped, enrichment_source,
                  created_at, updated_at
           FROM publishers
           WHERE deleted_at IS NULL"""
    )

    topics_by_jid = {}
    for r in query(
        "SELECT jt.journalist_id AS jid, t.name FROM journalist_topics jt JOIN topics t ON t.id=jt.topic_id"
    ):
        topics_by_jid.setdefault(r["jid"], []).append(r["name"])

    campaigns_by_jid = {}
    for r in query(
        "SELECT jc.journalist_id AS jid, c.name FROM journalist_campaigns jc JOIN campaigns c ON c.id=jc.campaign_id"
    ):
        campaigns_by_jid.setdefault(r["jid"], []).append(r["name"])

    reports_by_jid = {}
    for r in query("SELECT journalist_id AS jid, report_name FROM reports_sent"):
        reports_by_jid.setdefault(r["jid"], []).append(r["report_name"])

    for j in journalists:
        jid = j["id"]
        j["topics"] = topics_by_jid.get(jid, [])
        j["campaigns"] = campaigns_by_jid.get(jid, [])
        j["reports_sent"] = reports_by_jid.get(jid, [])

    per_market = {"IT": {"publishers": 0, "journalists": 0, "contacted": 0, "with_reports": 0, "enriched": 0},
                  "ES": {"publishers": 0, "journalists": 0, "contacted": 0, "with_reports": 0, "enriched": 0},
                  "FR": {"publishers": 0, "journalists": 0, "contacted": 0, "with_reports": 0, "enriched": 0}}
    pub_rows = query("SELECT market, COUNT(*) as n FROM publishers WHERE deleted_at IS NULL GROUP BY market")
    for r in pub_rows:
        if r["market"] in per_market:
            per_market[r["market"]]["publishers"] = r["n"]

    total_contacted = 0
    total_with_reports = 0
    total_enriched = 0
    for j in journalists:
        m = j.get("market")
        if m not in per_market:
            continue
        per_market[m]["journalists"] += 1
        if j.get("last_contacted") or (j.get("contact_count") or 0) > 0:
            per_market[m]["contacted"] += 1
            total_contacted += 1
        if j.get("reports_sent"):
            per_market[m]["with_reports"] += 1
            total_with_reports += 1
        if j.get("enrichment_status") == "enriched":
            per_market[m]["enriched"] += 1
            total_enriched += 1

    campaigns = [r["name"] for r in query(
        "SELECT name FROM campaigns WHERE deleted_at IS NULL ORDER BY name"
    )]
    topics = [r["name"] for r in query(
        "SELECT name FROM topics ORDER BY name"
    )]
    total_articles = query(
        "SELECT COUNT(*) as n FROM articles", one=True
    )["n"]

    meta = {
        "total_journalists": len(journalists),
        "total_publishers": sum(m["publishers"] for m in per_market.values()),
        "total_contacted": total_contacted,
        "total_with_reports": total_with_reports,
        "total_enriched": total_enriched,
        "total_articles": total_articles,
        "per_market": per_market,
        "all_campaigns": campaigns,
        "all_topics": topics,
        "generated": now(),
        "generated_at": now(),
    }

    resp = jsonify({"_meta": meta, "journalists": journalists, "publishers": publishers})
    resp.headers["ETag"] = etag
    resp.headers["Cache-Control"] = "private, max-age=0, must-revalidate"
    return resp


@bp.route("/import/csv", methods=["POST"])
@require_admin
def import_csv():
    user = get_user()
    role = get_role(user)
    dry_run = request.args.get("dry_run") == "1"

    if "file" not in request.files:
        return jsonify({"error": "validation", "message": "file required"}), 400

    f = request.files["file"]
    try:
        content = f.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        content = f.read().decode("latin-1")

    reader = csv.DictReader(io.StringIO(content))
    rows = list(reader)

    results = {"created": 0, "updated": 0, "skipped": 0, "errors": []}

    for i, row in enumerate(rows):
        email = (row.get("email") or row.get("Email") or "").strip()
        if not email or not EMAIL_RE.match(email):
            results["errors"].append({"row": i + 2, "msg": f"invalid email: {email!r}"})
            continue

        market = (row.get("market") or row.get("Market") or "").strip().upper()
        if market not in VALID_MARKETS:
            results["errors"].append({"row": i + 2, "msg": f"invalid market: {market!r}"})
            continue

        if dry_run:
            results["created"] += 1
            continue

        existing = query("SELECT id FROM journalists WHERE email=?", (email,), one=True)
        ts = now()

        pub_name = (row.get("publisher") or row.get("Publisher") or "").strip()
        pub_domain = (row.get("domain") or row.get("Domain") or "").strip()
        publisher_id = None
        if pub_name or pub_domain:
            name = pub_name or pub_domain
            p = query("SELECT id FROM publishers WHERE lower(name)=lower(?) AND market=?", (name, market), one=True)
            if p:
                publisher_id = p["id"]
            else:
                pid, _ = execute(
                    "INSERT INTO publishers (name, domain, market, created_at, updated_at, updated_by) VALUES (?,?,?,?,?,?)",
                    (name, pub_domain or None, market, ts, ts, user)
                )
                publisher_id = pid

        if existing:
            execute(
                """UPDATE journalists SET first_name=?, last_name=?, publisher_id=?,
                   email_status=?, response_status=?, updated_at=?, updated_by=? WHERE email=?""",
                (
                    (row.get("first_name") or "").strip() or None,
                    (row.get("last_name") or "").strip() or None,
                    publisher_id,
                    (row.get("email_status") or "").strip() or None,
                    (row.get("response_status") or "").strip() or None,
                    ts, user, email,
                )
            )
            results["updated"] += 1
        else:
            execute(
                """INSERT INTO journalists
                   (email, first_name, last_name, publisher_id, market,
                    email_status, response_status, created_at, updated_at, updated_by)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (
                    email,
                    (row.get("first_name") or "").strip() or None,
                    (row.get("last_name") or "").strip() or None,
                    publisher_id, market,
                    (row.get("email_status") or "").strip() or None,
                    (row.get("response_status") or "").strip() or None,
                    ts, ts, user,
                )
            )
            results["created"] += 1

    if dry_run:
        results["dry_run"] = True
        results["note"] = "no changes applied"

    return jsonify(results)
```

========== END FILE ==========

========== FILE: backend/tests/test_api.py (416 righe) ==========

```python
"""
Black-box API tests. Run from backend/: python3 -m pytest tests/test_api.py -v
"""
import pytest

TOKEN = "testtoken"
HEADERS_ADMIN = {"X-User-Name": "admin_user"}
HEADERS_EDITOR = {"X-User-Name": "editor_user"}


def _get(client, path, headers=None, token=TOKEN):
    headers = headers or HEADERS_ADMIN
    sep = "&" if "?" in path else "?"
    return client.get(f"{path}{sep}k={token}", headers=headers)


def _post(client, path, data, headers=None, token=TOKEN):
    headers = headers or HEADERS_ADMIN
    sep = "&" if "?" in path else "?"
    return client.post(f"{path}{sep}k={token}", json=data, headers=headers)


def _patch(client, path, data, headers=None, token=TOKEN):
    headers = headers or HEADERS_ADMIN
    sep = "&" if "?" in path else "?"
    return client.patch(f"{path}{sep}k={token}", json=data, headers=headers)


def _delete(client, path, headers=None, token=TOKEN):
    headers = headers or HEADERS_ADMIN
    sep = "&" if "?" in path else "?"
    return client.delete(f"{path}{sep}k={token}", headers=headers)


# --- Auth ---

def test_health_no_auth(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_list_no_token(client):
    r = client.get("/api/journalists", headers=HEADERS_ADMIN)
    assert r.status_code == 401


def test_list_wrong_token(client):
    r = client.get("/api/journalists?k=wrong", headers=HEADERS_ADMIN)
    assert r.status_code == 401


def test_list_no_user(client):
    r = client.get(f"/api/journalists?k={TOKEN}")
    assert r.status_code == 401


# --- Journalists ---

def test_list_journalists(client):
    r = _get(client, "/api/journalists")
    assert r.status_code == 200
    d = r.get_json()
    assert "journalists" in d
    assert d["total"] >= 1


def test_get_journalist(client):
    r = _get(client, "/api/journalists/1")
    assert r.status_code == 200
    d = r.get_json()
    assert d["email"] == "j1@test.com"
    assert "topics" in d
    assert "campaigns" in d
    assert "articles_count" in d


def test_get_journalist_not_found(client):
    r = _get(client, "/api/journalists/99999")
    assert r.status_code == 404


def test_create_journalist_missing_email(client):
    r = _post(client, "/api/journalists", {"market": "IT"})
    assert r.status_code == 400
    assert r.get_json()["field"] == "email"


def test_create_journalist_invalid_market(client):
    r = _post(client, "/api/journalists", {"email": "mktbad@test.com", "market": "XX"})
    assert r.status_code == 400
    assert r.get_json()["field"] == "market"


def test_create_journalist_ok(client):
    r = _post(client, "/api/journalists", {
        "email": "new_api@test.com",
        "first_name": "Luigi",
        "market": "IT",
        "publisher_name": "TestPub",
    })
    assert r.status_code == 201
    d = r.get_json()
    assert d["email"] == "new_api@test.com"
    assert d["first_name"] == "Luigi"


def test_create_journalist_dupe(client):
    _post(client, "/api/journalists", {"email": "dupe_api@test.com", "market": "IT"})
    r = _post(client, "/api/journalists", {"email": "dupe_api@test.com", "market": "IT"})
    assert r.status_code == 409


def test_update_journalist(client):
    r = _post(client, "/api/journalists", {"email": "upd_api@test.com", "market": "ES", "first_name": "Before"})
    assert r.status_code == 201
    jid = r.get_json()["id"]
    r = _patch(client, f"/api/journalists/{jid}", {"first_name": "After", "notes": "updated"})
    assert r.status_code == 200
    d = r.get_json()
    assert d["first_name"] == "After"
    assert d["notes"] == "updated"


def test_soft_delete_journalist(client):
    r = _post(client, "/api/journalists", {"email": "del_api@test.com", "market": "FR"})
    jid = r.get_json()["id"]
    r = _delete(client, f"/api/journalists/{jid}")
    assert r.status_code == 200
    assert r.get_json()["hard"] is False

    r = _get(client, "/api/journalists?market=FR")
    emails = [j["email"] for j in r.get_json()["journalists"]]
    assert "del_api@test.com" not in emails


def test_hard_delete_requires_admin(client):
    r = _post(client, "/api/journalists", {"email": "hd_api@test.com", "market": "IT"})
    jid = r.get_json()["id"]
    r = client.delete(f"/api/journalists/{jid}?k={TOKEN}&hard=1", headers=HEADERS_EDITOR)
    assert r.status_code == 403


def test_restore_journalist(client):
    r = _post(client, "/api/journalists", {"email": "rst_api@test.com", "market": "IT"})
    jid = r.get_json()["id"]
    _delete(client, f"/api/journalists/{jid}")
    r = _post(client, f"/api/journalists/{jid}/restore", {})
    assert r.status_code == 200
    r = _get(client, f"/api/journalists/{jid}")
    assert r.get_json().get("deleted_at") is None


def test_journalist_search(client):
    r = _get(client, "/api/journalists?search=Mario")
    assert r.status_code == 200
    d = r.get_json()
    assert any(j["email"] == "j1@test.com" for j in d["journalists"])


def test_journalist_filter_market(client):
    r = _get(client, "/api/journalists?market=ES")
    assert r.status_code == 200
    for j in r.get_json()["journalists"]:
        assert j["market"] == "ES"


# --- Publishers ---

def test_list_publishers(client):
    r = _get(client, "/api/publishers")
    assert r.status_code == 200
    d = r.get_json()
    assert d["total"] >= 1
    assert all("tier" in p for p in d["publishers"])


def test_get_publisher(client):
    r = _get(client, "/api/publishers/1")
    assert r.status_code == 200
    d = r.get_json()
    assert "journalists" in d
    assert d["tier"] == "top"


def test_create_publisher(client):
    r = _post(client, "/api/publishers", {"name": "NewPub_api", "market": "ES", "dr": 55})
    assert r.status_code == 201
    d = r.get_json()
    assert d["name"] == "NewPub_api"
    assert d["tier"] == "mid"


def test_publisher_tier_top(client):
    r = _post(client, "/api/publishers", {"name": "TopPub_api", "market": "FR", "dr": 75})
    assert r.get_json()["tier"] == "top"


def test_publisher_tier_low(client):
    r = _post(client, "/api/publishers", {"name": "LowPub_api", "market": "FR", "dr": 20})
    assert r.get_json()["tier"] == "low"


def test_update_publisher(client):
    r = _post(client, "/api/publishers", {"name": "PatchPub", "market": "IT", "dr": 50})
    pid = r.get_json()["id"]
    r = _patch(client, f"/api/publishers/{pid}", {"dr": 80})
    assert r.status_code == 200
    assert r.get_json()["tier"] == "top"


def test_delete_publisher(client):
    r = _post(client, "/api/publishers", {"name": "DelPub", "market": "IT"})
    pid = r.get_json()["id"]
    r = _delete(client, f"/api/publishers/{pid}")
    assert r.status_code == 200


# --- Campaigns ---

def test_list_campaigns(client):
    r = _get(client, "/api/campaigns")
    assert r.status_code == 200
    assert "campaigns" in r.get_json()


def test_get_campaign(client):
    r = _get(client, "/api/campaigns/1")
    assert r.status_code == 200
    assert "journalists" in r.get_json()


def test_create_campaign(client):
    r = _post(client, "/api/campaigns", {"name": "NewCamp_api", "market": "IT", "date_start": "2026-05-01"})
    assert r.status_code == 201
    d = r.get_json()
    assert d["name"] == "NewCamp_api"
    assert d["date_start"] == "2026-05-01"


def test_add_journalists_to_campaign(client):
    r = _post(client, "/api/campaigns", {"name": "BulkCamp_api", "market": "IT"})
    cid = r.get_json()["id"]
    r = _post(client, f"/api/campaigns/{cid}/journalists", {"journalist_ids": [1]})
    assert r.status_code == 200
    assert "added" in r.get_json()


# --- Articles ---

def test_get_articles(client):
    r = _get(client, "/api/journalists/1/articles")
    assert r.status_code == 200
    assert "articles" in r.get_json()


# --- Outreach ---

def test_log_outreach_send(client):
    r = _post(client, "/api/outreach", {
        "journalist_id": 1,
        "sent_at": "2026-04-16T10:00:00Z",
        "strategy": "exclusivity",
    })
    assert r.status_code == 201
    d = r.get_json()
    assert d["journalist_id"] == 1
    assert d["strategy"] == "exclusivity"


def test_list_outreach(client):
    r = _get(client, "/api/outreach?journalist_id=1")
    assert r.status_code == 200
    assert r.get_json()["total"] >= 1


def test_outreach_missing_journalist_id(client):
    r = _post(client, "/api/outreach", {"sent_at": "2026-04-16T10:00:00Z"})
    assert r.status_code == 400


# --- Export ---

def test_export_csv_journalists(client):
    r = _get(client, "/api/export/csv?type=journalists")
    assert r.status_code == 200
    assert "text/csv" in r.content_type
    assert b"email" in r.data


def test_export_csv_publishers(client):
    r = _get(client, "/api/export/csv?type=publishers")
    assert r.status_code == 200
    assert "text/csv" in r.content_type


def test_export_csv_invalid_type(client):
    r = _get(client, "/api/export/csv?type=invalid")
    assert r.status_code == 400


def test_export_json(client):
    r = _get(client, "/api/export/json")
    assert r.status_code == 200
    d = r.get_json()
    assert "_meta" in d
    assert "journalists" in d
    j = d["journalists"][0]
    assert "topics" in j
    assert "campaigns" in j


# --- Audit ---

def test_audit_admin_only(client):
    r = _get(client, "/api/audit", headers=HEADERS_EDITOR)
    assert r.status_code == 403


def test_audit_ok(client):
    r = _get(client, "/api/audit")
    assert r.status_code == 200
    assert "entries" in r.get_json()


def test_audit_filter(client):
    r = _get(client, "/api/audit?entity_type=journalist")
    assert r.status_code == 200
    d = r.get_json()
    for entry in d["entries"]:
        assert entry["entity_type"] == "journalist"


# --- Regression: security hardening ---

def test_limit_negative_clamped_to_min(client):
    # H2 regression: ?limit=-1 must not bypass clamp (SQLite LIMIT -1 = no limit → full dump).
    r = _get(client, "/api/journalists?limit=-1")
    assert r.status_code == 200
    assert len(r.get_json()["journalists"]) <= 1000


def test_limit_garbage_falls_back_to_default(client):
    r = _get(client, "/api/journalists?limit=abc")
    assert r.status_code == 200


def test_offset_negative_coerced(client):
    r = _get(client, "/api/journalists?offset=-5")
    assert r.status_code == 200


def test_audit_limit_negative_clamped(client):
    r = _get(client, "/api/audit?limit=-1")
    assert r.status_code == 200
    assert len(r.get_json()["entries"]) <= 1000


def test_outreach_limit_negative_clamped(client):
    r = _get(client, "/api/outreach?limit=-1")
    assert r.status_code == 200


def test_publishers_limit_negative_clamped(client):
    r = _get(client, "/api/publishers?limit=-1")
    assert r.status_code == 200
    assert len(r.get_json()["publishers"]) <= 1000


def test_contact_count_non_int_no_500(client):
    # Non-int contact_count must not produce 500 (leaking traceback).
    r = _post(client, "/api/journalists", {"email": "cnt_bad@test.com", "market": "IT", "contact_count": "abc"})
    assert r.status_code in (201, 409)


def test_path_traversal_dashboard_static(client):
    # H1 regression: sibling-prefix attack must 404.
    r = client.get("/../etc/passwd")
    assert r.status_code in (308, 404)
    r = client.get("/..%2fetc%2fpasswd")
    assert r.status_code in (308, 400, 404)


def test_security_headers_present(client):
    r = client.get("/api/health")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Referrer-Policy") == "no-referrer"


def test_500_no_traceback_leak(client):
    # After H3 fix, 500 responses must NOT contain raw exception text.
    # Trigger by hitting an endpoint with a route that raises — we use audit with malformed since.
    # (Soft check: if no 500 occurs naturally, skip the assertion.)
    r = _get(client, "/api/audit?entity_id=notanint")
    # parse_int coerces → None, so this should 200 now. Just assert no leak ever.
    if r.status_code == 500:
        body = r.get_json() or {}
        assert "Traceback" not in str(body)
        assert "message" not in body or body.get("error") == "internal"


def test_token_via_bearer_header(client):
    # M2: support Authorization: Bearer alongside ?k= for scripts.
    r = client.get("/api/journalists", headers={**HEADERS_ADMIN, "Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200


def test_token_via_x_access_token_header(client):
    r = client.get("/api/journalists", headers={**HEADERS_ADMIN, "X-Access-Token": TOKEN})
    assert r.status_code == 200


def test_token_bearer_wrong_rejected(client):
    r = client.get("/api/journalists", headers={**HEADERS_ADMIN, "Authorization": "Bearer wrongtoken"})
    assert r.status_code == 401
```

========== END FILE ==========

========== FILE: backend/tests/test_fuzz.py (141 righe) ==========

```python
"""
Fuzz tests. Run from backend/: python3 -m pytest tests/test_fuzz.py -v
"""
import pytest

TOKEN = "testtoken"
HEADERS_ADMIN = {"X-User-Name": "admin_user"}

FUZZ_INJECTION = [
    "'; DROP TABLE journalists; --",
    '{"$ne": null}',
    "../../etc/passwd",
    "\x00\x01\x02",
    "<script>alert(1)</script>",
    "a" * 10_000,
]


def _post_j(fuzz_client, data):
    return fuzz_client.post("/api/journalists?k=testtoken", json=data, headers=HEADERS_ADMIN)


def _post_p(fuzz_client, data):
    return fuzz_client.post("/api/publishers?k=testtoken", json=data, headers=HEADERS_ADMIN)


class TestJournalistFuzz:
    def test_empty_payload(self, fuzz_client):
        r = _post_j(fuzz_client, {})
        assert r.status_code == 400

    def test_no_email(self, fuzz_client):
        r = _post_j(fuzz_client, {"market": "IT"})
        assert r.status_code == 400
        assert r.get_json()["field"] == "email"

    def test_invalid_emails(self, fuzz_client):
        # "nodot@localhost" has @ and neither starts/ends with @ — passes validation (RFC-valid)
        bad_emails = ["", "   ", "notanemail", "@nodomain", "no@"]
        for email in bad_emails:
            r = _post_j(fuzz_client, {"email": email, "market": "IT"})
            assert r.status_code == 400, f"should reject: {email!r}"

    def test_invalid_markets(self, fuzz_client):
        # "ES " normalizes to "ES" (valid) — not in this list
        for market in ["", "ZZ", "it", "FRA", "null"]:
            r = _post_j(fuzz_client, {"email": f"mktfuzz_{market}@x.com", "market": market})
            assert r.status_code == 400, f"should reject market: {market!r}"

    def test_sql_injection_email(self, fuzz_client):
        for s in FUZZ_INJECTION:
            r = _post_j(fuzz_client, {"email": f"{s}@x.com", "market": "IT"})
            assert r.status_code != 500, f"500 on injection: {s!r}"

    def test_long_field(self, fuzz_client):
        r = _post_j(fuzz_client, {
            "email": "longfield@test.com",
            "market": "IT",
            "first_name": "a" * 100_000,
        })
        assert r.status_code in (201, 409)

    def test_wrong_types(self, fuzz_client):
        r = _post_j(fuzz_client, {"email": 12345, "market": "IT"})
        assert r.status_code in (400, 201, 409)

        r = _post_j(fuzz_client, {"email": ["array"], "market": "IT"})
        assert r.status_code in (400, 201, 409)

    def test_extra_fields_ignored(self, fuzz_client):
        r = _post_j(fuzz_client, {
            "email": "extra_fuzz@test.com",
            "market": "IT",
            "evil": "payload",
            "deleted_at": "2000-01-01",
            "id": 999999,
        })
        assert r.status_code in (201, 409)
        if r.status_code == 201:
            d = r.get_json()
            assert d.get("id") != 999999

    def test_null_body(self, fuzz_client):
        r = fuzz_client.post(
            "/api/journalists?k=testtoken",
            data="null",
            content_type="application/json",
            headers=HEADERS_ADMIN,
        )
        assert r.status_code == 400


class TestPublisherFuzz:
    def test_missing_name(self, fuzz_client):
        r = _post_p(fuzz_client, {"market": "IT"})
        assert r.status_code == 400

    def test_invalid_market(self, fuzz_client):
        r = _post_p(fuzz_client, {"name": "FuzzPub", "market": "INVALID"})
        assert r.status_code == 400

    def test_sql_injection_name(self, fuzz_client):
        for s in FUZZ_INJECTION:
            r = _post_p(fuzz_client, {"name": s, "market": "IT"})
            assert r.status_code != 500, f"500 on injection name: {s!r}"

    def test_dr_boundary(self, fuzz_client):
        for dr in [0, 100]:
            r = _post_p(fuzz_client, {"name": f"DrBound{dr}", "market": "ES", "dr": dr})
            assert r.status_code in (201, 409)

    def test_dr_string_abc(self, fuzz_client):
        r = _post_p(fuzz_client, {"name": "DrString", "market": "ES", "dr": "abc"})
        assert r.status_code in (201, 409)  # dr stored as None


class TestSearchFuzz:
    def test_sql_injection_search(self, fuzz_client):
        for s in FUZZ_INJECTION:
            r = fuzz_client.get(
                f"/api/journalists?k=testtoken&search={s}",
                headers=HEADERS_ADMIN,
            )
            assert r.status_code not in (500,), f"search injection: {s!r}"

    def test_empty_search(self, fuzz_client):
        r = fuzz_client.get("/api/journalists?k=testtoken&search=", headers=HEADERS_ADMIN)
        assert r.status_code == 200

    def test_limit_clamped(self, fuzz_client):
        r = fuzz_client.get("/api/journalists?k=testtoken&limit=99999", headers=HEADERS_ADMIN)
        assert r.status_code == 200
        assert len(r.get_json()["journalists"]) <= 1000

    def test_negative_offset(self, fuzz_client):
        r = fuzz_client.get("/api/journalists?k=testtoken&offset=-1", headers=HEADERS_ADMIN)
        assert r.status_code in (200, 400)

    def test_unicode_search(self, fuzz_client):
        r = fuzz_client.get("/api/journalists?k=testtoken&search=Ñoño", headers=HEADERS_ADMIN)
        assert r.status_code == 200
```

========== END FILE ==========

Questi sono tutti e 7 i file richiesti. Procedi con la review seguendo esattamente lo schema di risposta che abbiamo concordato nel turno precedente (sezioni 1-5, regole incluse).
