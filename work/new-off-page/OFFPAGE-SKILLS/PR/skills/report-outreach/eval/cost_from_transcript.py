#!/usr/bin/env python3
"""cost_from_transcript.py — compute USD cost of a subagent run from its transcript.

When the orchestrator spawns a stage via the Agent tool, the tool result returns
`agentId: <id>`. Claude Code writes that subagent's full transcript (with per-message
token usage) to:
    ~/.claude/projects/<project>/<session>/subagents/agent-<id>.jsonl
This script locates that file by id, sums usage, and prices it via eval/prices.json.

Usage:
    python3 cost_from_transcript.py --agent-id <id> --model opus|sonnet|haiku [--json]
"""
import argparse
import glob
import json
import os
from pathlib import Path

EVAL = Path(__file__).resolve().parent
PRICES = json.loads((EVAL / "prices.json").read_text())["models"]


def find_transcript(agent_id: str) -> Path:
    base = Path.home() / ".claude" / "projects"
    hits = glob.glob(str(base / "**" / "subagents" / f"agent-{agent_id}.jsonl"), recursive=True)
    if not hits:
        raise SystemExit(f"transcript not found for agent {agent_id}")
    return Path(max(hits, key=os.path.getmtime))


def sum_usage(path: Path) -> dict:
    tot = {"input": 0, "output": 0, "cache_write_5m": 0, "cache_write_1h": 0,
           "cache_read": 0, "web_search": 0, "web_fetch": 0, "messages": 0}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        u = (r.get("message") or {}).get("usage")
        if not u:
            continue
        tot["messages"] += 1
        tot["input"] += u.get("input_tokens", 0) or 0
        tot["output"] += u.get("output_tokens", 0) or 0
        tot["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
        cc = u.get("cache_creation") or {}
        tot["cache_write_5m"] += cc.get("ephemeral_5m_input_tokens", 0) or 0
        tot["cache_write_1h"] += cc.get("ephemeral_1h_input_tokens", 0) or 0
        st = u.get("server_tool_use") or {}
        tot["web_search"] += st.get("web_search_requests", 0) or 0
        tot["web_fetch"] += st.get("web_fetch_requests", 0) or 0
    return tot


def cost_usd(tot: dict, model: str) -> float:
    p = PRICES[model]
    return round(
        (tot["input"] * p["input"]
         + tot["output"] * p["output"]
         + tot["cache_write_5m"] * p["cache_write_5m"]
         + tot["cache_write_1h"] * p["cache_write_1h"]
         + tot["cache_read"] * p["cache_read"]) / 1_000_000,
        6,
    )


def compute(agent_id: str, model: str) -> dict:
    path = find_transcript(agent_id)
    tot = sum_usage(path)
    return {"agent_id": agent_id, "model": model, "model_id": PRICES[model]["model_id"],
            "tokens": tot, "cost_usd": cost_usd(tot, model), "transcript": str(path)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent-id", required=True)
    ap.add_argument("--model", required=True, choices=list(PRICES))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    out = compute(args.agent_id, args.model)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        t = out["tokens"]
        print(f"{args.model} agent={args.agent_id} cost=${out['cost_usd']:.4f} "
              f"in={t['input']} out={t['output']} cache_r={t['cache_read']} "
              f"cache_w={t['cache_write_5m']+t['cache_write_1h']} "
              f"web_search={t['web_search']} web_fetch={t['web_fetch']} msgs={t['messages']}")


if __name__ == "__main__":
    main()
