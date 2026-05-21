#!/usr/bin/env python3
"""Extract Claude Code token usage deltas from local JSONL transcripts.

Use from a Claude Code terminal run:

  TRANSCRIPT=$(python3 page-checker/benchmark/tools/usage_delta.py latest --cwd "$PWD")
  RUN_START=$(python3 page-checker/benchmark/tools/usage_delta.py last-user --transcript "$TRANSCRIPT")
  MARK=$(python3 page-checker/benchmark/tools/usage_delta.py mark --transcript "$TRANSCRIPT")
  python3 page-checker/benchmark/tools/usage_delta.py delta --transcript "$TRANSCRIPT" --from-line "$MARK" --label step_1

Line ranges are 1-based and `--from-line` is exclusive.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
from pathlib import Path
from typing import Any


FIELDS = (
    "input_tokens",
    "output_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
)


def project_slug(cwd: str) -> str:
    path = Path(cwd).expanduser().resolve()
    return "-" + re.sub(r"[^A-Za-z0-9_-]", "-", str(path).strip("/"))


def latest_transcript(cwd: str) -> Path:
    base = Path.home() / ".claude" / "projects" / project_slug(cwd)
    paths = [Path(p) for p in glob.glob(str(base / "*.jsonl"))]
    if not paths:
        paths = [Path(p) for p in glob.glob(str(Path.home() / ".claude" / "projects" / "**" / "*.jsonl"), recursive=True)]
    if not paths:
        raise SystemExit("No Claude Code transcript found")
    return max(paths, key=lambda p: p.stat().st_mtime)


def line_count(path: Path) -> int:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            return sum(1 for _ in handle)
    except OSError:
        return 0


def iter_jsonl(path: Path):
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            for number, line in enumerate(handle, 1):
                try:
                    yield number, json.loads(line)
                except json.JSONDecodeError:
                    continue
    except OSError:
        return


def message_usage(obj: dict[str, Any]) -> dict[str, Any] | None:
    message = obj.get("message")
    if isinstance(message, dict) and isinstance(message.get("usage"), dict):
        return message["usage"]
    if isinstance(obj.get("usage"), dict):
        return obj["usage"]
    return None


def role_of(obj: dict[str, Any]) -> str | None:
    message = obj.get("message")
    if isinstance(message, dict) and isinstance(message.get("role"), str):
        return message["role"]
    value = obj.get("type")
    return value if isinstance(value, str) else None


def last_user_line(path: Path) -> int:
    last = 0
    for number, obj in iter_jsonl(path):
        if role_of(obj) == "user":
            last = number
    return last


def sum_usage(path: Path, from_line: int, to_line: int | None = None) -> dict[str, Any]:
    totals = {field: 0 for field in FIELDS}
    totals["web_search_requests"] = 0
    totals["web_fetch_requests"] = 0
    totals["assistant_messages"] = 0
    totals["lines_from_exclusive"] = from_line
    totals["lines_to_inclusive"] = to_line
    totals["usage_unavailable"] = not path.is_file()
    warnings: list[str] = []
    if not path.is_file():
        warnings.append(f"transcript_not_found:{path}")

    last_seen = 0
    for number, obj in iter_jsonl(path):
        last_seen = number
        if number <= from_line:
            continue
        if to_line is not None and number > to_line:
            continue

        usage = message_usage(obj)
        if not usage:
            continue

        if any(int(usage.get(field) or 0) for field in FIELDS):
            totals["assistant_messages"] += 1

        for field in FIELDS:
            totals[field] += int(usage.get(field) or 0)

        server_tools = usage.get("server_tool_use")
        if isinstance(server_tools, dict):
            totals["web_search_requests"] += int(server_tools.get("web_search_requests") or 0)
            totals["web_fetch_requests"] += int(server_tools.get("web_fetch_requests") or 0)

    if totals["lines_to_inclusive"] is None:
        totals["lines_to_inclusive"] = last_seen
    if last_seen == 0 and path.is_file():
        warnings.append("transcript_empty_or_unreadable")

    totals["total_billable_like_tokens"] = (
        totals["input_tokens"]
        + totals["output_tokens"]
        + totals["cache_read_input_tokens"]
        + totals["cache_creation_input_tokens"]
    )
    if warnings:
        totals["warnings"] = warnings
    return totals


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_latest = sub.add_parser("latest")
    p_latest.add_argument("--cwd", default=os.getcwd())

    p_mark = sub.add_parser("mark")
    p_mark.add_argument("--transcript", required=True)

    p_last_user = sub.add_parser("last-user")
    p_last_user.add_argument("--transcript", required=True)

    p_delta = sub.add_parser("delta")
    p_delta.add_argument("--transcript", required=True)
    p_delta.add_argument("--from-line", type=int, required=True)
    p_delta.add_argument("--to-line", type=int)
    p_delta.add_argument("--label", default="delta")
    p_delta.add_argument("--wall-time-seconds", type=float)
    p_delta.add_argument("--jsonl", help="Append result as JSONL")

    args = parser.parse_args()

    if args.cmd == "latest":
        print(latest_transcript(args.cwd))
        return 0

    transcript = Path(args.transcript).expanduser()

    if args.cmd == "mark":
        print(line_count(transcript))
        return 0

    if args.cmd == "last-user":
        print(last_user_line(transcript))
        return 0

    if args.cmd == "delta":
        result = sum_usage(transcript, args.from_line, args.to_line)
        result["label"] = args.label
        if args.wall_time_seconds is not None:
            result["wall_time_seconds"] = args.wall_time_seconds
        result["transcript"] = str(transcript)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        print(text)
        if args.jsonl:
            with Path(args.jsonl).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(result, ensure_ascii=False) + "\n")
        return 0

    raise AssertionError(args.cmd)


if __name__ == "__main__":
    raise SystemExit(main())
