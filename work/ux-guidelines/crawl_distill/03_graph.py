"""03 — derive the knowledge graph from the corpus via graphify.

The graph is a DERIVED view (never hand-edited). This script renders the corpus to a
graph-friendly markdown (one node per rule, `related` links made explicit so graphify
captures rule-to-rule edges), then invokes graphify to build graph/graph.json + html.

  python3 03_graph.py

graphify CLI flags vary by version; if the subprocess call fails, the rendered
graph/corpus.md is ready — build manually with the graphify skill:  /graphify graph/corpus.md
"""
import json
import subprocess

from config import CORPUS, ROOT

GRAPH_DIR = ROOT / "graph"
MD = GRAPH_DIR / "corpus.md"


def render_md(rules):
    lines = ["# UX Principles Corpus\n"]
    for r in rules:
        lines.append(f"## {r['principle']} ({r['id']})\n")
        lines.append(f"{r['summary']}\n")
        lines.append(f"- Applies to: {', '.join(r['applies_to'])}")
        lines.append(f"- When: {r['when']}")
        lines.append(f"- Action: {r['action']}")
        if r.get("related"):
            lines.append(f"- Related principles: {', '.join(r['related'])}")
        lines.append(f"- Source: {r['source_url']}\n")
    return "\n".join(lines)


def main():
    if not CORPUS.exists():
        raise SystemExit(f"no {CORPUS} — run 02_corpus.py first")
    rules = json.loads(CORPUS.read_text(encoding="utf-8")).get("rules", [])
    GRAPH_DIR.mkdir(parents=True, exist_ok=True)
    MD.write_text(render_md(rules), encoding="utf-8")
    print(f"rendered {len(rules)} rules -> {MD}")

    try:
        subprocess.run(["graphify", str(MD), "-o", str(GRAPH_DIR)], check=True)
        print(f"graph built -> {GRAPH_DIR}")
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"graphify CLI call failed ({e}). MD is ready — build manually:\n"
              f"  /graphify {MD}")


if __name__ == "__main__":
    main()
