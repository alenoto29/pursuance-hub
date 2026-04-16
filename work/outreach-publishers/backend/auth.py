import os
from functools import wraps
from flask import request, jsonify

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")
ADMIN_NAMES = {n.strip().lower() for n in os.getenv("ADMIN_NAMES", "").split(",") if n.strip()}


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
        token = request.args.get("k", "")
        if not ACCESS_TOKEN or token != ACCESS_TOKEN:
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        user = get_user()
        if not user:
            return jsonify({"error": "unauthorized", "message": "X-User-Name header required"}), 401
        return f(*args, **kwargs)
    return wrapper


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.args.get("k", "")
        if not ACCESS_TOKEN or token != ACCESS_TOKEN:
            return jsonify({"error": "unauthorized", "message": "invalid token"}), 401
        user = get_user()
        if not user:
            return jsonify({"error": "unauthorized", "message": "X-User-Name header required"}), 401
        if get_role(user) != "admin":
            return jsonify({"error": "forbidden", "message": "admin only"}), 403
        return f(*args, **kwargs)
    return wrapper
