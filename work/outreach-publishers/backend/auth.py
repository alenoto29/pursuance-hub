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
