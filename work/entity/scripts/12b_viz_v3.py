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

/* ── KG section */
#kg-section {
  height: 300px; flex-shrink: 0; overflow: hidden;
  border-top: 1px solid var(--border); display: flex; flex-direction: column;
}
#kg-summary {
  flex-shrink: 0; padding: 8px 16px;
  background: var(--surf2); border-bottom: 1px solid var(--border);
  font-size: 10px; font-weight: 700; color: var(--muted2);
  display: flex; align-items: center; gap: 8px; cursor: pointer;
}
#kg-summary:hover { color: var(--text); }
#kg-toggle { font-size: 10px; color: var(--muted); }
#kg-inner { flex: 1; display: flex; overflow: hidden; }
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
</style>
</head>
<body>
<div id="app">

  <!-- Topbar -->
  <div id="topbar">
    <span id="brand">papernest · Entity v2</span>
    <div class="sep"></div>
    <button class="vtab active" id="btn-v1" onclick="setView('v1')">Crawl reachability</button>
    <button class="vtab" id="btn-v2" onclick="setView('v2')">Parent-child cohesion</button>
    <div class="sep"></div>
    <span id="hint-bar">Click cluster to expand · Click node for details</span>
    <span id="meta">luce-gas/<em id="meta-info">loading…</em></span>
  </div>

  <!-- Main content -->
  <div id="content">

    <!-- Graph -->
    <div id="graph-area">
      <div id="cy"></div>
      <div id="legend"></div>
    </div>

    <!-- Sidebar -->
    <div id="sidebar">
      <div id="sb-head">Node details</div>
      <div id="sb-body">
        <div id="sb-empty">Select a node</div>
        <div id="sb-content" style="display:none"></div>
      </div>
    </div>

  </div>

  <!-- KG section -->
  <div id="kg-section">
    <div id="kg-summary" onclick="toggleKG()">
      <span>⬡ Knowledge Graph Entità</span>
      <span id="kg-toggle">▲ collapse</span>
    </div>
    <div id="kg-inner">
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
    </div>
  </div>

</div><!-- #app -->

<script>
const VIZ_DATA = __VIZ_DATA_JSON__;
const KG_GRAPH = __KG_GRAPH_JSON__;

// ── State
let currentView = 'v1';
let cy = null;
let kgInitialized = false;
let kgVisible = true;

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
    const p = d.cohesion_v2_unlinked_pct;
    if (p == null) return '#555';
    if (p === 0) return '#00b67a';
    if (p <= 15) return '#ffc940';
    if (p <= 40) return '#ff7a59';
    return '#ff2056';
  }
  if (d.linked_from_parent === true) return '#00b67a';
  if (d.linked_from_parent === false) return '#ff2056';
  return '#555';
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

// ── Sidebar
function showSidebar(node) {
  const d = node.data();
  document.getElementById('sb-empty').style.display = 'none';
  const c = document.getElementById('sb-content');
  c.style.display = 'block';

  if (d.type === 'cluster') {
    const v2pct = d.cohesion_v2_unlinked_pct;
    const v1pct = d.cohesion_unlinked_pct;
    c.innerHTML = `
      <div class="sb-section">
        <div class="sb-label">Cluster</div>
        <div class="sb-val">${d.label}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Pages</div>
        <div class="sb-val">${d.page_count}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Cohesion V2 (linked_from_parent)</div>
        <div class="sb-val">${v2pct != null ? v2pct.toFixed(1) + '% unlinked' : '—'}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Cohesion V1 (linked_from_madre)</div>
        <div class="sb-val">${v1pct != null ? v1pct.toFixed(1) + '% unlinked' : '—'}</div>
      </div>
    `;
  } else {
    const hop = d.hop_from_hp != null ? d.hop_from_hp : '—';
    const pathd = d.url_path_depth;
    const gap = d.hop_from_hp != null ? d.hop_from_hp - pathd : null;
    const lfp = d.linked_from_parent;
    const lfpBadge = lfp === true ? '<span class="badge badge-green">linked ✓</span>'
                   : lfp === false ? '<span class="badge badge-red">not linked ✗</span>'
                   : '<span class="badge badge-grey">null</span>';
    const vipCap = VIZ_DATA.vip_caps[d.url];
    const crawlBadge = (function() {
      if (d.hop_from_hp == null) return '<span class="badge badge-grey">unreachable</span>';
      if (d.hop_from_hp === 0) return '<span class="badge badge-gold">HP</span>';
      if (vipCap != null && d.hop_from_hp > vipCap) return '<span class="badge badge-red">VIP over-cap</span>';
      if (gap <= 0) return '<span class="badge badge-green">OK</span>';
      if (gap === 1) return '<span class="badge badge-yellow">+1 gap</span>';
      return '<span class="badge badge-red">+' + gap + ' gap</span>';
    })();
    c.innerHTML = `
      <div class="sb-section">
        <div class="sb-label">URL</div>
        <div class="sb-val"><a href="${d.url}" target="_blank">${d.url.replace('https://www.papernest.it','')}</a></div>
      </div>
      ${d.title ? `<div class="sb-section"><div class="sb-label">Title</div><div class="sb-val">${d.title}</div></div>` : ''}
      <div class="sb-section">
        <div class="sb-label">Parent URL</div>
        <div class="sb-val">${d.parent_url ? d.parent_url.replace('https://www.papernest.it','') : '—'}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">linked_from_parent</div>
        <div class="sb-val">${lfpBadge}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">hop_from_hp</div>
        <div class="sb-val">${hop} (path depth ${pathd}) ${crawlBadge}</div>
      </div>
      <div class="sb-section">
        <div class="sb-label">Internal inlinks</div>
        <div class="sb-val">${d.inlinks_internal || 0}</div>
      </div>
    `;
  }
}

// ── KG toggle
function toggleKG() {
  const inner = document.getElementById('kg-inner');
  const btn = document.getElementById('kg-toggle');
  kgVisible = !kgVisible;
  inner.style.display = kgVisible ? 'flex' : 'none';
  btn.textContent = kgVisible ? '▲ collapse' : '▼ expand';
  if (kgVisible && !kgInitialized) {
    setTimeout(initKG, 50);
  }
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

  // Apply initial colors
  recolor();
  updateLegend();

  const expandedClusters = new Set();
  const pageNodes = () => cy.nodes('[type="page"]');
  const pagesForCluster = clusterId => pageNodes().filter(n => n.data('cluster_id') === clusterId);

  function positionPagesAround(clusterNode, pages) {
    const center = clusterNode.position();
    const pageArray = pages.toArray();
    let placed = 0;
    let ring = 0;

    while (placed < pageArray.length) {
      const capacity = Math.min(pageArray.length - placed, 14 + ring * 8);
      const radius = 95 + ring * 38;
      const angleOffset = ring * 0.35;

      for (let j = 0; j < capacity; j++) {
        const page = pageArray[placed + j];
        const angle = angleOffset + (Math.PI * 2 * j) / capacity;
        page.position({
          x: center.x + Math.cos(angle) * radius,
          y: center.y + Math.sin(angle) * radius,
        });
      }

      placed += capacity;
      ring += 1;
    }
  }

  function updateVisibleEdges() {
    cy.edges().forEach(edge => {
      const sourceVisible = edge.source().style('display') !== 'none';
      const targetVisible = edge.target().style('display') !== 'none';
      edge.style('display', sourceVisible && targetVisible ? 'element' : 'none');
    });
  }

  function toggleCluster(clusterNode) {
    const clusterId = clusterNode.id();
    const pages = pagesForCluster(clusterId);

    if (expandedClusters.has(clusterId)) {
      pages.unselect();
      pages.style('display', 'none');
      expandedClusters.delete(clusterId);
    } else {
      positionPagesAround(clusterNode, pages);
      pages.style('display', 'element');
      expandedClusters.add(clusterId);
    }

    updateVisibleEdges();
  }

  // Click: cluster toggle page visibility
  cy.on('tap', 'node[type="cluster"]', function(evt) {
    const node = evt.target;
    toggleCluster(node);
    showSidebar(node);
  });

  // Click: page node → show details
  cy.on('tap', 'node[type="page"]', function(evt) {
    showSidebar(evt.target);
  });

  // Click background: clear sidebar
  cy.on('tap', function(evt) {
    if (evt.target === cy) {
      document.getElementById('sb-empty').style.display = 'block';
      document.getElementById('sb-content').style.display = 'none';
    }
  });
}

// ── KG (unchanged from prior viz)
function initKG() {
  kgInitialized = true;
  const wrap = document.getElementById('kg-canvas');
  const W = wrap.clientWidth || 600;
  const H = wrap.clientHeight || 240;

  const svg = d3.select('#kg-svg').attr('width', W).attr('height', H);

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
  initCy();
  initKG();  // init immediately (KG visible by default)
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
