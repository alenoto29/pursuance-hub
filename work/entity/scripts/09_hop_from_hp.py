"""Step 09 — BFS hop_from_hp: shortest-path hops from HP via inlinks SF.

Input:  export/sf/2026-05-26/sf.db
Output: data/hop_from_hp_v3.json = {"<url>": int|null, ...}

HP seed: https://www.papernest.it/
BFS on follow=1 inlinks (all link_position: Nav/Header/Footer/Content).
URL unreachable from HP → null.
"""
import sqlite3
import json
from pathlib import Path
from collections import deque

DB_PATH = Path(__file__).parent.parent / "export/sf/2026-05-26/sf.db"
DATA_DIR = Path(__file__).parent.parent / "data"
HP = "https://www.papernest.it/"


def main():
    conn = sqlite3.connect(DB_PATH)

    # All papernest pages (status=200, is_papernest=1)
    papernest_urls: set[str] = {
        row[0] for row in conn.execute(
            "SELECT url FROM pages WHERE is_papernest=1 AND status_code=200"
        ).fetchall()
    }
    print(f"  {len(papernest_urls)} papernest pages loaded")

    # Build outlinks map: source -> set(target) for follow=1
    # inlinks row = (source links TO target)
    outlinks: dict[str, set] = {}
    rows = conn.execute(
        "SELECT DISTINCT source, target FROM inlinks WHERE follow=1"
    ).fetchall()
    for source, target in rows:
        if source not in outlinks:
            outlinks[source] = set()
        outlinks[source].add(target)
    conn.close()
    print(f"  outlinks map: {len(outlinks)} sources loaded")

    # BFS from HP
    hop_from_hp: dict[str, object] = {url: None for url in papernest_urls}
    if HP not in papernest_urls:
        print(f"  WARN: HP {HP!r} not in papernest pages — adding as hop=0")
    hop_from_hp[HP] = 0

    queue: deque = deque([(HP, 0)])
    visited: set = {HP}

    while queue:
        current, hop = queue.popleft()
        for target in outlinks.get(current, set()):
            if target in papernest_urls and target not in visited:
                visited.add(target)
                hop_from_hp[target] = hop + 1
                queue.append((target, hop + 1))

    # Stats
    total = len(hop_from_hp)
    reached = sum(1 for v in hop_from_hp.values() if v is not None)
    unreached = total - reached
    null_pct = 100 * unreached / total if total else 0
    print(f"  reached: {reached} · unreachable: {unreached} ({null_pct:.1f}%)")

    # Distribution by hop depth
    from collections import Counter
    dist = Counter(v for v in hop_from_hp.values() if v is not None)
    for h in sorted(dist):
        print(f"    hop={h}: {dist[h]} pages")

    # Acceptance checks
    assert hop_from_hp.get(HP) == 0, f"HP hop != 0: {hop_from_hp.get(HP)}"

    enel = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"
    assert hop_from_hp.get(enel) == 1, (
        f"enel hop != 1 (expected 1, got {hop_from_hp.get(enel)}). "
        "Check Header/Navigation link from HP."
    )

    blog = "https://www.papernest.it/blog/"
    blog_hop = hop_from_hp.get(blog)
    if blog_hop is not None:
        assert blog_hop <= 2, f"blog hop > 2: {blog_hop}"
        print(f"  blog hop_from_hp = {blog_hop}")
    else:
        print("  blog/ not in SF crawl (missing_root expected)")

    if null_pct >= 5:
        print(f"  WARN: null% = {null_pct:.1f}% (sanity threshold 5% — real data, not a bug)")
    else:
        print(f"  OK: null% = {null_pct:.1f}% < 5%")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = DATA_DIR / "hop_from_hp_v3.json"
    out.write_text(json.dumps(hop_from_hp, ensure_ascii=False, indent=2))
    print(f"  -> {out}  ({out.stat().st_size // 1024} KB)")
    print("OK")


if __name__ == "__main__":
    main()
