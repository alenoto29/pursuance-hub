"""Step 12 — Overview v3 (crawl-based, full domain).

Aggrega per cluster e totali (v3 schema):
- page_count, orphan_count, depth_violation_count
- avg_inlinks_internal, avg_outlinks_internal
- cohesion_unlinked_pct (from cluster map files)
- Cross-cluster authority flow matrix (N×N da sf.db inlinks)
- Top 50 pagine più linkate del dominio (inlinks_internal desc)
- Top 50 pagine orfane del dominio (hop_from_hp desc, null=∞)
  — hop_from_hp = primary metric; crawl_depth kept as raw_sf_depth for audit

Input:  data/{cluster}_map_v3.json (tutti, include hop_from_hp per page),
        data/cluster_taxonomy_v3.json,
        data/knowledge_graph_v3.json,
        export/sf/2026-05-26/sf.db (per flow matrix)
Output: data/overview_v3.json,
        reports/overview_v3.md
"""
import json
import sqlite3
import pathlib
import datetime
from collections import defaultdict

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"
DB_PATH = ENTITY_DIR / "export/sf/2026-05-26/sf.db"
SNAPSHOT = "2026-05-26"


def load_maps(taxonomy):
    maps = {}
    missing = []
    for c in taxonomy["clusters"]:
        cid = c["id"]
        safe = cid.replace("/", "__")
        path = DATA_DIR / f"{safe}_map_v3.json"
        if not path.exists():
            missing.append(path.name)
            continue
        maps[cid] = json.loads(path.read_text(encoding="utf-8"))
    if missing:
        print(f"  WARN: {len(missing)} map files not found: {missing[:5]}")
    return maps


def build_flow_matrix(url_to_cluster):
    papernest_urls = list(url_to_cluster.keys())
    if not papernest_urls:
        return {}
    conn = sqlite3.connect(DB_PATH)
    # SQLite SQLITE_MAX_VARIABLE_NUMBER default 999; 817 URLs is safe
    rows = conn.execute(
        "SELECT source, target FROM inlinks WHERE target IN ({})".format(
            ",".join("?" * len(papernest_urls))
        ),
        papernest_urls,
    ).fetchall()
    conn.close()

    flow = defaultdict(lambda: defaultdict(int))
    for source, target in rows:
        src_c = url_to_cluster.get(source)
        tgt_c = url_to_cluster.get(target)
        if src_c and tgt_c and src_c != tgt_c:
            flow[src_c][tgt_c] += 1
    return {k: dict(v) for k, v in flow.items()}


def render_md(ov):
    lines = [
        "# Overview v3 Grafo-sito — papernest.it (crawl-based)",
        "",
        f"> Snapshot: {ov['snapshot']} · Run: {ov['run_date']} · "
        f"{ov['n_clusters']} cluster · {ov['total_pages']} pagine",
        "",
        "## Per Cluster",
        "",
        "| Cluster | Pagine | Orphan | Depth-viol | Avg In | Avg Out |",
        "|---|--:|--:|--:|--:|--:|",
    ]
    for c in ov["clusters"]:
        lines.append(
            f"| {c['id']} | {c['page_count']} | {c['orphan_count']} | "
            f"{c['depth_violation_count']} | {c['avg_inlinks_internal']} | "
            f"{c['avg_outlinks_internal']} |"
        )
    lines.append("")

    # Top cross-cluster flows
    flows = []
    for src, targets in ov["flow_matrix"].items():
        for tgt, cnt in targets.items():
            flows.append((src, tgt, cnt))
    flows.sort(key=lambda x: -x[2])
    lines += [
        "## Top 20 Cross-Cluster Authority Flows",
        "",
        "| From cluster | To cluster | Inlink count |",
        "|---|---|--:|",
    ]
    for src, tgt, cnt in flows[:20]:
        lines.append(f"| {src} | {tgt} | {cnt} |")
    lines.append("")

    # Top 50 most linked
    lines += [
        "## Top 50 Pagine Più Linkate",
        "",
        "| # | URL | Cluster | Inlinks interni |",
        "|--:|---|---|--:|",
    ]
    for i, p in enumerate(ov["top_linked_pages"], 1):
        lines.append(
            f"| {i} | {p['url']} | {p['cluster']} | {p['inlinks_internal']} |"
        )
    lines.append("")

    # Top 50 orphans
    lines += [
        "## Top 50 Pagine Orfane (hop_from_hp desc, null=∞)",
        "",
        "| # | URL | Cluster | Hop from HP | Crawl depth (raw) |",
        "|--:|---|---|--:|--:|",
    ]
    for i, p in enumerate(ov["top_orphan_pages"], 1):
        hop = p.get("hop_from_hp")
        hop_str = str(hop) if hop is not None else "∞"
        lines.append(
            f"| {i} | {p['url']} | {p['cluster']} | {hop_str} | {p.get('raw_sf_depth', p.get('crawl_depth'))} |"
        )
    lines.append("")

    return "\n".join(lines)


def main():
    print("Step 12 — overview v3")

    taxonomy = json.loads((DATA_DIR / "cluster_taxonomy_v3.json").read_text(encoding="utf-8"))
    maps = load_maps(taxonomy)
    if not maps:
        print("ERRORE: nessun map file trovato.", flush=True)
        raise SystemExit(1)

    # Build per-cluster stats + flat page list
    cluster_stats = {}
    all_pages = []
    url_to_cluster = {}

    for cid, cmap in maps.items():
        pages = cmap["pages"]
        n = len(pages)
        orphan_count = sum(1 for p in pages if p["is_orphan"])
        depth_viol_count = sum(1 for p in pages if p["depth_violation"] is not None)
        avg_in = round(sum(p["inlinks_internal"] for p in pages) / n, 2) if n else 0.0
        avg_out = round(sum(p["outlinks_internal"] for p in pages) / n, 2) if n else 0.0

        # V2: top unlinked pages (linked_from_parent=False), sorted by hop_from_hp desc
        unlinked_pages_v2 = sorted(
            [p for p in pages if p.get("linked_from_parent") is False],
            key=lambda x: -(x.get("hop_from_hp") or 0),
        )

        cluster_stats[cid] = {
            "id": cid,
            "page_count": n,
            "orphan_count": orphan_count,
            "depth_violation_count": depth_viol_count,
            "avg_inlinks_internal": avg_in,
            "avg_outlinks_internal": avg_out,
            "cohesion_unlinked_pct": cmap.get("cohesion_unlinked_pct"),
            # V2 fields
            "cohesion_v2_unlinked_pct": cmap.get("cohesion_v2_unlinked_pct"),
            "cohesion_v2_null_pct": cmap.get("cohesion_v2_null_pct"),
            "top_unlinked_v2": [
                {
                    "url": p["url"],
                    "hop_from_hp": p.get("hop_from_hp"),
                    "parent_url": p.get("parent_url"),
                }
                for p in unlinked_pages_v2[:10]
            ],
        }
        for p in pages:
            url_to_cluster[p["url"]] = cid
            all_pages.append({
                "url": p["url"],
                "cluster": cid,
                "title": p.get("title") or "",
                "inlinks_internal": p["inlinks_internal"],
                "raw_sf_depth": p["crawl_depth"],
                "crawl_depth": p["crawl_depth"],  # kept for backward compat
                "hop_from_hp": p.get("hop_from_hp"),
                "is_orphan": p["is_orphan"],
                # V2 fields
                "linked_from_parent": p.get("linked_from_parent"),
                "parent_url": p.get("parent_url"),
            })

    total_pages = sum(s["page_count"] for s in cluster_stats.values())
    total_orphans = sum(s["orphan_count"] for s in cluster_stats.values())
    total_depth_viols = sum(s["depth_violation_count"] for s in cluster_stats.values())

    # Acceptance check
    assert total_pages == taxonomy["total_pages"], (
        f"page count mismatch: computed {total_pages} vs taxonomy {taxonomy['total_pages']}"
    )

    # V2: filter to luce-gas/* scope for v2-specific stats
    luce_gas_pages = [
        p for p in all_pages
        if p["url"].startswith("https://www.papernest.it/luce-gas/")
        or p["url"] == "https://www.papernest.it/"
    ]
    luce_gas_cluster_ids = {
        cid for cid in cluster_stats
        if cid.startswith("luce-gas/") or cid == "luce-gas/_root"
    }
    luce_gas_clusters = {cid: cluster_stats[cid] for cid in luce_gas_cluster_ids}

    # Top 50 most linked (inlinks_internal desc) — full domain
    top_linked = sorted(all_pages, key=lambda x: -x["inlinks_internal"])[:50]

    # Top 50 orphans (hop_from_hp desc; null treated as ∞) — full domain
    top_orphans = sorted(
        [p for p in all_pages if p["is_orphan"]],
        key=lambda x: -(x["hop_from_hp"] if x["hop_from_hp"] is not None else 1000),
    )[:50]

    # Top 50 v2 unlinked (linked_from_parent=False, luce-gas scope, hop_from_hp desc)
    top_unlinked_v2 = sorted(
        [p for p in luce_gas_pages if p.get("linked_from_parent") is False],
        key=lambda x: -(x["hop_from_hp"] if x["hop_from_hp"] is not None else 1000),
    )[:50]

    # Cross-cluster flow matrix
    print(f"  building flow matrix from sf.db ({len(url_to_cluster)} URLs)...")
    flow_matrix = build_flow_matrix(url_to_cluster)
    total_flow_edges = sum(sum(v.values()) for v in flow_matrix.values())

    overview = {
        "snapshot": taxonomy["snapshot"],
        "run_date": datetime.date.today().isoformat(),
        "total_pages": total_pages,
        "n_clusters": len(cluster_stats),
        "clusters": sorted(cluster_stats.values(), key=lambda x: -x["page_count"]),
        "flow_matrix": flow_matrix,
        "top_linked_pages": top_linked,
        "top_orphan_pages": top_orphans,
        # V2 scope: luce-gas only
        "v2_scope": "luce-gas",
        "v2_luce_gas_page_count": len(luce_gas_pages),
        "v2_luce_gas_clusters": sorted(luce_gas_clusters.values(), key=lambda x: -x["page_count"]),
        "v2_top_unlinked_pages": top_unlinked_v2,
    }

    DATA_DIR.mkdir(exist_ok=True)
    REPORTS_DIR.mkdir(exist_ok=True)
    (DATA_DIR / "overview_v3.json").write_text(
        json.dumps(overview, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (REPORTS_DIR / "overview_v3.md").write_text(render_md(overview), encoding="utf-8")

    print(f"  {len(maps)} clusters · {total_pages} pagine")
    print(f"  orphans: {total_orphans} · depth-viol: {total_depth_viols}")
    print(f"  cross-cluster flow edges: {total_flow_edges}")
    print("  -> data/overview_v3.json, reports/overview_v3.md")


if __name__ == "__main__":
    main()
