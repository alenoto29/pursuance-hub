"""04 — export built corpus + graph into the portable team-kit skill.

Makes the shared ppn-design-system skill self-contained so the teammate mirror
(teresa-monaco/papernest-seo-toolkit) carries its own data (design.md D8).

  python3 04_export.py
"""
import shutil

from config import CORPUS, ROOT

DEST = ROOT.parent / "team-kit" / "skills" / "ppn-design-system" / "data"
GRAPH_SRC = ROOT / "graph"


def main():
    if not CORPUS.exists():
        raise SystemExit(f"no {CORPUS} — run 02_corpus.py first")
    DEST.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CORPUS, DEST / CORPUS.name)
    print(f"copied {CORPUS.name} -> {DEST}")

    if GRAPH_SRC.exists():
        dest_graph = DEST / "graph"
        if dest_graph.exists():
            shutil.rmtree(dest_graph)
        shutil.copytree(GRAPH_SRC, dest_graph)
        print(f"copied graph/ -> {dest_graph}")
    else:
        print("no graph/ yet — run 03_graph.py to include it")


if __name__ == "__main__":
    main()
