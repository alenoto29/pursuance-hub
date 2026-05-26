import sqlite3
import json
from pathlib import Path
from collections import defaultdict

DB_PATH = Path(__file__).parent.parent / "export/sf/2026-05-26/sf.db"
TAXONOMY_PATH = Path(__file__).parent.parent / "data/cluster_taxonomy_v3.json"
DATA_DIR = Path(__file__).parent.parent / "data"
SNAPSHOT = "2026-05-26"
DEPTH_THRESHOLD = 5
BASE = "https://www.papernest.it/"

LUCE_GAS_SUBS = {
    "bolletta", "business", "climatizzazione", "compara", "condominio",
    "contatore", "cucina-induzione", "distributori", "elettrodomestici",
    "fornitori-energia-elettrica", "gestori-luce-gas", "guida",
    "mercato-energetico", "operazioni", "riscaldamento", "trasloco",
}


def get_cluster_id(url):
    path = url[len(BASE):].rstrip("/")
    if not path:
        return "_root"
    parts = path.split("/")
    top = parts[0]
    if top == "luce-gas":
        sub = parts[1] if len(parts) >= 2 else None
        if sub and sub in LUCE_GAS_SUBS:
            return f"luce-gas/{sub}"
        return "luce-gas/_root"
    return top


taxonomy = json.loads(TAXONOMY_PATH.read_text())
cluster_ids = {c["id"] for c in taxonomy["clusters"]}

conn = sqlite3.connect(DB_PATH)

# Load all papernest pages
pages_rows = conn.execute("""
    SELECT url, title, h1, crawl_depth, status_code, indexability,
           inlinks, outlinks, external_outlinks
    FROM pages
    WHERE is_papernest=1 AND status_code=200
""").fetchall()

papernest_urls = {row[0] for row in pages_rows}
url_to_cluster = {row[0]: get_cluster_id(row[0]) for row in pages_rows}

# Pre-build cluster -> set of URLs
cluster_to_urls = defaultdict(set)
for url, cid in url_to_cluster.items():
    cluster_to_urls[cid].add(url)

# Load all internal inlinks where target is papernest
inlinks_rows = conn.execute("""
    SELECT source, target, follow
    FROM inlinks
    WHERE target IN ({})
""".format(",".join("?" * len(papernest_urls))),
    list(papernest_urls)
).fetchall()

# Group by target
inlinks_by_target = defaultdict(list)  # target -> [(source, follow)]
for source, target, follow in inlinks_rows:
    inlinks_by_target[target].append((source, follow))

# Load broken outlinks per source (status >= 400)
broken_rows = conn.execute("""
    SELECT source, COUNT(*) as cnt
    FROM outlinks
    WHERE source IN ({}) AND status_code >= 400
    GROUP BY source
""".format(",".join("?" * len(papernest_urls))),
    list(papernest_urls)
).fetchall()
broken_by_source = {row[0]: row[1] for row in broken_rows}

conn.close()

# Index pages by URL for fast lookup
pages_by_url = {row[0]: row for row in pages_rows}


def make_cluster_file(cluster_id, cluster_pages_urls):
    pages_data = []
    for url in sorted(cluster_pages_urls):
        row = pages_by_url[url]
        _, title, h1, crawl_depth, status_code, indexability, \
            total_inlinks, total_outlinks, ext_outlinks = row

        # Inlink breakdown
        all_inlinks = inlinks_by_target[url]
        internal_inlinks = [(s, f) for s, f in all_inlinks if s in papernest_urls]
        same_cluster_inlinks = [(s, f) for s, f in internal_inlinks
                                if url_to_cluster.get(s) == cluster_id]

        inlinks_internal = len(internal_inlinks)
        inlinks_same_cluster = len(same_cluster_inlinks)
        inlinks_cross_cluster = inlinks_internal - inlinks_same_cluster
        follow_internal = sum(1 for _, f in internal_inlinks if f == 1)

        pages_data.append({
            "url": url,
            "title": title or "",
            "h1": h1 or "",
            "crawl_depth": crawl_depth,
            "status_code": status_code,
            "indexable": indexability == "Indexable" if indexability else None,
            "inlinks_total": total_inlinks or 0,
            "inlinks_internal": inlinks_internal,
            "inlinks_same_cluster": inlinks_same_cluster,
            "inlinks_cross_cluster": inlinks_cross_cluster,
            "outlinks_total": total_outlinks or 0,
            "outlinks_internal": max(0, (total_outlinks or 0) - (ext_outlinks or 0)),
            "outlinks_external": ext_outlinks or 0,
            "is_orphan": follow_internal == 0,
            "depth_violation": crawl_depth if (crawl_depth or 0) > DEPTH_THRESHOLD else None,
        })

    # hub_url = min crawl_depth, tiebreak alphabetic
    hub_url = min(pages_data, key=lambda p: (p["crawl_depth"] or 999, p["url"]))["url"] if pages_data else None

    orphan_count = sum(1 for p in pages_data if p["is_orphan"])
    depth_violation_count = sum(1 for p in pages_data if p["depth_violation"] is not None)
    broken_count = sum(broken_by_source.get(url, 0) for url in cluster_pages_urls)

    return {
        "snapshot": SNAPSHOT,
        "cluster": cluster_id,
        "source": "sf_crawl",
        "page_count": len(pages_data),
        "hub_url": hub_url,
        "pages": pages_data,
        "issues": {
            "orphan_count": orphan_count,
            "depth_violation_count": depth_violation_count,
            "broken_outlinks_count": broken_count,
        },
    }


DATA_DIR.mkdir(parents=True, exist_ok=True)
generated = []
for cluster in taxonomy["clusters"]:
    cid = cluster["id"]
    safe_name = cid.replace("/", "__")
    out_path = DATA_DIR / f"{safe_name}_map_v3.json"
    cluster_urls = cluster_to_urls[cid]
    data = make_cluster_file(cid, cluster_urls)
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    generated.append((safe_name, data["page_count"]))

total_generated = sum(pc for _, pc in generated)
assert total_generated == taxonomy["total_pages"], (
    f"Mismatch: generated sum {total_generated} != taxonomy total {taxonomy['total_pages']}"
)

print(f"OK — {len(generated)} files, {total_generated} pages total")
for name, count in sorted(generated):
    print(f"  {name}_map_v3.json  ({count} pages)")
