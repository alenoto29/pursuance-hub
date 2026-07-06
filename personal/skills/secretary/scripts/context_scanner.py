#!/usr/bin/env python3
"""
Context Scanner — deterministic data extraction for the Secretary skill.
Reads git log, file modification times, and project structure.
Outputs structured JSON for the AI to reason about.

Usage:
    python3 context_scanner.py --mode scan|wrap|review [--days N]
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]  # scripts → secretary → skills → personal → root

# Projects to track (path relative to repo root)
PROJECTS = {
    "scheda-offerta": "work/seo/scheda-offerta",
    "spec_offerte_ready": "work/seo/spec_offerte_ready",
    "sentiment_insta": "work/seo/sentiment_insta",
    "landing-risparmio": "work/seo/landing-risparmio",
    "lead-gen": "work/seo/lead-gen",
    "off-page": "work/seo/off-page",
    "seo-audit": "work/seo/skills/seo-audit",
    "audit": "work/seo/audit",
    "tools-brainstorming": "work/seo/tools-brainstorming",
    "high-energy-funnel": "work/seo/high-energy-funnel",
    "29": "personal/29",
    "study-python": "study/python",
    "study-architettura": "study/architettura",
    "skills": "personal/skills",
}


def run_git(args: list[str], cwd: str | None = None) -> str:
    """Run a git command and return stdout."""
    result = subprocess.run(
        ["git"] + args,
        capture_output=True,
        text=True,
        cwd=cwd or str(REPO_ROOT),
    )
    return result.stdout.strip()


def get_git_log(days: int = 7, path: str | None = None) -> list[dict]:
    """Get git log entries for the last N days."""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    args = [
        "log",
        f"--since={since}",
        "--format=%H|%h|%s|%ai|%an",
        "--no-merges",
    ]
    if path:
        args += ["--", path]

    output = run_git(args)
    if not output:
        return []

    entries = []
    for line in output.split("\n"):
        parts = line.split("|", 4)
        if len(parts) == 5:
            entries.append({
                "hash": parts[0],
                "short_hash": parts[1],
                "message": parts[2],
                "date": parts[3],
                "author": parts[4],
            })
    return entries


def get_recent_files(hours: int = 8) -> list[dict]:
    """Get files modified in the last N hours (from git diff)."""
    output = run_git(["diff", "--name-only", f"HEAD~20", "HEAD"])
    if not output:
        return []

    files = []
    for f in output.split("\n"):
        if f and not f.startswith("."):
            full_path = REPO_ROOT / f
            if full_path.exists():
                mtime = datetime.fromtimestamp(full_path.stat().st_mtime)
                files.append({
                    "path": f,
                    "modified": mtime.isoformat(),
                    "hours_ago": round((datetime.now() - mtime).total_seconds() / 3600, 1),
                })

    files.sort(key=lambda x: x["hours_ago"])
    return files[:30]


def get_project_freshness() -> list[dict]:
    """Calculate days since last git activity for each project."""
    freshness = []

    for name, rel_path in PROJECTS.items():
        full_path = REPO_ROOT / rel_path
        if not full_path.exists():
            continue

        # Last commit touching this project
        log = run_git(["log", "-1", "--format=%ai|%s", "--", rel_path])
        if log:
            parts = log.split("|", 1)
            last_date = datetime.fromisoformat(parts[0].strip())
            now = datetime.now(timezone.utc) if last_date.tzinfo else datetime.now()
            days_ago = (now - last_date).days
            last_message = parts[1] if len(parts) > 1 else ""
        else:
            days_ago = -1
            last_date = None
            last_message = "nessun commit"

        # Check for .tmp/ (work in progress)
        has_tmp = (full_path / ".tmp").exists() and any((full_path / ".tmp").iterdir()) if (full_path / ".tmp").exists() else False

        freshness.append({
            "project": name,
            "path": rel_path,
            "days_since_last_commit": days_ago,
            "last_commit_date": last_date.isoformat() if last_date else None,
            "last_commit_message": last_message,
            "has_wip_tmp": has_tmp,
        })

    freshness.sort(key=lambda x: x["days_since_last_commit"], reverse=True)
    return freshness


def get_focus_distribution(days: int = 7) -> dict:
    """Calculate commit distribution across projects in the last N days."""
    distribution = {}

    for name, rel_path in PROJECTS.items():
        commits = get_git_log(days=days, path=rel_path)
        if commits:
            distribution[name] = {
                "commits": len(commits),
                "last_commit": commits[0]["message"],
                "last_date": commits[0]["date"],
            }

    # Sort by commit count descending
    distribution = dict(
        sorted(distribution.items(), key=lambda x: x[1]["commits"], reverse=True)
    )
    return distribution


def get_session_diff() -> dict:
    """Get what changed in the current session (last few hours)."""
    # Staged + unstaged changes
    status = run_git(["status", "--porcelain"])
    changed_files = []
    for line in status.split("\n"):
        if line.strip():
            status_code = line[:2].strip()
            filepath = line[3:].strip()
            changed_files.append({"status": status_code, "path": filepath})

    # Recent commits (today)
    today = datetime.now().strftime("%Y-%m-%d")
    today_commits = get_git_log(days=1)

    # Projects touched today
    projects_touched = set()
    for commit in today_commits:
        files = run_git(["diff-tree", "--no-commit-id", "--name-only", "-r", commit["hash"]])
        for f in files.split("\n"):
            for name, rel_path in PROJECTS.items():
                if f.startswith(rel_path):
                    projects_touched.add(name)

    return {
        "uncommitted_changes": changed_files,
        "today_commits": today_commits,
        "projects_touched_today": list(projects_touched),
    }


def get_pending_decisions() -> list[dict]:
    """Check for open decisions in the decision log."""
    decisions_file = Path(__file__).resolve().parents[1] / "data" / "decisions.md"
    if not decisions_file.exists():
        return []

    content = decisions_file.read_text()
    pending = []
    current = {}

    for line in content.split("\n"):
        if line.startswith("## "):
            if current and current.get("status") == "aperta":
                pending.append(current)
            current = {"topic": line[3:].strip()}
        elif line.startswith("- **Stato**:"):
            current["status"] = line.split(":", 1)[1].strip()
        elif line.startswith("- **Decisione**:"):
            current["decision"] = line.split(":", 1)[1].strip()

    if current and current.get("status") == "aperta":
        pending.append(current)

    return pending


def mode_scan(days: int = 7) -> dict:
    """Scan mode: project status, freshness, pending items."""
    return {
        "mode": "scan",
        "timestamp": datetime.now().isoformat(),
        "project_freshness": get_project_freshness(),
        "focus_last_7_days": get_focus_distribution(days=days),
        "recent_files": get_recent_files(hours=48),
        "pending_decisions": get_pending_decisions(),
    }


def mode_wrap() -> dict:
    """Wrap mode: session diff, what was done, decisions to extract."""
    return {
        "mode": "wrap",
        "timestamp": datetime.now().isoformat(),
        "session_diff": get_session_diff(),
        "focus_today": get_focus_distribution(days=1),
        "project_freshness": get_project_freshness(),
    }


def mode_review(days: int = 7) -> dict:
    """Review mode: weekly synthesis, focus distribution, trends."""
    # Also read session logs from the past week
    sessions_dir = Path(__file__).resolve().parents[1] / "data" / "sessions"
    session_logs = []
    if sessions_dir.exists():
        cutoff = datetime.now() - timedelta(days=days)
        for f in sorted(sessions_dir.glob("*.md")):
            try:
                date_str = f.name[:10]
                file_date = datetime.strptime(date_str, "%Y-%m-%d")
                if file_date >= cutoff:
                    session_logs.append({
                        "file": f.name,
                        "date": date_str,
                        "size_bytes": f.stat().st_size,
                    })
            except ValueError:
                continue

    return {
        "mode": "review",
        "timestamp": datetime.now().isoformat(),
        "period_days": days,
        "focus_distribution": get_focus_distribution(days=days),
        "project_freshness": get_project_freshness(),
        "session_logs_this_week": session_logs,
        "pending_decisions": get_pending_decisions(),
        "total_commits": len(get_git_log(days=days)),
    }


def main():
    parser = argparse.ArgumentParser(description="Context Scanner for Secretary skill")
    parser.add_argument("--mode", choices=["scan", "wrap", "review"], required=True)
    parser.add_argument("--days", type=int, default=7, help="Lookback period in days")
    args = parser.parse_args()

    if args.mode == "scan":
        result = mode_scan(days=args.days)
    elif args.mode == "wrap":
        result = mode_wrap()
    elif args.mode == "review":
        result = mode_review(days=args.days)
    else:
        print(f"Unknown mode: {args.mode}", file=sys.stderr)
        sys.exit(1)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
