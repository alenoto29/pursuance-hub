"""03 — render the corpus into a graph-buildable markdown.

The graph is a DERIVED view (never hand-edited). graphify has no non-LLM "build from
arbitrary doc" CLI (its `update`/`path`/`explain` operate on an existing graph; `update`
is AST-only for code). So the build itself is the graphify SKILL, run on the markdown
this script renders (one node per rule, `related` made explicit as edges).

  python3 03_graph.py            # renders graph/corpus.md
  then:  /graphify <abs path to graph/corpus.md>   (writes graphify-out/ -> move into graph/)
"""
import json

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
    print(f"rendered {len(rules)} rules -> {MD}\n"
          f"next: build the graph with the graphify skill ->  /graphify {MD}")


if __name__ == "__main__":
    main()
