"""Step 10b — Cluster map v3 (crawl-based, full domain).

Changes vs original:
- hub_url: path-based via expected_hub_url(), not min(crawl_depth)+tiebreak
- missing_root: True if hub_url not in SF crawled pages
- hop_from_hp: loaded from hop_from_hp_v3.json (09_hop_from_hp.py output)
- linked_from_madre: cascading SF → CMS → null
- linked_from_madre_source: "sf" | "cms" | "none"
- depth_in_cluster: BFS from hub_url within cluster intra-edges
- cohesion_unlinked_pct, cohesion_null_pct per cluster
- intra_edges: follow=1 edges within cluster (for viz graph)

Input:  export/sf/2026-05-26/sf.db
        data/cluster_taxonomy_v3.json
        data/hop_from_hp_v3.json  (from 09_hop_from_hp.py)
        export/export nrj0 17-04.xlsx  (WP CMS export for fallback)
Output: data/{cluster}_map_v3.json  (per cluster)
"""
import sqlite3
import json
from pathlib import Path
from collections import defaultdict, deque
import sys

DB_PATH = Path(__file__).parent.parent / "export/sf/2026-05-26/sf.db"
TAXONOMY_PATH = Path(__file__).parent.parent / "data/cluster_taxonomy_v3.json"
DATA_DIR = Path(__file__).parent.parent / "data"
WP_EXPORT = Path(__file__).parent.parent / "export/export nrj0 17-04.xlsx"
HOP_PATH = DATA_DIR / "hop_from_hp_v3.json"
SNAPSHOT = "2026-05-26"
DEPTH_THRESHOLD = 5
BASE = "https://www.papernest.it/"

sys.path.insert(0, str(Path(__file__).parent))
from _sf_lib import canonicalize, is_papernest
from _lib import is_internal, normalize_url
from _v2_lib import parent_url as _parent_url

# V2: body_outlinks (HTML live fetch, per madre URL)
BODY_OUTLINKS_PATH = DATA_DIR / "body_outlinks_v2.json"
if BODY_OUTLINKS_PATH.exists():
    body_outlinks_v2: dict = json.loads(BODY_OUTLINKS_PATH.read_text())
    print(f"  loaded body_outlinks_v2: {len(body_outlinks_v2)} madre URLs")
else:
    body_outlinks_v2 = {}
    print("  WARN: body_outlinks_v2.json not found — run 09b_fetch_madre_html.py first")

LUCE_GAS_SUBS = {
    "bolletta", "business", "climatizzazione", "compara", "condominio",
    "contatore", "cucina-induzione", "distributori", "elettrodomestici",
    "fornitori-energia-elettrica", "gestori-luce-gas", "guida",
    "mercato-energetico", "operazioni", "riscaldamento", "trasloco",
}


# ── Helpers ──────────────────────────────────────────────────────────────────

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


def expected_hub_url(cluster_id: str) -> str:
    """Derive canonical hub URL from cluster id (path-based, not crawl_depth heuristic)."""
    if cluster_id == "_root":
        return "https://www.papernest.it/"
    if cluster_id == "luce-gas/_root":
        return "https://www.papernest.it/luce-gas/"
    if cluster_id.startswith("luce-gas/"):
        sub = cluster_id[len("luce-gas/"):]
        return f"https://www.papernest.it/luce-gas/{sub}/"
    return f"https://www.papernest.it/{cluster_id}/"


# ── Load data ─────────────────────────────────────────────────────────────────

taxonomy = json.loads(TAXONOMY_PATH.read_text())
cluster_ids = {c["id"] for c in taxonomy["clusters"]}

# hop_from_hp
if HOP_PATH.exists():
    hop_from_hp_map: dict = json.loads(HOP_PATH.read_text())
    print(f"  loaded hop_from_hp: {len(hop_from_hp_map)} entries")
else:
    hop_from_hp_map = {}
    print("  WARN: hop_from_hp_v3.json not found — run 09_hop_from_hp.py first")

conn = sqlite3.connect(DB_PATH)

pages_rows = conn.execute("""
    SELECT url, title, h1, crawl_depth, status_code, indexability,
           inlinks, outlinks, external_outlinks
    FROM pages
    WHERE is_papernest=1 AND status_code=200
""").fetchall()

papernest_urls = {row[0] for row in pages_rows}
url_to_cluster = {row[0]: get_cluster_id(row[0]) for row in pages_rows}

cluster_to_urls = defaultdict(set)
for url, cid in url_to_cluster.items():
    cluster_to_urls[cid].add(url)

# All internal inlinks (target in papernest, follow=1)
inlinks_rows = conn.execute("""
    SELECT source, target, follow
    FROM inlinks
    WHERE target IN ({})
""".format(",".join("?" * len(papernest_urls))),
    list(papernest_urls)
).fetchall()

# sf_outlinks_by_source: source → set(target), follow=1 only
sf_outlinks_by_source: dict = defaultdict(set)
for source, target, follow in inlinks_rows:
    if follow == 1:
        sf_outlinks_by_source[source].add(target)

# Group by target (for inlinks analysis)
inlinks_by_target = defaultdict(list)
for source, target, follow in inlinks_rows:
    inlinks_by_target[target].append((source, follow))

# Broken outlinks per source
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

pages_by_url = {row[0]: row for row in pages_rows}


# ── CMS outlinks (WP export fallback) ────────────────────────────────────────

def load_cms_outlinks(wp_path: Path, known_urls: set) -> dict:
    """Parse WP xlsx export → {canonical_permalink: set(canonical_linked_urls)}."""
    if not wp_path.exists():
        print(f"  WARN: WP export not found at {wp_path}")
        return {}
    try:
        import openpyxl
        from bs4 import BeautifulSoup
    except ImportError as e:
        print(f"  WARN: {e} — CMS outlinks unavailable")
        return {}

    wb = openpyxl.load_workbook(wp_path, read_only=True)
    ws = wb.active
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    try:
        content_idx = headers.index("Content")
        permalink_idx = headers.index("Permalink")
    except ValueError:
        print(f"  WARN: WP export missing Content/Permalink columns. Found: {headers}")
        wb.close()
        return {}

    result: dict = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        permalink = row[permalink_idx] if permalink_idx < len(row) else None
        content = row[content_idx] if content_idx < len(row) else None
        if not permalink or not content:
            continue
        canonical_perm = canonicalize(str(permalink).strip())
        if not is_papernest(canonical_perm):
            continue
        soup = BeautifulSoup(str(content), "lxml")
        linked: set = set()
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if not href or href.startswith("#"):
                continue
            if href.startswith("/"):
                href = "https://www.papernest.it" + href
            elif not href.startswith("http"):
                continue
            can = canonicalize(href)
            if is_papernest(can) and can in known_urls:
                linked.add(can)
        result[canonical_perm] = linked

    wb.close()
    print(f"  CMS outlinks: {len(result)} posts parsed")
    return result


print("  loading CMS outlinks from WP export...")
cms_outlinks = load_cms_outlinks(WP_EXPORT, papernest_urls)


# ── Cluster file builder ──────────────────────────────────────────────────────

def make_cluster_file(cluster_id: str, cluster_pages_urls: set) -> dict:
    hub_url = expected_hub_url(cluster_id)
    missing_root = hub_url not in papernest_urls

    # Determine madre link source once
    if not missing_root:
        madre_source_type = "sf"
    elif hub_url in cms_outlinks:
        madre_source_type = "cms"
    else:
        madre_source_type = "none"

    # Build intra-cluster outlinks (follow=1, both source+target in cluster)
    intra_outlinks: dict = defaultdict(set)
    intra_edges_set: set = set()
    for source, target, follow in inlinks_rows:
        if (follow == 1
                and source in cluster_pages_urls
                and target in cluster_pages_urls):
            intra_outlinks[source].add(target)
            intra_edges_set.add((source, target))

    # BFS depth_in_cluster from hub_url
    depth_in_cluster: dict = {url: None for url in cluster_pages_urls}
    if hub_url in cluster_pages_urls:
        depth_in_cluster[hub_url] = 0
        q: deque = deque([(hub_url, 0)])
        visited: set = {hub_url}
        while q:
            node, d = q.popleft()
            for tgt in intra_outlinks.get(node, set()):
                if tgt not in visited:
                    visited.add(tgt)
                    depth_in_cluster[tgt] = d + 1
                    q.append((tgt, d + 1))

    pages_data = []
    for url in sorted(cluster_pages_urls):
        row = pages_by_url[url]
        _, title, h1, crawl_depth, status_code, indexability, \
            total_inlinks, total_outlinks, ext_outlinks = row

        all_inlinks = inlinks_by_target[url]
        internal_inlinks = [(s, f) for s, f in all_inlinks if s in papernest_urls]
        same_cluster_inlinks = [(s, f) for s, f in internal_inlinks
                                if url_to_cluster.get(s) == cluster_id]
        inlinks_internal = len(internal_inlinks)
        inlinks_same_cluster = len(same_cluster_inlinks)
        inlinks_cross_cluster = inlinks_internal - inlinks_same_cluster
        follow_internal = sum(1 for _, f in internal_inlinks if f == 1)

        # linked_from_madre (cascading, legacy)
        if madre_source_type == "sf":
            linked_from_madre = url in sf_outlinks_by_source.get(hub_url, set())
            lm_source = "sf"
        elif madre_source_type == "cms":
            linked_from_madre = url in cms_outlinks.get(hub_url, set())
            lm_source = "cms"
        else:
            linked_from_madre = None
            lm_source = "none"

        # V2: parent_url (immediate parent path) + linked_from_parent (HTML live)
        page_parent_url = _parent_url(url)
        parent_bo = body_outlinks_v2.get(page_parent_url) if page_parent_url else None
        if parent_bo is None:
            linked_from_parent = None
        else:
            linked_from_parent = url in parent_bo

        pages_data.append({
            "url": url,
            "title": title or "",
            "h1": h1 or "",
            "crawl_depth": crawl_depth,
            "hop_from_hp": hop_from_hp_map.get(url),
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
            "linked_from_madre": linked_from_madre,
            "linked_from_madre_source": lm_source,
            "depth_in_cluster": depth_in_cluster.get(url),
            # V2 fields
            "parent_url": page_parent_url,
            "linked_from_parent": linked_from_parent,
        })

    # Cohesion stats (legacy — based on linked_from_madre / cluster hub_url)
    linked_pages = [p for p in pages_data if p["linked_from_madre"] is True]
    unlinked_pages = [p for p in pages_data if p["linked_from_madre"] is False]
    null_pages = [p for p in pages_data if p["linked_from_madre"] is None]
    denom = len(linked_pages) + len(unlinked_pages)
    cohesion_unlinked_pct = (
        round(100 * len(unlinked_pages) / denom, 1) if denom > 0 else None
    )
    cohesion_null_pct = (
        round(100 * len(null_pages) / len(pages_data), 1) if pages_data else None
    )

    # V2 cohesion stats (based on linked_from_parent / immediate parent URL / HTML live)
    v2_linked = [p for p in pages_data if p["linked_from_parent"] is True]
    v2_unlinked = [p for p in pages_data if p["linked_from_parent"] is False]
    v2_null = [p for p in pages_data if p["linked_from_parent"] is None]
    v2_denom = len(v2_linked) + len(v2_unlinked)
    cohesion_v2_unlinked_pct = (
        round(100 * len(v2_unlinked) / v2_denom, 1) if v2_denom > 0 else None
    )
    cohesion_v2_null_pct = (
        round(100 * len(v2_null) / len(pages_data), 1) if pages_data else None
    )

    orphan_count = sum(1 for p in pages_data if p["is_orphan"])
    depth_violation_count = sum(1 for p in pages_data if p["depth_violation"] is not None)
    broken_count = sum(broken_by_source.get(url, 0) for url in cluster_pages_urls)

    return {
        "snapshot": SNAPSHOT,
        "cluster": cluster_id,
        "source": "sf_crawl",
        "page_count": len(pages_data),
        "hub_url": hub_url,  # deprecated in v2; use parent_url per page
        "missing_root": missing_root,
        "cohesion_unlinked_pct": cohesion_unlinked_pct,
        "cohesion_null_pct": cohesion_null_pct,
        # V2 fields
        "cohesion_v2_unlinked_pct": cohesion_v2_unlinked_pct,
        "cohesion_v2_null_pct": cohesion_v2_null_pct,
        "intra_edges": [{"source": s, "target": t} for s, t in sorted(intra_edges_set)],
        "pages": pages_data,
        "issues": {
            "orphan_count": orphan_count,
            "depth_violation_count": depth_violation_count,
            "broken_outlinks_count": broken_count,
        },
    }


# ── Generate all cluster files ────────────────────────────────────────────────

DATA_DIR.mkdir(parents=True, exist_ok=True)
generated = []
missing_root_clusters = []

for cluster in taxonomy["clusters"]:
    cid = cluster["id"]
    safe_name = cid.replace("/", "__")
    out_path = DATA_DIR / f"{safe_name}_map_v3.json"
    cluster_urls = cluster_to_urls[cid]
    data = make_cluster_file(cid, cluster_urls)
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    generated.append((safe_name, data["page_count"]))
    if data["missing_root"]:
        missing_root_clusters.append(cid)

total_generated = sum(pc for _, pc in generated)
assert total_generated == taxonomy["total_pages"], (
    f"Mismatch: generated sum {total_generated} != taxonomy total {taxonomy['total_pages']}"
)

print(f"\nOK — {len(generated)} files, {total_generated} pages total")
print(f"  missing_root clusters ({len(missing_root_clusters)}): {missing_root_clusters[:10]}{'...' if len(missing_root_clusters) > 10 else ''}")

# Cohesion report: top 5 clusters with cohesion_unlinked_pct > 40%
high_unlinked = []
sf_count = cms_count = none_count = 0
for name, _ in generated:
    path = DATA_DIR / f"{name}_map_v3.json"
    d = json.loads(path.read_text())
    pct = d.get("cohesion_unlinked_pct")
    if pct is not None and pct > 40:
        high_unlinked.append((d["cluster"], pct))
    for p in d["pages"]:
        s = p.get("linked_from_madre_source", "none")
        if s == "sf": sf_count += 1
        elif s == "cms": cms_count += 1
        else: none_count += 1

high_unlinked.sort(key=lambda x: -x[1])
print(f"\n  Top clusters cohesion_unlinked_pct > 40%:")
for cid, pct in high_unlinked[:5]:
    print(f"    {cid}: {pct}%")

print(f"\n  linked_from_madre source breakdown:")
print(f"    sf:   {sf_count}")
print(f"    cms:  {cms_count}")
print(f"    none: {none_count}")

# Acceptance spot-checks
import json as _json
blog = _json.loads((DATA_DIR / "blog_map_v3.json").read_text())
assert blog["hub_url"] == "https://www.papernest.it/blog/", f"blog hub_url wrong: {blog['hub_url']}"
assert "missing_root" in blog, "blog missing_root field missing"
print(f"\n  blog hub_url = {blog['hub_url']} (missing_root={blog['missing_root']}) ✓")

contatore = _json.loads((DATA_DIR / "luce-gas__contatore_map_v3.json").read_text())
assert contatore["hub_url"] == "https://www.papernest.it/luce-gas/contatore/", \
    f"contatore hub_url wrong: {contatore['hub_url']}"
print(f"  contatore hub_url = {contatore['hub_url']} ✓")
