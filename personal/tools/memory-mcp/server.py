"""MCP Memory Search Server — read-only keyword search over Claude Code memories."""

import os
import re
from pathlib import Path

from fastmcp import FastMCP

def _default_memory_dir() -> Path:
    """Infer the Claude Code project memory folder for this repo."""
    repo_root = Path(__file__).resolve().parents[3]
    project_slug = re.sub(r"[^A-Za-z0-9_-]", "-", str(repo_root))
    return Path.home() / ".claude" / "projects" / project_slug / "memory"


MEMORY_DIR = Path(os.environ.get("MEMORY_DIR", _default_memory_dir()))

mcp = FastMCP("memory")

# --- helpers (pure, no side effects) ---

def _parse_frontmatter(text: str) -> dict[str, str]:
    """Extract YAML-like frontmatter fields without pyyaml."""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def _body(text: str) -> str:
    """Return everything after the frontmatter block."""
    m = re.match(r"^---\s*\n.*?\n---\s*\n?", text, re.DOTALL)
    return text[m.end():] if m else text


def _load_memories() -> list[dict]:
    """Load all memory files (excluding MEMORY.md) from MEMORY_DIR."""
    memories = []
    for path in sorted(MEMORY_DIR.glob("*.md")):
        if path.name == "MEMORY.md":
            continue
        try:
            raw = path.read_text(encoding="utf-8")
        except OSError:
            continue
        fm = _parse_frontmatter(raw)
        memories.append({
            "file": path.name,
            "name": fm.get("name", path.stem),
            "description": fm.get("description", ""),
            "type": fm.get("type", ""),
            "body": _body(raw),
        })
    return memories


def _tokenize(text: str) -> list[str]:
    """Split into lowercase tokens, drop short words."""
    return [t for t in re.split(r"\W+", text.lower()) if len(t) > 2]


def _score(memory: dict, tokens: list[str]) -> int:
    """Weighted keyword scoring: name x3, description x2, body x1."""
    name = memory["name"].lower()
    desc = memory["description"].lower()
    body = memory["body"].lower()
    score = 0
    for t in tokens:
        if t in name:
            score += 3
        if t in desc:
            score += 2
        if t in body:
            score += 1
    return score


# --- MCP tool ---

@mcp.tool()
def memory_search(query: str, max_results: int = 3) -> str:
    """Search Claude Code memories by keyword relevance.

    Args:
        query: Natural language search query (e.g. "outreach publishers" or "feedback testing").
        max_results: Maximum number of memories to return (default 3).

    Returns:
        Matching memories with full content, or a message if nothing matches.
    """
    memories = _load_memories()
    tokens = _tokenize(query)
    if not tokens:
        return "Query too short — provide at least one keyword."

    scored = [(s, m) for m in memories if (s := _score(m, tokens)) > 0]
    scored.sort(key=lambda x: -x[0])
    top = scored[:max_results]

    if not top:
        return "No matching memories found."

    parts = []
    for score, m in top:
        parts.append(
            f"## {m['name']} [{m['type']}] (score: {score})\n"
            f"_{m['description']}_\n\n"
            f"{m['body'].strip()}"
        )
    return "\n\n---\n\n".join(parts)


if __name__ == "__main__":
    mcp.run()
