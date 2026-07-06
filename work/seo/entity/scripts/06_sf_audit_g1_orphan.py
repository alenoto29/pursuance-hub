"""
G1: Orphan + underlinked detection from SF crawl.

Usage: python3 scripts/06_sf_audit_g1_orphan.py
Reads: entity/export/sf/2026-05-26/sf.db
Writes: entity/data/sf/2026-05-26/g1_orphan.json
        entity/data/sf/2026-05-26/g1_orphan_report.md
"""
import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

SNAPSHOT = "2026-05-26"
REPO_ROOT = Path(__file__).resolve().parents[3]
ENTITY_ROOT = REPO_ROOT / "work/seo/entity"
DB_PATH = ENTITY_ROOT / "export/sf" / SNAPSHOT / "sf.db"
OUT_DIR = ENTITY_ROOT / "data/sf" / SNAPSHOT
OUT_JSON = OUT_DIR / "g1_orphan.json"
OUT_MD = OUT_DIR / "g1_orphan_report.md"

CLUSTER_RE = re.compile(r'https://www\.papernest\.it/luce-gas/([^/]+)/')


def get_cluster(url):
    m = CLUSTER_RE.match(url)
    return m.group(1) if m else "other"


def group_by_cluster(rows, url_key="url"):
    grouped = defaultdict(list)
    for r in rows:
        grouped[get_cluster(r[url_key])].append(r)
    return dict(sorted(grouped.items()))


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    orphans = cur.execute("""
        SELECT p.url, p.title, p.crawl_depth
        FROM pages p
        LEFT JOIN inlinks i ON i.target = p.url AND i.follow = 1
        WHERE p.is_papernest = 1 AND p.status_code = 200
        GROUP BY p.url
        HAVING COUNT(i.source) = 0
        ORDER BY p.crawl_depth DESC
    """).fetchall()

    underlinked = cur.execute("""
        SELECT p.url, p.title, COUNT(DISTINCT i.source) AS uniq_inlinks
        FROM pages p
        LEFT JOIN inlinks i ON i.target = p.url AND i.follow = 1
        WHERE p.is_papernest = 1 AND p.status_code = 200
        GROUP BY p.url
        HAVING uniq_inlinks BETWEEN 1 AND 3
        ORDER BY uniq_inlinks ASC, p.crawl_depth DESC
    """).fetchall()

    conn.close()

    orphan_list = [{"url": r["url"], "title": r["title"], "crawl_depth": r["crawl_depth"]} for r in orphans]
    underlinked_list = [{"url": r["url"], "title": r["title"], "unique_inlinks": r["uniq_inlinks"]} for r in underlinked]

    result = {
        "snapshot": SNAPSHOT,
        "orphan_count": len(orphan_list),
        "underlinked_count": len(underlinked_list),
        "orphans": orphan_list,
        "underlinked": underlinked_list,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build report
    lines = [
        f"# G1: Orphan Detection Report — {SNAPSHOT}",
        "",
        f"**Orphan severi** (0 inlink follow interni): {len(orphan_list)}",
        f"**Under-linked** (1–3 inlink follow interni): {len(underlinked_list)}",
        "",
    ]

    # Orphan section — top 50, grouped by cluster
    lines += ["## Orphan severi (top 50)", ""]
    top_orphans = orphan_list[:50]
    grouped = group_by_cluster(top_orphans)
    for cluster, rows in grouped.items():
        lines += [f"### cluster: `{cluster}` ({len(rows)})", ""]
        lines += ["| URL | Title | Crawl depth |", "|---|---|---|"]
        for r in rows:
            title = (r["title"] or "").replace("|", "\\|")
            lines.append(f"| `{r['url']}` | {title} | {r['crawl_depth']} |")
        lines.append("")

    if len(orphan_list) > 50:
        lines += [f"_... e altri {len(orphan_list) - 50} orphan non mostrati._", ""]

    # Underlinked section — top 50, grouped by cluster
    lines += ["## Under-linked (top 50)", ""]
    top_under = underlinked_list[:50]
    grouped2 = group_by_cluster(top_under)
    for cluster, rows in grouped2.items():
        lines += [f"### cluster: `{cluster}` ({len(rows)})", ""]
        lines += ["| URL | Title | Inlink unici |", "|---|---|---|"]
        for r in rows:
            title = (r["title"] or "").replace("|", "\\|")
            lines.append(f"| `{r['url']}` | {title} | {r['unique_inlinks']} |")
        lines.append("")

    if len(underlinked_list) > 50:
        lines += [f"_... e altri {len(underlinked_list) - 50} under-linked non mostrati._", ""]

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    # Acceptance
    assert len(orphan_list) == result["orphan_count"]
    assert len(underlinked_list) == result["underlinked_count"]

    print(f"Orphans: {result['orphan_count']}")
    print(f"Underlinked: {result['underlinked_count']}")
    print(f"JSON: {OUT_JSON}")
    print(f"MD:   {OUT_MD}")
    print("Acceptance passed.")


if __name__ == "__main__":
    main()
