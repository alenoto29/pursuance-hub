import hmac
import os
from functools import wraps
from flask import request, jsonify, g

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")
ADMIN_NAMES = {n.strip().lower() for n in os.getenv("ADMIN_NAMES", "").split(",") if n.strip()}


def _parse_user_tokens():
    """USER_TOKENS env format: 'alice:tok1,bob:tok2'. Empty dict = legacy shared-token mode."""
    out = {}
    for part in os.getenv("USER_TOKENS", "").split(","):
        part = part.strip()
        if ":" not in part:
            continue
        name, tok = part.split(":", 1)
        name = name.strip().lower()
        tok = tok.strip()
        if name and tok:
            out[name] = tok
    return out


USER_TOKENS = _parse_user_tokens()


def _extract_token():
    tok = request.args.get("k", "")
    if tok:
        return tok
    auth_hdr = request.headers.get("Authorization", "")
    if auth_hdr.startswith("Bearer "):
        return auth_hdr[7:].strip()
    return request.headers.get("X-Access-Token", "").strip()


def _authenticate():
    """Populate g._auth_user, g._auth_role. Returns True if request is authenticated."""
    token = _extract_token()
    if not token:
        return False

    if USER_TOKENS:
        for user, expected in USER_TOKENS.items():
            if hmac.compare_digest(token, expected):
                g._auth_user = user
                g._auth_role = "admin" if user in ADMIN_NAMES else "editor"
                return True
        return False

    if not ACCESS_TOKEN or not hmac.compare_digest(token, ACCESS_TOKEN):
        return False
    name = (request.headers.get("X-User-Name") or "").strip()
    if not name:
        return False
    g._auth_user = name
    g._auth_role = "admin" if name.lower() in ADMIN_NAMES else "editor"
    return True


def _token_valid():
    """Back-compat helper for endpoints that accept token without user name (e.g. /api/meta)."""
    token = _extract_token()
    if not token:
        return False
    if USER_TOKENS:
        for expected in USER_TOKENS.values():
            if hmac.compare_digest(token, expected):
                return True
        return False
    return bool(ACCESS_TOKEN) and hmac.compare_digest(token, ACCESS_TOKEN)


def get_user():
    if getattr(g, "_auth_user", None):
        return g._auth_user
    name = (request.headers.get("X-User-Name") or "").strip()
    return name or None


def get_role(user=None):
    if getattr(g, "_auth_role", None):
        return g._auth_role
    user = user or get_user()
    if not user:
        return None
    return "admin" if user.lower() in ADMIN_NAMES else "editor"


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not _authenticate():
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        return f(*args, **kwargs)
    return wrapper


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not _authenticate():
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        if g._auth_role != "admin":
            return jsonify({"error": "forbidden", "message": "admin only"}), 403
        return f(*args, **kwargs)
    return wrapper
