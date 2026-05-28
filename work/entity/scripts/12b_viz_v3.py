"""Step 12b — Viz v3: Cytoscape dashboard (V2 rewrite).

Layout: L1 cluster nodes + L2 page nodes shown/hidden in-place
Views:  V1 Crawl reachability (gap-based + VIP cap)
        V2 Parent-child cohesion (linked_from_parent / HTML live)
Scope:  /luce-gas/* only (V2 spec Q13)
KG:     knowledge graph section at bottom (unchanged from prior viz)

Input:  data/overview_v3.json
        data/cluster_taxonomy_v3.json
        data/{cluster}_map_v3.json  (luce-gas/* only)
        data/knowledge_graph_v3.json
Output: viz/entity_graph_v3.html
"""
import json
import pathlib
import sys
from collections import defaultdict
from urllib.parse import urlparse

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"


# ─── Data builders ────────────────────────────────────────────────────────────

def url_path_depth(url: str) -> int:
    """Count non-empty path segments."""
    path = urlparse(url).path.rstrip("/")
    if not path:
        return 0
    return len(path.split("/")) - 1  # first split element is ''


def build_viz_data(taxonomy, body_outlinks: dict) -> dict:
    """Build Cytoscape nodes/edges for luce-gas viz."""
    luce_gas_ids = [
        c["id"] for c in taxonomy["clusters"]
        if c["id"].startswith("luce-gas/")
    ]

    nodes: list[dict] = []
    edges: list[dict] = []
    all_page_urls: set[str] = set()
    cluster_node_ids: set[str] = set()

    for cid in sorted(luce_gas_ids):
        safe = cid.replace("/", "__")
        cmap_path = DATA_DIR / f"{safe}_map_v3.json"
        if not cmap_path.exists():
            continue
        cmap = json.loads(cmap_path.read_text(encoding="utf-8"))

        label = cid.split("/")[-1]
        cluster_node_id = f"cluster_{safe}"
        cluster_node_ids.add(cluster_node_id)

        # L1 cluster node
        nodes.append({
            "data": {
                "id": cluster_node_id,
                "label": label,
                "type": "cluster",
                "cohesion_v2_unlinked_pct": cmap.get("cohesion_v2_unlinked_pct"),
                "cohesion_unlinked_pct": cmap.get("cohesion_unlinked_pct"),
                "page_count": cmap["page_count"],
            }
        })

        # L2 page nodes
        for page in cmap["pages"]:
            url = page["url"]
            all_page_urls.add(url)
            label_seg = url.rstrip("/").split("/")[-1]
            nodes.append({
                "data": {
                    "id": url,
                    "label": label_seg,
                    "type": "page",
                    "cluster_id": cluster_node_id,
                    "hop_from_hp": page.get("hop_from_hp"),
                    "url_path_depth": url_path_depth(url),
                    "linked_from_parent": page.get("linked_from_parent"),
                    "linked_from_madre": page.get("linked_from_madre"),
                    "parent_url": page.get("parent_url") or "",
                    "url": url,
                    "title": (page.get("title") or "").strip()[:60],
                    "inlinks_internal": page.get("inlinks_internal", 0),
                    "is_orphan": page.get("is_orphan", False),
                }
            })

    # Edges: ONLY direct parent→child (page.parent_url → page.url)
    # Spec: coppie (parent_url, page.url) dove body_outlinks[parent_url] contiene page.url
    # Max ~N_pages edges (1 per page max) — non tutti i body_outlinks
    bo_sets = {k: set(v) for k, v in body_outlinks.items()}  # pre-convert to sets
    for node_data in nodes:
        d = node_data["data"]
        if d["type"] != "page":
            continue
        pu = d.get("parent_url", "")
        url = d["url"]
        # Only add edge if parent is also a page in graph AND body_outlinks confirms link
        if pu and pu in all_page_urls and url in bo_sets.get(pu, set()):
            edges.append({"data": {"source": pu, "target": url}})

    return {
        "nodes": nodes,
        "edges": edges,
        "vip_caps": taxonomy.get("vip_caps", {}),
    }


def precompute_kg_graph(kg_path: pathlib.Path) -> dict:
    kg = json.loads(kg_path.read_text(encoding="utf-8"))
    url_to_ents: dict = defaultdict(set)
    for edge in kg["edges"]:
        url_to_ents[edge["source_url"]].add(edge["target_entity"])
    cooc: dict = defaultdict(int)
    for ents in url_to_ents.values():
        ents_s = sorted(ents)
        for i, a in enumerate(ents_s):
            for b in ents_s[i + 1:]:
                cooc[(a, b)] += 1
    edges = [{"source": a, "target": b, "weight": w}
             for (a, b), w in cooc.items() if w >= 3]
    edges.sort(key=lambda x: -x["weight"])
    edges = edges[:500]
    active = set()
    for e in edges:
        active.add(e["source"])
        active.add(e["target"])
    nodes = [n for n in kg["nodes"] if n["id"] in active]
    return {"nodes": nodes, "edges": edges}


# ─── HTML template ────────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>papernest · Entity Graph v3 (V2)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>
<style>
:root {
  --bg:      #07080b;
  --surf:    #0d0f15;
  --surf2:   #13151e;
  --surf3:   #191c28;
  --border:  #1e2132;
  --border2: #272a3a;
  --text:    #dde0f0;
  --muted:   #5a5f7a;
  --muted2:  #7c82a0;
  --accent:  #818cf8;
  --success: #00b67a;
  --warn:    #ffc940;
  --orange:  #ff7a59;
  --danger:  #ff2056;
  --gold:    #ffd700;
  --font:    'Syne', system-ui, sans-serif;
  --mono:    'JetBrains Mono', monospace;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; overflow: hidden; background: var(--bg); color: var(--text);
  font-family: var(--font); font-size: 13px; }
::-webkit-scrollbar { width: 5px; } ::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 3px; }

/* ── App shell */
#app { display: flex; flex-direction: column; height: 100vh; overflow: hidden; }

/* ── Topbar */
#topbar {
  flex-shrink: 0;
  display: flex; align-items: center; gap: 8px;
  height: 48px; padding: 0 16px;
  background: var(--surf); border-bottom: 1px solid var(--border);
}
#brand { font-size: 12px; font-weight: 700; letter-spacing: .05em; color: var(--accent);
  text-transform: uppercase; white-space: nowrap; margin-right: 4px; }
.sep { width: 1px; height: 20px; background: var(--border2); margin: 0 4px; }
.vtab {
  font-size: 10px; font-weight: 600; padding: 4px 12px; border-radius: 6px;
  border: 1px solid var(--border2); cursor: pointer; background: transparent;
  color: var(--muted2); font-family: var(--font); transition: all .12s;
}
.vtab:hover { background: var(--surf2); color: var(--text); }
.vtab.active { background: #1a1c2e; border-color: var(--accent); color: var(--warn); }
#meta { margin-left: auto; font-size: 10px; font-family: var(--mono); color: var(--muted); white-space: nowrap; }
#hint-bar { font-size: 10px; color: var(--muted); padding: 0 8px; white-space: nowrap; }

/* ── Main content row */
#content { flex: 1; min-height: 0; display: flex; overflow: hidden; }

/* ── Graph area */
#graph-area { flex: 1; min-width: 0; position: relative; }
#cy { width: 100%; height: 100%; background: var(--bg); }

/* ── Legend */
#legend {
  position: absolute; bottom: 16px; left: 16px; z-index: 10;
  background: var(--surf); border: 1px solid var(--border); border-radius: 8px;
  padding: 10px 12px; font-size: 10px; color: var(--muted2); min-width: 160px;
}
.leg-title { font-size: 9px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
  color: var(--muted); margin-bottom: 8px; }
.leg-row { display: flex; align-items: center; gap: 8px; margin-bottom: 5px; line-height: 1.3; }
.leg-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.leg-sq  { width: 10px; height: 10px; border-radius: 2px; flex-shrink: 0; }

/* ── Sidebar */
#sidebar {
  width: 220px; flex-shrink: 0;
  background: var(--surf); border-left: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
#sb-head {
  padding: 10px 12px 8px; font-size: 9px; font-weight: 700; letter-spacing: .1em;
  text-transform: uppercase; color: var(--muted); border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
#sb-body { flex: 1; overflow-y: auto; padding: 10px 12px; font-size: 11px; }
.sb-section { margin-bottom: 10px; }
.sb-label { font-size: 9px; font-weight: 700; color: var(--muted); text-transform: uppercase;
  letter-spacing: .08em; margin-bottom: 4px; }
.sb-val { color: var(--text); font-family: var(--mono); font-size: 10px; word-break: break-all; }
.sb-val a { color: var(--accent); text-decoration: none; }
.sb-val a:hover { text-decoration: underline; }
.badge { font-size: 9px; font-weight: 700; padding: 2px 6px; border-radius: 3px;
  white-space: nowrap; font-family: var(--mono); }
.badge-green  { background: #0d2e1f; color: var(--success); }
.badge-yellow { background: #2e220a; color: var(--warn); }
.badge-red    { background: #2e1015; color: var(--danger); }
.badge-grey   { background: var(--surf3); color: var(--muted2); }
.badge-gold   { background: #2e2000; color: var(--gold); }
.badge-orange { background: #2e1a06; color: var(--orange); }
#sb-empty { color: var(--muted); font-size: 11px; text-align: center; padding: 20px 0; }

#kg-canvas { flex: 1; min-width: 0; overflow: hidden; }
#kg-svg { width: 100%; height: 100%; }
#kg-panel {
  width: 200px; flex-shrink: 0; background: var(--surf);
  border-left: 1px solid var(--border); padding: 10px; overflow-y: auto; font-size: 11px;
  display: flex; flex-direction: column; gap: 8px;
}
.kg-label { font-size: 9px; font-weight: 700; letter-spacing: .1em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 4px; }
#kg-info-box { display: none; }
#kg-info-name { font-size: 12px; font-weight: 700; color: var(--accent); margin-bottom: 6px; }
.kg-row { color: var(--muted2); margin-bottom: 3px; font-size: 10px; }
.kg-row span { color: var(--text); }
.kg-anchor { font-size: 9px; font-family: var(--mono); margin-bottom: 2px; }

/* ── v3 dashboard shell */
#topbar { height: 52px; background: #0a0b0f; }
.metric-tabs, .main-tabs { display: flex; align-items: center; gap: 6px; }
.main-tab {
  border: 1px solid transparent; border-radius: 6px; background: transparent; color: var(--muted2);
  cursor: pointer; font-family: var(--font); font-size: 11px; font-weight: 700;
  letter-spacing: .02em; padding: 6px 11px;
}
.main-tab:hover { background: #12141b; color: var(--text); }
.main-tab.active { background: #131820; border-color: #2c7a6f; color: #8ff5d1; }
.vtab { padding: 5px 10px; }
#content { background: #07080b; }
#workspace { flex: 1; min-width: 0; position: relative; overflow: hidden; }
.workspace-view { display: none; width: 100%; height: 100%; overflow: hidden; }
.workspace-view.active { display: flex; }
#graph-view { position: relative; }
#graph-area { width: 100%; height: 100%; }
#cy { background:
  linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px),
  linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px),
  #07080b; background-size: 34px 34px; }
.layer-back, .open-table-btn {
  position: absolute; z-index: 12; border: 1px solid var(--border2); border-radius: 6px;
  background: rgba(13,15,21,.92); color: var(--text); cursor: pointer; font-family: var(--font);
  font-size: 10px; font-weight: 700; padding: 7px 10px;
}
.layer-back { left: 16px; top: 16px; display: none; }
.layer-back.active { display: block; }
.open-table-btn { left: 16px; top: 56px; color: #8ff5d1; }
.cluster-status {
  position: absolute; z-index: 11; left: 112px; top: 16px; max-width: 55%;
  background: rgba(13,15,21,.9); border: 1px solid var(--border); border-radius: 8px;
  padding: 8px 10px; color: var(--muted2); font-size: 10px; line-height: 1.35;
}
.cluster-status strong { color: var(--text); font-size: 12px; }
#legend { left: 16px; bottom: 16px; }
#sidebar { width: 318px; background: #0b0d10; }
.panel-block { border-bottom: 1px solid var(--border); padding: 12px; }
.panel-title {
  color: var(--muted); font-size: 9px; font-weight: 800; letter-spacing: .12em;
  margin-bottom: 10px; text-transform: uppercase;
}
.field { margin-bottom: 11px; }
.field label { color: var(--muted2); display: block; font-size: 10px; font-weight: 700; margin-bottom: 5px; }
.field input, .field select {
  width: 100%; border: 1px solid var(--border2); border-radius: 6px; background: #080a0d;
  color: var(--text); font-family: var(--mono); font-size: 10px; outline: none; padding: 8px 9px;
}
.filter-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.filter-pill {
  align-items: center; border: 1px solid var(--border2); border-radius: 6px; color: var(--muted2);
  cursor: pointer; display: flex; font-size: 10px; gap: 6px; min-height: 28px; padding: 5px 7px;
}
.filter-pill input { accent-color: #00b67a; margin: 0; }
.filter-dot { border-radius: 50%; display: inline-block; height: 8px; width: 8px; }
#filter-count { color: var(--muted); font-family: var(--mono); font-size: 10px; line-height: 1.5; }
#details-panel { flex: 1; min-height: 0; overflow-y: auto; }
#sb-head { padding: 12px; }
#sb-body { padding: 12px; }
.panel-action {
  width: 100%; border: 1px solid #2c7a6f; border-radius: 6px; background: #0d201c;
  color: #8ff5d1; cursor: pointer; font-family: var(--font); font-size: 10px;
  font-weight: 800; margin-top: 10px; padding: 8px 10px;
}
.panel-action.secondary {
  border-color: var(--border2); background: #11141a; color: var(--muted2);
}
.manual-note {
  color: #8ff5d1; display: block; font-family: var(--mono); font-size: 9px; margin-top: 5px;
}
#table-view { background: #08090c; flex-direction: column; }
.table-top {
  align-items: center; border-bottom: 1px solid var(--border); display: flex; gap: 12px;
  height: 58px; padding: 0 16px;
}
.table-title { color: var(--text); font-size: 13px; font-weight: 800; }
.table-title span { color: var(--muted2); display: block; font-family: var(--mono); font-size: 10px; font-weight: 400; margin-top: 2px; }
.table-select { margin-left: auto; max-width: 240px; }
.table-select {
  border: 1px solid var(--border2); border-radius: 6px; background: #080a0d;
  color: var(--text); font-family: var(--mono); font-size: 10px; outline: none; padding: 8px 9px;
}
.table-scroll { flex: 1; overflow: auto; }
#url-table { border-collapse: collapse; min-width: 1040px; width: 100%; }
#url-table th {
  background: #0e1015; border-bottom: 1px solid var(--border); color: var(--muted);
  font-size: 9px; letter-spacing: .08em; padding: 9px 10px; position: sticky;
  text-align: left; text-transform: uppercase; top: 0; z-index: 3;
}
#url-table td { border-bottom: 1px solid #161923; color: var(--muted2); font-family: var(--mono); font-size: 10px; padding: 8px 10px; vertical-align: top; }
#url-table tr:hover td { background: #0d1116; color: var(--text); }
.url-cell { color: var(--text); max-width: 360px; word-break: break-all; }
.parent-row td {
  background: #10151a !important; color: #8ff5d1 !important; font-family: var(--font) !important;
  font-size: 10px !important; font-weight: 800; letter-spacing: .05em; text-transform: uppercase;
}
#kg-view { background: #07080b; }
#kg-canvas { flex: 1; height: 100%; }
#kg-panel { width: 260px; }
.badge { display: inline-flex; align-items: center; gap: 4px; }
.badge a { color: inherit; text-decoration: none; }
</style>
</head>
<body>
<div id="app">

  <!-- Topbar -->
  <div id="topbar">
    <span id="brand">papernest · Entity v2</span>
    <div class="sep"></div>
    <div class="main-tabs">
      <button class="main-tab active" id="tab-graph" onclick="setTab('graph')">Clusters</button>
      <button class="main-tab" id="tab-table" onclick="setTab('table')">URL table</button>
      <button class="main-tab" id="tab-kg" onclick="setTab('kg')">Knowledge Graph</button>
    </div>
    <div class="sep"></div>
    <div class="metric-tabs">
      <button class="vtab active" id="btn-v1" onclick="setView('v1')">Crawl reachability</button>
      <button class="vtab" id="btn-v2" onclick="setView('v2')">Parent-child cohesion</button>
    </div>
    <span id="meta">luce-gas/<em id="meta-info">loading…</em></span>
  </div>

  <!-- Main content -->
  <div id="content">
    <div id="workspace">
      <section id="graph-view" class="workspace-view active">
        <div id="graph-area">
          <button class="layer-back" id="btn-back-overview" onclick="resetGraphLayer()">← Clusters</button>
          <button class="open-table-btn" onclick="openClusterTable()">URL table</button>
          <div class="cluster-status" id="cluster-status">
            <strong>Cluster overview</strong><br>
            <span id="cluster-status-text">15 cluster · 706 URL</span>
          </div>
          <div id="cy"></div>
          <div id="legend"></div>
        </div>
      </section>

      <section id="table-view" class="workspace-view">
        <div class="table-top">
          <div class="table-title">
            URL inventory
            <span id="table-summary">loading…</span>
          </div>
          <select class="field table-select" id="table-cluster-filter"></select>
        </div>
        <div class="table-scroll">
          <table id="url-table">
            <thead>
              <tr>
                <th>URL</th>
                <th>Cluster</th>
                <th>Parent URL</th>
                <th>Crawl</th>
                <th>Cohesion</th>
                <th>Hop</th>
                <th>Inlinks</th>
              </tr>
            </thead>
            <tbody id="url-tbody"></tbody>
          </table>
        </div>
      </section>

      <section id="kg-view" class="workspace-view">
        <div id="kg-canvas"><svg id="kg-svg"></svg></div>
        <div id="kg-panel">
          <div>
            <div class="kg-label">Legenda</div>
            <div class="kg-row"><span style="color:#818cf8">■</span> fornitore</div>
            <div class="kg-row"><span style="color:#34d399">■</span> concetto</div>
          </div>
          <div id="kg-info-box">
            <div id="kg-info-name"></div>
            <div class="kg-row">Tipo: <span id="ki-type">—</span></div>
            <div class="kg-row">Degree: <span id="ki-degree">—</span></div>
            <div>
              <div class="kg-label">Pagine</div>
              <div id="ki-anchors"></div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- Sidebar -->
    <div id="sidebar">
      <div class="panel-block">
        <div class="panel-title">Filters</div>
        <div class="field">
          <label for="url-search">URL search</label>
          <input id="url-search" type="search" placeholder="/luce-gas/fornitori…" autocomplete="off">
        </div>
        <div class="field">
          <label for="supplier-filter">Fornitori</label>
          <select id="supplier-filter"></select>
        </div>
        <div class="field">
          <label>Crawl reachability</label>
          <div class="filter-grid" id="crawl-filters"></div>
        </div>
        <div class="field">
          <label>Parent-child cohesion</label>
          <div class="filter-grid" id="cohesion-filters"></div>
        </div>
        <div id="filter-count">0 URL visible</div>
      </div>
      <div id="details-panel">
        <div id="sb-head">Selection</div>
        <div id="sb-body">
          <div id="sb-empty">No node selected</div>
          <div id="sb-content" style="display:none"></div>
        </div>
      </div>
    </div>

  </div>

</div><!-- #app -->

<script>
const VIZ_DATA = __VIZ_DATA_JSON__;
const KG_GRAPH = __KG_GRAPH_JSON__;

// ── State
const CLUSTERS = VIZ_DATA.nodes.map(n => n.data).filter(d => d.type === 'cluster');
const PAGES = VIZ_DATA.nodes.map(n => n.data).filter(d => d.type === 'page');
const CLUSTER_BY_ID = Object.fromEntries(CLUSTERS.map(d => [d.id, d]));
const PAGE_BY_URL = Object.fromEntries(PAGES.map(d => [d.url, d]));

let currentView = 'v1';
let currentTab = 'graph';
let selectedClusterId = null;
let cy = null;
let kgInitialized = false;
let overviewPositions = {};
let selectedPageUrl = null;

const LINK_OVERRIDE_STORAGE_KEY = 'papernest_entity_v3_link_overrides';
let linkOverrides = loadLinkOverrides();

const filters = {
  query: '',
  supplier: 'all',
  crawl: new Set(['ok', 'warn', 'danger', 'unreachable', 'hp']),
  cohesion: new Set(['linked', 'not-linked', 'unknown']),
};

const CRAWL_FILTERS = [
  ['ok', 'OK', '#00b67a'],
  ['warn', 'Gap +1', '#ffc940'],
  ['danger', 'Risk', '#ff2056'],
  ['unreachable', 'Null', '#555'],
  ['hp', 'HP', '#ffd700'],
];

const COHESION_FILTERS = [
  ['linked', 'Linked', '#00b67a'],
  ['not-linked', 'Missing', '#ff2056'],
  ['unknown', 'Null', '#555'],
];

function loadLinkOverrides() {
  try {
    return JSON.parse(localStorage.getItem(LINK_OVERRIDE_STORAGE_KEY) || '{}');
  } catch (err) {
    return {};
  }
}

function saveLinkOverrides() {
  try {
    localStorage.setItem(LINK_OVERRIDE_STORAGE_KEY, JSON.stringify(linkOverrides));
  } catch (err) {
    console.warn('Unable to persist link overrides', err);
  }
}

// ── Color logic
function colorNode(data) {
  if (currentView === 'v1') return colorCrawl(data);
  return colorCohesion(data);
}

function colorCrawl(d) {
  if (d.type === 'cluster') return '#262834';
  if (d.hop_from_hp === 0) return '#ffd700';  // gold: HP itself
  if (d.hop_from_hp == null) return '#555';
  const cap = VIZ_DATA.vip_caps[d.url];
  if (cap != null && d.hop_from_hp > cap) return '#ff2056';
  const gap = d.hop_from_hp - d.url_path_depth;
  if (gap <= 0) return '#00b67a';
  if (gap === 1) return '#ffc940';
  return '#ff2056';
}

function colorCohesion(d) {
  if (d.type === 'cluster') {
    const p = effectiveClusterUnlinkedPct(d.id);
    if (p == null) return '#555';
    if (p === 0) return '#00b67a';
    if (p <= 15) return '#ffc940';
    if (p <= 40) return '#ff7a59';
    return '#ff2056';
  }
  const linked = effectiveLinkedFromParent(d);
  if (linked === true) return '#00b67a';
  if (linked === false) return '#ff2056';
  return '#555';
}

function escapeHtml(value) {
  return String(value == null ? '' : value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function stripDomain(url) {
  return (url || '').replace('https://www.papernest.it', '') || '—';
}

function clusterLabel(clusterId) {
  return CLUSTER_BY_ID[clusterId]?.label || clusterId || '—';
}

function supplierSlug(d) {
  const parts = (new URL(d.url)).pathname.split('/').filter(Boolean);
  const idx = parts.indexOf('fornitori-energia-elettrica');
  if (idx >= 0 && parts[idx + 1]) return parts[idx + 1];
  return '';
}

function hasLinkOverride(d) {
  return d?.url && Object.prototype.hasOwnProperty.call(linkOverrides, d.url);
}

function effectiveLinkedFromParent(d) {
  if (hasLinkOverride(d)) return linkOverrides[d.url];
  return d.linked_from_parent;
}

function effectiveClusterUnlinkedPct(clusterId) {
  const pages = PAGES.filter(d => d.cluster_id === clusterId);
  const known = pages.filter(d => effectiveLinkedFromParent(d) != null);
  if (!known.length) return CLUSTER_BY_ID[clusterId]?.cohesion_v2_unlinked_pct ?? null;
  const unlinked = known.filter(d => effectiveLinkedFromParent(d) === false).length;
  return (unlinked / known.length) * 100;
}

function crawlStatus(d) {
  if (d.hop_from_hp === 0) return 'hp';
  if (d.hop_from_hp == null) return 'unreachable';
  const cap = VIZ_DATA.vip_caps[d.url];
  if (cap != null && d.hop_from_hp > cap) return 'danger';
  const gap = d.hop_from_hp - d.url_path_depth;
  if (gap <= 0) return 'ok';
  if (gap === 1) return 'warn';
  return 'danger';
}

function cohesionStatus(d) {
  const linked = effectiveLinkedFromParent(d);
  if (linked === true) return 'linked';
  if (linked === false) return 'not-linked';
  return 'unknown';
}

function statusLabel(kind, value) {
  const source = kind === 'crawl' ? CRAWL_FILTERS : COHESION_FILTERS;
  return source.find(([id]) => id === value)?.[1] || value;
}

function pageMatchesFilters(d) {
  const q = filters.query.trim().toLowerCase();
  const haystack = `${d.url || ''} ${d.title || ''} ${d.label || ''}`.toLowerCase();
  if (q && !haystack.includes(q)) return false;

  const supplier = supplierSlug(d);
  if (filters.supplier === 'supplier-pages' && !supplier) return false;
  if (filters.supplier === 'no-supplier' && supplier) return false;
  if (!['all', 'supplier-pages', 'no-supplier'].includes(filters.supplier) && supplier !== filters.supplier) return false;

  if (!filters.crawl.has(crawlStatus(d))) return false;
  if (!filters.cohesion.has(cohesionStatus(d))) return false;
  return true;
}

function filteredPages(scopeClusterId = null) {
  return PAGES
    .filter(d => !scopeClusterId || d.cluster_id === scopeClusterId)
    .filter(pageMatchesFilters);
}

function groupByParent(pages) {
  const groups = new Map();
  pages.forEach(page => {
    const key = page.parent_url || 'No parent URL';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(page);
  });
  return Array.from(groups.entries())
    .map(([parent, items]) => [parent, items.sort((a, b) => stripDomain(a.url).localeCompare(stripDomain(b.url)))])
    .sort((a, b) => b[1].length - a[1].length || stripDomain(a[0]).localeCompare(stripDomain(b[0])));
}

// ── Legend
const LEGEND_V1 = `
  <div class="leg-title">Crawl reachability</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ffd700"></span>HP (hop=0)</div>
  <div class="leg-row"><span class="leg-dot" style="background:#00b67a"></span>gap ≤ 0 (OK)</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ffc940"></span>gap = 1 (warn)</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ff2056"></span>gap ≥ 2 / VIP over-cap</div>
  <div class="leg-row"><span class="leg-dot" style="background:#555"></span>unreachable (null)</div>
`;
const LEGEND_V2 = `
  <div class="leg-title">Parent-child cohesion</div>
  <div class="leg-row"><span class="leg-dot" style="background:#00b67a"></span>Cluster 0% unlinked / page linked ✓</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ffc940"></span>Cluster 1–15% unlinked</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ff7a59"></span>Cluster 16–40% unlinked</div>
  <div class="leg-row"><span class="leg-dot" style="background:#ff2056"></span>Cluster &gt;40% unlinked / page not linked</div>
  <div class="leg-row"><span class="leg-dot" style="background:#555"></span>No data (null)</div>
`;

function updateLegend() {
  document.getElementById('legend').innerHTML = currentView === 'v1' ? LEGEND_V1 : LEGEND_V2;
}

// ── View toggle
function setView(v) {
  currentView = v;
  document.getElementById('btn-v1').classList.toggle('active', v === 'v1');
  document.getElementById('btn-v2').classList.toggle('active', v === 'v2');
  updateLegend();
  recolor();
  renderUrlTable();
}

function recolor() {
  if (!cy) return;
  cy.nodes().forEach(n => {
    const d = n.data();
    if (d.type === 'cluster' || d.type === 'page') {
      n.style('background-color', colorNode(d));
    }
  });
}

function setTab(tab) {
  currentTab = tab;
  document.querySelectorAll('.main-tab').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.workspace-view').forEach(view => view.classList.remove('active'));
  document.getElementById(`tab-${tab}`).classList.add('active');
  document.getElementById(`${tab}-view`).classList.add('active');

  if (tab === 'kg' && !kgInitialized) {
    setTimeout(initKG, 80);
  }
  if (tab === 'graph' && cy) {
    setTimeout(() => fitVisibleGraph(70), 40);
  }
  renderUrlTable();
}

function openClusterTable() {
  const select = document.getElementById('table-cluster-filter');
  if (select && selectedClusterId) select.value = selectedClusterId;
  setTab('table');
}

function badge(text, cls = 'badge-grey') {
  return `<span class="badge ${cls}">${escapeHtml(text)}</span>`;
}

function crawlBadge(d) {
  const status = crawlStatus(d);
  const cls = status === 'ok' ? 'badge-green'
    : status === 'warn' ? 'badge-yellow'
    : status === 'hp' ? 'badge-gold'
    : status === 'danger' ? 'badge-red'
    : 'badge-grey';
  return badge(statusLabel('crawl', status), cls);
}

function cohesionBadge(d) {
  const status = cohesionStatus(d);
  const cls = status === 'linked' ? 'badge-green'
    : status === 'not-linked' ? 'badge-red'
    : 'badge-grey';
  const label = hasLinkOverride(d) ? `${statusLabel('cohesion', status)} · manual` : statusLabel('cohesion', status);
  return badge(label, cls);
}

function linkOverrideControls(d) {
  const encodedUrl = encodeURIComponent(d.url);
  const linked = effectiveLinkedFromParent(d);
  const manual = hasLinkOverride(d);
  const markButton = linked === true
    ? ''
    : `<button class="panel-action" onclick="markPageLinked('${encodedUrl}')">Mark linked from parent</button>`;
  const resetButton = manual
    ? `<button class="panel-action secondary" onclick="clearPageLinkOverride('${encodedUrl}')">Reset crawl value</button>`
    : '';
  const note = manual
    ? '<span class="manual-note">Manual dashboard override saved locally.</span>'
    : '';
  return `${markButton}${resetButton}${note}`;
}

function refreshAfterLinkOverride(url) {
  const node = cy?.getElementById(url);
  if (node && node.length) {
    node.style('background-color', colorNode(node.data()));
  }
  recolor();
  applyGraphState();
  renderUrlTable();
  const page = PAGE_BY_URL[url];
  if (page) showSidebar(page);
}

function markPageLinked(encodedUrl) {
  const url = decodeURIComponent(encodedUrl);
  if (!PAGE_BY_URL[url]) return;
  linkOverrides[url] = true;
  saveLinkOverrides();
  refreshAfterLinkOverride(url);
}

function clearPageLinkOverride(encodedUrl) {
  const url = decodeURIComponent(encodedUrl);
  if (!PAGE_BY_URL[url]) return;
  delete linkOverrides[url];
  saveLinkOverrides();
  refreshAfterLinkOverride(url);
}

// ── Sidebar
function showSidebar(input) {
  const d = typeof input?.data === 'function' ? input.data() : input;
  selectedPageUrl = d.type === 'page' ? d.url : null;
  document.getElementById('sb-empty').style.display = 'none';
  const c = document.getElementById('sb-content');
  c.style.display = 'block';

  if (d.type === 'cluster') {
    const v2pct = effectiveClusterUnlinkedPct(d.id);
    const v1pct = d.cohesion_unlinked_pct;
    const manualCount = PAGES.filter(page => page.cluster_id === d.id && hasLinkOverride(page)).length;
    c.innerHTML = `
      <div class="sb-section">
        <div class="sb-label">Cluster</div>
        <div class="sb-val">${escapeHtml(d.label)}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Pages</div>
        <div class="sb-val">${d.page_count}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Cohesion V2 (linked_from_parent)</div>
        <div class="sb-val">${v2pct != null ? v2pct.toFixed(1) + '% unlinked' : '—'}${manualCount ? `<span class="manual-note">${manualCount} manual override${manualCount === 1 ? '' : 's'} applied</span>` : ''}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Cohesion V1 (linked_from_madre)</div>
        <div class="sb-val">${v1pct != null ? v1pct.toFixed(1) + '% unlinked' : '—'}</div>
      </div>
      <button class="panel-action" onclick="openClusterTable()">Open URL table</button>
    `;
  } else {
    const hop = d.hop_from_hp != null ? d.hop_from_hp : '—';
    const pathd = d.url_path_depth;
    c.innerHTML = `
      <div class="sb-section">
        <div class="sb-label">URL</div>
        <div class="sb-val"><a href="${escapeHtml(d.url)}" target="_blank">${escapeHtml(stripDomain(d.url))}</a></div>
      </div>
      ${d.title ? `<div class="sb-section"><div class="sb-label">Title</div><div class="sb-val">${escapeHtml(d.title)}</div></div>` : ''}
      <div class="sb-section">
        <div class="sb-label">Cluster</div>
        <div class="sb-val">${escapeHtml(clusterLabel(d.cluster_id))}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Parent URL</div>
        <div class="sb-val">${escapeHtml(d.parent_url ? stripDomain(d.parent_url) : '—')}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">linked_from_parent</div>
        <div class="sb-val">${cohesionBadge(d)}</div>
      </div>
      ${linkOverrideControls(d)}
      <div class="sb-section">
        <div class="sb-label">hop_from_hp</div>
        <div class="sb-val">${hop} (path depth ${pathd}) ${crawlBadge(d)}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Internal inlinks</div>
        <div class="sb-val">${d.inlinks_internal || 0}</div>
      </div>
    `;
  }
}

function renderFilterGroup(containerId, items, setName) {
  const el = document.getElementById(containerId);
  el.innerHTML = items.map(([id, label, color]) => `
    <label class="filter-pill">
      <input type="checkbox" data-filter-set="${setName}" value="${id}" checked>
      <span class="filter-dot" style="background:${color}"></span>
      ${escapeHtml(label)}
    </label>
  `).join('');
}

function initFilters() {
  renderFilterGroup('crawl-filters', CRAWL_FILTERS, 'crawl');
  renderFilterGroup('cohesion-filters', COHESION_FILTERS, 'cohesion');

  const supplierValues = Array.from(new Set(PAGES.map(supplierSlug).filter(Boolean))).sort();
  document.getElementById('supplier-filter').innerHTML = [
    ['all', 'All URLs'],
    ['supplier-pages', 'Only fornitori'],
    ['no-supplier', 'No fornitore'],
    ...supplierValues.map(s => [s, s]),
  ].map(([value, label]) => `<option value="${escapeHtml(value)}">${escapeHtml(label)}</option>`).join('');

  document.getElementById('table-cluster-filter').innerHTML = [
    ['all', 'All clusters'],
    ...CLUSTERS.map(c => [c.id, c.label]),
  ].map(([value, label]) => `<option value="${escapeHtml(value)}">${escapeHtml(label)}</option>`).join('');

  document.getElementById('url-search').addEventListener('input', syncFilters);
  document.getElementById('supplier-filter').addEventListener('change', syncFilters);
  document.getElementById('table-cluster-filter').addEventListener('change', () => {
    selectedClusterId = document.getElementById('table-cluster-filter').value;
    if (selectedClusterId === 'all') selectedClusterId = null;
    applyGraphState();
    renderUrlTable();
  });
  document.querySelectorAll('[data-filter-set]').forEach(input => input.addEventListener('change', syncFilters));
}

function syncFilters() {
  filters.query = document.getElementById('url-search').value || '';
  filters.supplier = document.getElementById('supplier-filter').value || 'all';
  filters.crawl = new Set(Array.from(document.querySelectorAll('[data-filter-set="crawl"]:checked')).map(i => i.value));
  filters.cohesion = new Set(Array.from(document.querySelectorAll('[data-filter-set="cohesion"]:checked')).map(i => i.value));
  applyGraphState();
  renderUrlTable();
}

function renderUrlTable() {
  const tbody = document.getElementById('url-tbody');
  if (!tbody) return;

  const tableScope = document.getElementById('table-cluster-filter')?.value || 'all';
  const scope = tableScope !== 'all' ? tableScope : null;
  const pages = filteredPages(scope);
  const totalInScope = PAGES.filter(d => !scope || d.cluster_id === scope).length;
  const summaryLabel = scope ? clusterLabel(scope) : 'all clusters';
  document.getElementById('table-summary').textContent = `${pages.length}/${totalInScope} URL · ${summaryLabel}`;
  document.getElementById('filter-count').textContent = `${pages.length} URL match current filters`;

  if (!pages.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="url-cell">No URL match current filters.</td></tr>`;
    return;
  }

  tbody.innerHTML = groupByParent(pages).map(([parent, items]) => `
    <tr class="parent-row"><td colspan="7">${escapeHtml(stripDomain(parent))} · ${items.length} URL</td></tr>
    ${items.map(d => `
      <tr onclick="selectPageFromTable('${encodeURIComponent(d.url)}')">
        <td class="url-cell"><a href="${escapeHtml(d.url)}" target="_blank" style="color:inherit;text-decoration:none">${escapeHtml(stripDomain(d.url))}</a></td>
        <td>${escapeHtml(clusterLabel(d.cluster_id))}</td>
        <td>${escapeHtml(stripDomain(d.parent_url))}</td>
        <td>${crawlBadge(d)}</td>
        <td>${cohesionBadge(d)}</td>
        <td>${d.hop_from_hp == null ? 'null' : d.hop_from_hp} / ${d.url_path_depth}</td>
        <td>${d.inlinks_internal || 0}</td>
      </tr>
    `).join('')}
  `).join('');
}

function selectPageFromTable(encodedUrl) {
  const url = decodeURIComponent(encodedUrl);
  const d = PAGE_BY_URL[url];
  if (!d) return;
  selectedClusterId = d.cluster_id;
  const select = document.getElementById('table-cluster-filter');
  if (select) select.value = selectedClusterId;
  showSidebar(d);
}

// ── Cytoscape init
function initCy() {
  const elements = [
    ...VIZ_DATA.nodes.map(n => ({ data: n.data })),
    ...VIZ_DATA.edges.map(e => ({ data: e.data })),
  ];

  const n_pages = VIZ_DATA.nodes.filter(n => n.data.type === 'page').length;
  const n_clusters = VIZ_DATA.nodes.filter(n => n.data.type === 'cluster').length;
  document.getElementById('meta-info').textContent = `${n_pages} pages · ${n_clusters} clusters`;

  cy = cytoscape({
    container: document.getElementById('cy'),
    elements,
    style: [
      {
        selector: 'node[type="cluster"]',
        style: {
          'label': 'data(label)',
          'background-color': '#262834',
          'border-width': 2,
          'border-color': '#3a3f5a',
          'color': '#dde0f0',
          'font-family': "'Syne', sans-serif",
          'font-size': 11,
          'text-valign': 'center',
          'text-halign': 'center',
          'text-wrap': 'wrap',
          'width': 80,
          'height': 80,
          'padding': 10,
          'shape': 'roundrectangle',
        }
      },
      {
        selector: 'node[type="page"]',
        style: {
          'label': 'data(label)',
          'background-color': '#555',
          'border-width': 1,
          'border-color': '#2a2d3e',
          'color': '#9ca3af',
          'font-family': "'JetBrains Mono', monospace",
          'font-size': 8,
          'text-valign': 'bottom',
          'text-margin-y': 3,
          'width': 18,
          'height': 18,
          'shape': 'ellipse',
          'display': 'none',
        }
      },
      {
        selector: 'node.mother-node',
        style: {
          'width': 26,
          'height': 26,
          'border-width': 3,
          'border-color': '#8ff5d1',
          'shape': 'roundrectangle',
        }
      },
      {
        selector: 'edge',
        style: {
          'width': 1,
          'line-color': '#272a3a',
          'opacity': 0.5,
          'curve-style': 'bezier',
          'target-arrow-shape': 'none',
          'display': 'none',
        }
      },
      {
        selector: ':selected',
        style: {
          'border-color': '#818cf8',
          'border-width': 3,
        }
      },
    ],
    layout: { name: 'preset' },
    wheelSensitivity: 0.3,
    minZoom: 0.05,
    maxZoom: 5,
  });

  cy.nodes('[type="page"]').style('display', 'none');
  cy.edges().style('display', 'none');

  const clusterNodes = cy.nodes('[type="cluster"]');
  clusterNodes.layout({
    name: 'grid',
    fit: true,
    padding: 80,
    avoidOverlap: true,
    avoidOverlapPadding: 60,
    rows: Math.ceil(Math.sqrt(n_clusters)),
  }).run();
  clusterNodes.forEach(n => { overviewPositions[n.id()] = {...n.position()}; });

  recolor();
  updateLegend();
  applyGraphState();

  cy.on('tap', 'node[type="cluster"]', function(evt) {
    const node = evt.target;
    enterClusterLayer(node.id());
    showSidebar(node);
  });

  cy.on('tap', 'node[type="page"]', function(evt) {
    showSidebar(evt.target);
  });

  cy.on('tap', function(evt) {
    if (evt.target === cy) {
      document.getElementById('sb-empty').style.display = 'block';
      document.getElementById('sb-content').style.display = 'none';
    }
  });
}

function pageCollectionForCluster(clusterId) {
  return cy.nodes('[type="page"]').filter(n => n.data('cluster_id') === clusterId);
}

function fitVisibleGraph(padding = 80) {
  if (!cy) return;
  const visible = cy.elements().filter(ele => ele.visible());
  if (visible.length) cy.fit(visible, padding);
}

function updateVisibleEdges() {
  cy.edges().forEach(edge => {
    const sourceVisible = edge.source().style('display') !== 'none';
    const targetVisible = edge.target().style('display') !== 'none';
    edge.style('display', sourceVisible && targetVisible ? 'element' : 'none');
  });
}

function positionClusterLayer(clusterId) {
  const clusterNode = cy.getElementById(clusterId);
  const allPages = pageCollectionForCluster(clusterId);
  const visiblePages = allPages.filter(n => pageMatchesFilters(n.data()));
  const visibleData = visiblePages.map(n => n.data());
  const groups = groupByParent(visibleData);
  const columnCount = Math.max(1, Math.min(4, Math.ceil(Math.sqrt(groups.length || 1))));
  const columnX = Array.from({ length: columnCount }, (_, i) => 130 + i * 265);
  const columnHeights = Array(columnCount).fill(0);

  cy.nodes().removeClass('mother-node');
  clusterNode.position({ x: -170, y: 0 });

  groups.forEach(([parentUrl, items]) => {
    const col = columnHeights.indexOf(Math.min(...columnHeights));
    const blockCols = items.length > 14 ? 3 : items.length > 6 ? 2 : 1;
    const rows = Math.ceil(items.length / blockCols);
    const blockHeight = Math.max(110, rows * 44 + 40);
    const originX = columnX[col];
    const originY = columnHeights[col];
    const parentInGroup = parentUrl && PAGE_BY_URL[parentUrl];

    items.forEach((page, idx) => {
      const node = cy.getElementById(page.url);
      const localCol = idx % blockCols;
      const localRow = Math.floor(idx / blockCols);
      const x = originX + (localCol - (blockCols - 1) / 2) * 76;
      const y = originY + localRow * 44;
      node.position({ x, y });
      if (parentInGroup && page.url === parentUrl) {
        node.addClass('mother-node');
      }
    });

    columnHeights[col] += blockHeight;
  });

  const maxHeight = Math.max(...columnHeights, 1);
  visiblePages.forEach(node => node.position({ x: node.position('x'), y: node.position('y') - maxHeight / 2 + 20 }));
}

function applyGraphState() {
  if (!cy) return;

  const backBtn = document.getElementById('btn-back-overview');
  const status = document.getElementById('cluster-status');

  cy.nodes('[type="page"]').style('display', 'none');
  cy.edges().style('display', 'none');
  cy.nodes().removeClass('mother-node');

  if (!selectedClusterId) {
    cy.nodes('[type="cluster"]').forEach(node => {
      node.style('display', 'element');
      if (overviewPositions[node.id()]) node.position(overviewPositions[node.id()]);
    });
    backBtn.classList.remove('active');
    status.innerHTML = `<strong>Cluster overview</strong><br><span id="cluster-status-text">${CLUSTERS.length} cluster · ${PAGES.length} URL</span>`;
    updateVisibleEdges();
    fitVisibleGraph(80);
    return;
  }

  const cluster = CLUSTER_BY_ID[selectedClusterId];
  const pages = pageCollectionForCluster(selectedClusterId);
  const visiblePages = pages.filter(n => pageMatchesFilters(n.data()));
  cy.nodes('[type="cluster"]').forEach(node => {
    node.style('display', node.id() === selectedClusterId ? 'element' : 'none');
  });
  pages.style('display', 'none');
  positionClusterLayer(selectedClusterId);
  visiblePages.style('display', 'element');
  backBtn.classList.add('active');
  status.innerHTML = `<strong>${escapeHtml(cluster.label)}</strong><br><span id="cluster-status-text">${visiblePages.length}/${pages.length} URL · grouped by parent_url</span>`;
  updateVisibleEdges();
  fitVisibleGraph(70);
}

function enterClusterLayer(clusterId) {
  selectedClusterId = clusterId;
  const select = document.getElementById('table-cluster-filter');
  if (select) select.value = clusterId;
  applyGraphState();
  renderUrlTable();
}

function resetGraphLayer() {
  selectedClusterId = null;
  const select = document.getElementById('table-cluster-filter');
  if (select) select.value = 'all';
  applyGraphState();
  renderUrlTable();
}

// ── KG (unchanged from prior viz)
function initKG() {
  kgInitialized = true;
  const wrap = document.getElementById('kg-canvas');
  const W = wrap.clientWidth || 600;
  const H = wrap.clientHeight || 520;

  const svg = d3.select('#kg-svg').attr('width', W).attr('height', H);
  svg.selectAll('*').remove();

  const nodes = KG_GRAPH.nodes.map(d => ({...d}));
  const links = KG_GRAPH.edges.map(d => ({...d}));

  const degree = {};
  links.forEach(e => {
    degree[e.source] = (degree[e.source] || 0) + 1;
    degree[e.target] = (degree[e.target] || 0) + 1;
  });
  nodes.forEach(n => { n.degree = degree[n.id] || 0; });

  const maxDeg = Math.max(1, ...nodes.map(n => n.degree));
  const maxW   = Math.max(1, ...links.map(e => e.weight));
  const nodeR  = n => Math.max(5, Math.min(20, 4 + Math.sqrt(n.degree / maxDeg) * 16));

  const g = svg.append('g');
  svg.call(d3.zoom().scaleExtent([0.1, 5]).on('zoom', e => g.attr('transform', e.transform)));

  const link = g.append('g').selectAll('line')
    .data(links).join('line')
    .attr('stroke', '#272a3a')
    .attr('stroke-width', d => Math.max(0.5, d.weight / maxW * 3))
    .attr('stroke-opacity', d => 0.15 + 0.5 * (d.weight / maxW));

  const node = g.append('g').selectAll('circle')
    .data(nodes).join('circle')
    .attr('r', nodeR)
    .attr('fill', d => d.type === 'fornitore' ? '#818cf8' : '#34d399')
    .attr('stroke', '#07080b').attr('stroke-width', 1.5).attr('cursor', 'pointer')
    .call(d3.drag()
      .on('start', (evt, d) => { if (!evt.active) sim.alphaTarget(0.3).restart(); d.fx=d.x; d.fy=d.y; })
      .on('drag',  (evt, d) => { d.fx=evt.x; d.fy=evt.y; })
      .on('end',   (evt, d) => { if (!evt.active) sim.alphaTarget(0); d.fx=null; d.fy=null; })
    );

  const label = g.append('g').selectAll('text')
    .data(nodes.filter(n => n.degree >= 4)).join('text')
    .text(d => d.id.replace(/-/g,' '))
    .attr('font-size', d => Math.max(7, Math.min(10, nodeR(d) * 0.65)) + 'px')
    .attr('font-family', "'JetBrains Mono', monospace")
    .attr('fill', '#9ca3af').attr('text-anchor', 'middle').attr('dy', '0.35em')
    .attr('pointer-events', 'none');

  node.on('click', (evt, d) => {
    document.getElementById('kg-info-box').style.display = 'block';
    document.getElementById('kg-info-name').textContent = d.id;
    document.getElementById('ki-type').textContent = d.type;
    document.getElementById('ki-degree').textContent = d.degree;
    const ul = document.getElementById('ki-anchors');
    ul.innerHTML = (d.anchor_pages || []).slice(0, 6).map(u =>
      `<div class="kg-anchor"><a href="${u}" target="_blank" style="color:#818cf8;text-decoration:none">${u.replace('https://www.papernest.it','')}</a></div>`
    ).join('');
  });

  const sim = d3.forceSimulation(nodes)
    .force('link', d3.forceLink(links).id(d => d.id)
      .distance(d => 40 + 50 / Math.sqrt(d.weight || 1)))
    .force('charge', d3.forceManyBody().strength(-120))
    .force('center', d3.forceCenter(W/2, H/2))
    .force('collide', d3.forceCollide().radius(d => nodeR(d) + 2))
    .on('tick', () => {
      link.attr('x1', d=>d.source.x).attr('y1', d=>d.source.y)
          .attr('x2', d=>d.target.x).attr('y2', d=>d.target.y);
      node.attr('cx', d=>d.x).attr('cy', d=>d.y);
      label.attr('x', d=>d.x).attr('y', d=>d.y);
    });
}

// ── Bootstrap
window.addEventListener('DOMContentLoaded', () => {
  initFilters();
  initCy();
  renderUrlTable();
});
</script>
</body>
</html>
"""


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("Step 12b — viz v3 (cluster/page nodes V2)")

    for p in [DATA_DIR / "cluster_taxonomy_v3.json", DATA_DIR / "knowledge_graph_v3.json"]:
        if not p.exists():
            print(f"ERRORE: {p.name} mancante", file=sys.stderr)
            raise SystemExit(1)

    taxonomy = json.loads((DATA_DIR / "cluster_taxonomy_v3.json").read_text(encoding="utf-8"))
    print(f"  loading luce-gas cluster maps...")

    # Load body_outlinks for edge building
    bo_path = DATA_DIR / "body_outlinks_v2.json"
    body_outlinks: dict = {}
    if bo_path.exists():
        body_outlinks = json.loads(bo_path.read_text(encoding="utf-8"))
        print(f"  body_outlinks_v2: {len(body_outlinks)} madre URLs")
    else:
        print("  WARN: body_outlinks_v2.json not found — edges will be empty")

    viz_data = build_viz_data(taxonomy, body_outlinks)
    n_nodes = len(viz_data["nodes"])
    n_edges = len(viz_data["edges"])
    n_clusters = sum(1 for n in viz_data["nodes"] if n["data"]["type"] == "cluster")
    n_pages = n_nodes - n_clusters
    print(f"  viz data: {n_clusters} clusters, {n_pages} pages, {n_edges} edges")

    assert "vip_caps" in taxonomy, "vip_caps missing from taxonomy"
    print(f"  VIP caps: {len(taxonomy['vip_caps'])} entries")

    print("  computing KG co-occurrence...")
    kg_graph = precompute_kg_graph(DATA_DIR / "knowledge_graph_v3.json")
    print(f"  KG: {len(kg_graph['nodes'])} entities, {len(kg_graph['edges'])} edges")

    def esc(d):
        return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")

    html = (HTML
            .replace("__VIZ_DATA_JSON__", esc(viz_data))
            .replace("__KG_GRAPH_JSON__", esc(kg_graph)))

    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "entity_graph_v3.html"
    out.write_text(html, encoding="utf-8")
    kb = out.stat().st_size // 1024
    print(f"  -> {out}  ({kb} KB)")
    print("OK")


if __name__ == "__main__":
    main()
