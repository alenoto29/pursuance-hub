"""Shared helpers for the DeepSeek overnight enrichment pipeline.

Reuses the battle-tested author-page discovery + article scraping from
tools/enrich_journalists.py (no duplication), adds an Ollama/DeepSeek caller
with strict-JSON parsing and atomic file writes.

Model: minimax-m2.7:cloud (Ollama cloud, $0). Returns clean JSON in the
response field; internal thinking is separate. Keep num_predict generous so the
JSON is never truncated by the model's hidden reasoning.
"""
from __future__ import annotations
import json
import os
import sys
import time
import tempfile
from pathlib import Path

# ── paths ─────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent      # outreach-publishers/
TOOLS = ROOT / "tools"
DATA_JSON = ROOT / "dashboard" / "data.json"
ENTITIES_DIR = ROOT / "entities"
OUT = ROOT / ".tmp" / "dse"                                 # checkpoint dir (gitignored)
TARGETS_FILE = OUT / "targets.json"
SCRAPED_DIR = OUT / "scraped"
PROFILES_DIR = OUT / "profiles"
ERRORS_LOG = OUT / "errors.log"

MODEL = "minimax-m2.7:cloud"

# Reuse scraping primitives from the existing enrichment tool.
sys.path.insert(0, str(TOOLS))
from enrich_journalists import (                            # noqa: E402
    slugify,
    try_discover_author_page,
    fetch_page,
    extract_articles,
    extract_bio,
)


# ── ids & io ──────────────────────────────────────────────────────────
def journalist_id(j: dict) -> str:
    """Stable per-journalist key. Email when present (writeback matches prod
    by email), else name-slug @@ domain."""
    email = (j.get("email") or "").strip().lower()
    if email:
        return email
    return f"{slugify(j.get('first_name','') + ' ' + j.get('last_name',''))}@@{(j.get('domain') or '').lower()}"


def safe_name(jid: str) -> str:
    """Filesystem-safe filename for a journalist id."""
    return slugify(jid.replace("@", "-at-").replace(".", "-")) or "unknown"


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def log_error(stage: str, jid: str, err: str, detail: str = "") -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    line = json.dumps({"stage": stage, "id": jid, "error": err, "detail": detail},
                      ensure_ascii=False)
    with open(ERRORS_LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ── deepseek ───────────────────────────────────────────────────────────
def call_deepseek_json(prompt: str, timeout: int = 120, retries: int = 2):
    """Call DeepSeek, parse strict JSON from the response.

    Returns (obj, None) on success or (None, error_class). Strips ```json
    fences and trailing prose; retries on parse/empty failures.
    """
    import ollama
    last_err = "unknown"
    for attempt in range(retries + 1):
        try:
            resp = ollama.generate(
                model=MODEL,
                prompt=prompt,
                options={"temperature": 0, "num_predict": 4096},
                think=False,
                stream=False,
            )
        except Exception as e:                              # noqa: BLE001
            last_err = f"client_{type(e).__name__}"
            time.sleep(1.5)
            continue

        out = (getattr(resp, "response", None) or "").strip()
        if not out and isinstance(resp, dict):
            out = (resp.get("response") or "").strip()
        if not out:
            last_err = "empty_output"
            continue

        obj = _extract_json(out)
        if obj is not None:
            return obj, None
        last_err = "json_parse"
    return None, last_err


def _extract_json(text: str):
    """Best-effort: pull the first JSON object out of an LLM response."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("```", 2)[1] if t.count("```") >= 2 else t.strip("`")
        if t.lstrip().lower().startswith("json"):
            t = t.lstrip()[4:]
    start = t.find("{")
    end = t.rfind("}")
    if start == -1 or end == -1 or end < start:
        return None
    try:
        return json.loads(t[start:end + 1])
    except json.JSONDecodeError:
        return None
