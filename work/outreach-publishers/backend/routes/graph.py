import json
import subprocess
import threading
from pathlib import Path
from flask import Blueprint, request, jsonify, send_file
from db import query
from auth import require_auth, require_admin, get_user

bp = Blueprint("graph", __name__)

GRAPH_JSON = Path(__file__).resolve().parent.parent.parent / "dashboard" / "graph.json"
BUILD_SCRIPT = Path(__file__).resolve().parent.parent.parent / "tools" / "build_knowledge_graph.py"

_jobs = {}
_lock = threading.Lock()


@bp.route("/graph", methods=["GET"])
@require_auth
def get_graph():
    if not GRAPH_JSON.exists():
        return jsonify({"error": "not_found", "message": "graph.json not built yet"}), 404
    return send_file(str(GRAPH_JSON), mimetype="application/json")


@bp.route("/graph/rebuild", methods=["POST"])
@require_admin
def rebuild_graph():
    if not BUILD_SCRIPT.exists():
        return jsonify({"error": "not_found", "message": "build_knowledge_graph.py not found"}), 404

    import uuid
    job_id = uuid.uuid4().hex[:8]

    def _run(job_id):
        with _lock:
            _jobs[job_id] = {"status": "running", "output": "", "error": ""}
        try:
            result = subprocess.run(
                ["python3", str(BUILD_SCRIPT)],
                capture_output=True, text=True, timeout=300
            )
            with _lock:
                if result.returncode == 0:
                    _jobs[job_id] = {"status": "done", "output": result.stdout[-2000:], "error": ""}
                else:
                    _jobs[job_id] = {"status": "failed", "output": result.stdout[-2000:], "error": result.stderr[-2000:]}
        except subprocess.TimeoutExpired:
            with _lock:
                _jobs[job_id] = {"status": "failed", "output": "", "error": "timeout after 300s"}
        except Exception as e:
            with _lock:
                _jobs[job_id] = {"status": "failed", "output": "", "error": str(e)}

    t = threading.Thread(target=_run, args=(job_id,), daemon=True)
    t.start()

    return jsonify({"job_id": job_id, "status": "queued"})


@bp.route("/graph/jobs/<job_id>", methods=["GET"])
@require_admin
def job_status(job_id):
    with _lock:
        job = _jobs.get(job_id)
    if not job:
        return jsonify({"error": "not_found", "message": "job not found"}), 404
    return jsonify({"job_id": job_id, **job})
