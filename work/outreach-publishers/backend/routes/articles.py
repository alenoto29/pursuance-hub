import json
from flask import Blueprint, request, jsonify
from db import query, execute, now
from auth import require_auth, require_admin, get_user

bp = Blueprint("articles", __name__)


@bp.route("/journalists/<int:jid>/articles", methods=["GET"])
@require_auth
def get_articles(jid):
    j = query("SELECT id FROM journalists WHERE id=?", (jid,), one=True)
    if not j:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404
    rows = query(
        "SELECT * FROM articles WHERE journalist_id=? ORDER BY date DESC, scraped_at DESC",
        (jid,)
    )
    for r in rows:
        if r.get("topics_inferred"):
            try:
                r["topics_inferred"] = json.loads(r["topics_inferred"])
            except (ValueError, TypeError):
                r["topics_inferred"] = []
    return jsonify({"articles": rows})


@bp.route("/journalists/<int:jid>/articles", methods=["POST"])
@require_admin
def add_articles(jid):
    j = query("SELECT id FROM journalists WHERE id=?", (jid,), one=True)
    if not j:
        return jsonify({"error": "not_found", "message": "journalist not found"}), 404

    data = request.get_json(silent=True) or {}
    articles = data.get("articles") or []
    if not isinstance(articles, list):
        return jsonify({"error": "validation", "message": "articles must be array"}), 400

    created = 0
    skipped = 0
    ts = now()

    for art in articles:
        title = (art.get("title") or "").strip()
        url = (art.get("url") or "").strip()
        if not title or not url:
            continue
        topics = art.get("topics_inferred") or art.get("topics") or []
        topics_json = json.dumps(topics) if topics else None
        existing = query("SELECT id FROM articles WHERE url=?", (url,), one=True)
        if existing:
            skipped += 1
            continue
        execute(
            "INSERT INTO articles (journalist_id, title, url, date, topics_inferred, scraped_at) VALUES (?,?,?,?,?,?)",
            (jid, title, url, (art.get("date") or "").strip() or None, topics_json, ts)
        )
        created += 1

    return jsonify({"created": created, "skipped_dupe": skipped})
