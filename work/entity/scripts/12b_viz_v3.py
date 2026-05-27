"""Step 12b — Viz v3: 4-tab dashboard + dual-view (Crawl reachability / Cluster cohesion).

Tab 1 – Heatmap      : cross-cluster authority matrix
Tab 2 – Mappa Sito   : cytoscape cluster network (interlinking overview), colored by view
Tab 3 – Drill-down   : per-cluster page table (sortable + filterable) + concentric graph
Tab 4 – KG Entità    : D3 force co-occurrence entity graph

Views (topbar toggle):
  V1 Crawl reachability : gap-based color (hop_from_hp − url_path_depth) + VIP cap
  V2 Cluster cohesion   : cohesion_unlinked_pct per cluster; linked_from_madre per page

Input:  data/overview_v3.json
        data/cluster_taxonomy_v3.json    (includes vip_caps)
        data/{cluster}_map_v3.json (tutti, include hop_from_hp/linked_from_madre/intra_edges)
        data/knowledge_graph_v3.json
Output: viz/entity_graph_v3.html
"""
import json
import pathlib
import sys
from collections import defaultdict

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"

# ─── HTML template ────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>papernest · Entity Graph v3</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>
<style>
:root {
  --bg:       #07080b;
  --surf:     #0d0f15;
  --surf2:    #13151e;
  --surf3:    #191c28;
  --border:   #1e2132;
  --border2:  #272a3a;
  --text:     #dde0f0;
  --muted:    #5a5f7a;
  --muted2:   #7c82a0;
  --accent:   #818cf8;
  --accent2:  #6366f1;
  --success:  #34d399;
  --warn:     #fbbf24;
  --danger:   #f87171;
  --orange:   #fb923c;
  --font:     'Syne', system-ui, sans-serif;
  --mono:     'JetBrains Mono', monospace;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; overflow: hidden; background: var(--bg); color: var(--text);
  font-family: var(--font); font-size: 13px; }
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 3px; }

/* ── App shell ─────────────────────────────────────────── */
#app { display: flex; flex-direction: column; height: 100vh; }

/* ── Topbar ─────────────────────────────────────────────── */
#topbar {
  flex-shrink: 0;
  display: flex; align-items: center; gap: 6px;
  height: 48px; padding: 0 16px;
  background: var(--surf); border-bottom: 1px solid var(--border);
}
#brand {
  font-size: 12px; font-weight: 700; letter-spacing: .05em;
  color: var(--accent); text-transform: uppercase; white-space: nowrap; margin-right: 4px;
}
.tab {
  font-size: 11px; font-weight: 600; padding: 5px 12px; border-radius: 6px;
  border: 1px solid transparent; cursor: pointer; user-select: none; white-space: nowrap;
  color: var(--muted2); background: transparent; transition: all .15s;
}
.tab:hover { background: var(--surf2); color: var(--text); }
.tab.active { background: var(--surf3); border-color: var(--border2); color: var(--accent); }
.view-sep {
  width: 1px; height: 20px; background: var(--border2); margin: 0 6px; flex-shrink: 0;
}
.view-btn {
  font-size: 10px; font-weight: 600; padding: 4px 10px; border-radius: 6px;
  border: 1px solid var(--border2); cursor: pointer; user-select: none; white-space: nowrap;
  color: var(--muted2); background: transparent; transition: all .15s;
}
.view-btn:hover { background: var(--surf2); color: var(--text); }
.view-btn.active { background: #1a1c2e; border-color: var(--accent); color: var(--warn); }
#meta { margin-left: auto; font-size: 10px; font-family: var(--mono); color: var(--muted);
  white-space: nowrap; }

/* ── Content area ───────────────────────────────────────── */
#content { flex: 1; min-height: 0; position: relative; overflow: hidden; }
.pane { position: absolute; inset: 0; display: none; }
.pane.active { display: flex; }

/* ── Shared components ──────────────────────────────────── */
.sidebar {
  width: 200px; flex-shrink: 0;
  background: var(--surf); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.sidebar-head {
  flex-shrink: 0; padding: 12px 12px 8px;
  font-size: 9px; font-weight: 700; letter-spacing: .1em;
  text-transform: uppercase; color: var(--muted);
  border-bottom: 1px solid var(--border);
}
.sidebar-body { flex: 1; overflow-y: auto; padding: 6px; }

.cluster-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 6px 8px; border-radius: 5px; cursor: pointer;
  font-size: 11px; color: var(--text); transition: background .1s; gap: 4px;
}
.cluster-item:hover { background: var(--surf2); }
.cluster-item.active { background: var(--surf3); color: var(--accent); }
.cluster-item .cname { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cluster-badge {
  flex-shrink: 0; font-size: 9px; font-family: var(--mono);
  background: var(--surf2); color: var(--muted2);
  padding: 1px 5px; border-radius: 3px;
}
.cluster-item.active .cluster-badge { background: var(--surf3); color: var(--accent); }
.cluster-cohesion-dot {
  width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0;
}

.panel-main { flex: 1; min-width: 0; min-height: 0; overflow: hidden; display: flex; flex-direction: column; }

/* ── Tab 1: Heatmap ─────────────────────────────────────── */
#pane-heatmap { flex-direction: column; overflow: hidden; }
#heatmap-wrap { flex: 1; overflow: auto; padding: 20px 24px; }
.hm-head { margin-bottom: 14px; }
.hm-head h2 { font-size: 14px; font-weight: 700; color: var(--text); margin-bottom: 4px; }
.hm-head p  { font-size: 11px; color: var(--muted2); }
#hm-legend { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
#hm-legend-bar { width: 140px; height: 8px; border-radius: 4px;
  background: linear-gradient(to right, var(--surf2), var(--accent)); }
.hm-label { font-size: 10px; font-family: var(--mono); color: var(--muted2); }
table.hm { border-collapse: collapse; font-size: 10px; font-family: var(--mono); }
table.hm th {
  background: var(--surf); padding: 5px 8px; color: var(--muted2);
  white-space: nowrap; font-weight: 500; position: sticky; z-index: 2;
}
table.hm thead th { top: 0; z-index: 3; }
table.hm th.row-head {
  left: 0; z-index: 4; text-align: left; font-weight: 600;
  border-right: 1px solid var(--border);
}
table.hm td {
  padding: 4px 7px; text-align: right; min-width: 42px;
  border: 1px solid var(--border); cursor: default; transition: opacity .1s;
}
table.hm td.self { background: var(--surf)!important; color: var(--border2); }
table.hm td:not(.self):hover { outline: 1px solid var(--accent); opacity: 0.85; }

/* ── Tab 2: Mappa Sito ──────────────────────────────────── */
#pane-map { position: absolute; inset: 0; display: none; }
#pane-map.active { display: block; }
#map-cy { width: 100%; height: 100%; background: var(--bg); }
#map-tooltip {
  position: absolute; background: var(--surf); border: 1px solid var(--border2);
  border-radius: 6px; padding: 8px 10px; font-size: 11px; pointer-events: none;
  display: none; z-index: 10; max-width: 220px;
}
#map-tooltip .tt-title { font-weight: 700; color: var(--accent); margin-bottom: 4px; }
#map-tooltip .tt-row { color: var(--muted2); margin-bottom: 2px; }
#map-tooltip .tt-row span { color: var(--text); }
#map-legend {
  position: absolute; bottom: 16px; left: 16px; font-size: 10px;
  background: var(--surf); border: 1px solid var(--border); border-radius: 6px;
  padding: 8px 10px; color: var(--muted2); line-height: 1.8; min-width: 160px;
}
.map-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%;
  margin-right: 4px; vertical-align: middle; }
#map-hint {
  position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
  font-size: 10px; color: var(--muted); pointer-events: none;
}

/* ── Tab 3: Drill-down ──────────────────────────────────── */
#pane-drill { flex-direction: row; }
#drill-main { flex: 1; min-width: 0; display: flex; flex-direction: column; overflow: hidden; }
#drill-header {
  flex-shrink: 0; padding: 10px 16px; background: var(--surf);
  border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 8px;
  flex-wrap: wrap;
}
#drill-title { font-size: 13px; font-weight: 700; color: var(--accent); }
.drill-stat { font-size: 10px; font-family: var(--mono); color: var(--muted2);
  background: var(--surf2); padding: 2px 7px; border-radius: 3px; }
.drill-stat.warn { color: var(--warn); }
.drill-stat.danger { color: var(--danger); }
.badge-missing-root {
  font-size: 9px; font-weight: 700; padding: 2px 7px; border-radius: 3px;
  background: #3a0f0f; color: var(--danger); border: 1px solid #5a1515;
  font-family: var(--mono);
}
#drill-subtabs {
  flex-shrink: 0; display: flex; align-items: center; gap: 0;
  border-bottom: 1px solid var(--border); background: var(--surf);
}
.subtab {
  font-size: 10px; font-weight: 600; padding: 6px 14px; cursor: pointer;
  border: none; border-bottom: 2px solid transparent; background: transparent;
  color: var(--muted2); font-family: var(--font); transition: all .12s;
}
.subtab:hover { color: var(--text); }
.subtab.active { color: var(--accent); border-bottom-color: var(--accent); }
#drill-filters {
  flex-shrink: 0; display: flex; align-items: center; gap: 8px;
  padding: 8px 16px; border-bottom: 1px solid var(--border); background: var(--surf);
}
#drill-filters label { font-size: 10px; color: var(--muted2); }
.filt-btn {
  font-size: 10px; padding: 3px 9px; border-radius: 4px; cursor: pointer;
  border: 1px solid var(--border2); background: transparent; color: var(--muted2);
  font-family: var(--font); transition: all .12s;
}
.filt-btn:hover { background: var(--surf2); color: var(--text); }
.filt-btn.active { background: var(--surf3); border-color: var(--accent); color: var(--accent); }
#drill-search {
  margin-left: auto; font-size: 11px; padding: 3px 8px;
  background: var(--surf2); border: 1px solid var(--border2);
  border-radius: 4px; color: var(--text); font-family: var(--font);
  width: 180px;
}
#drill-search::placeholder { color: var(--muted); }
#drill-table-wrap { flex: 1; overflow-y: auto; overflow-x: auto; }
#drill-graph-wrap { flex: 1; min-height: 0; position: relative; display: none; }
#drill-cy { width: 100%; height: 100%; background: var(--bg); }
table.dtable {
  width: 100%; border-collapse: collapse; font-size: 11px;
}
table.dtable thead th {
  position: sticky; top: 0; background: var(--surf2); z-index: 2;
  padding: 8px 10px; text-align: left; font-weight: 600; color: var(--muted2);
  border-bottom: 1px solid var(--border); white-space: nowrap; cursor: pointer;
  user-select: none;
}
table.dtable thead th:hover { color: var(--text); }
table.dtable thead th.sort-asc::after { content: ' ↑'; color: var(--accent); }
table.dtable thead th.sort-desc::after { content: ' ↓'; color: var(--accent); }
table.dtable tbody tr { border-bottom: 1px solid var(--border); transition: background .08s; }
table.dtable tbody tr:hover { background: var(--surf2); cursor: pointer; }
table.dtable td { padding: 7px 10px; vertical-align: middle; }
.td-url {
  font-family: var(--mono); font-size: 10px; color: var(--muted2);
  max-width: 280px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.td-url a { color: var(--accent); text-decoration: none; }
.td-url a:hover { text-decoration: underline; }
.td-title { color: var(--text); max-width: 200px; overflow: hidden;
  text-overflow: ellipsis; white-space: nowrap; font-size: 11px; }
.td-num { font-family: var(--mono); font-size: 11px; text-align: right; color: var(--muted2); }
.td-num.hi { color: var(--accent); }
.td-num.mid { color: var(--text); }
.badge {
  font-size: 9px; font-weight: 700; padding: 2px 6px; border-radius: 3px;
  white-space: nowrap; font-family: var(--mono);
}
.badge-ok      { background: #0d2e1f; color: var(--success); }
.badge-orphan  { background: #2e1015; color: var(--danger); }
.badge-depth   { background: #2e220a; color: var(--warn); }
.badge-gold    { background: #2e2000; color: #fbbf24; }
.badge-green   { background: #0d2e1f; color: var(--success); }
.badge-yellow  { background: #2e220a; color: var(--warn); }
.badge-red     { background: #2e1015; color: var(--danger); }
.badge-grey    { background: var(--surf3); color: var(--muted2); }
.badge-orange  { background: #2e1a06; color: var(--orange); }
#drill-empty { padding: 40px; text-align: center; color: var(--muted); font-size: 12px; }

/* ── Tab 4: KG ──────────────────────────────────────────── */
#pane-kg { position: absolute; inset: 0; display: none; }
#pane-kg.active { display: flex; }
#kg-canvas { flex: 1; min-width: 0; overflow: hidden; }
#kg-svg { width: 100%; height: 100%; }
#kg-panel {
  width: 240px; flex-shrink: 0; background: var(--surf);
  border-left: 1px solid var(--border); padding: 14px 12px;
  overflow-y: auto; font-size: 11px; display: flex; flex-direction: column; gap: 12px;
}
.kg-section-label { font-size: 9px; font-weight: 700; letter-spacing: .1em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 6px; }
#kg-info-box { display: none; }
#kg-info-name { font-size: 13px; font-weight: 700; color: var(--accent); margin-bottom: 8px; }
.kg-info-row { color: var(--muted2); margin-bottom: 4px; }
.kg-info-row span { color: var(--text); }
.kg-anchors { margin-top: 6px; }
.kg-anchor-item { font-size: 9px; font-family: var(--mono); margin-bottom: 3px; }
.kg-anchor-item a { color: var(--accent); text-decoration: none; }
.kg-anchor-item a:hover { text-decoration: underline; }
#kg-legend { }
.kg-leg-row { display: flex; align-items: center; gap: 6px; margin-bottom: 5px;
  font-size: 10px; color: var(--muted2); }
.kg-leg-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
#kg-hint { color: var(--muted); font-size: 10px; line-height: 1.5; }
</style>
</head>
<body>
<div id="app">
  <div id="topbar">
    <span id="brand">Entity v3</span>
    <button class="tab active" data-tab="heatmap">Heatmap</button>
    <button class="tab" data-tab="map">Mappa Sito</button>
    <button class="tab" data-tab="drill">Drill-down</button>
    <button class="tab" data-tab="kg">KG Entità</button>
    <div class="view-sep"></div>
    <button class="view-btn active" data-view="crawl" title="V1: hop_from_hp gap-based">⊕ Crawl reach.</button>
    <button class="view-btn" data-view="cohesion" title="V2: cohesion madre→figlia">⊗ Cohesion</button>
    <span id="meta"></span>
  </div>
  <div id="content">

    <!-- Tab 1: Heatmap -->
    <div class="pane active" id="pane-heatmap">
      <div id="heatmap-wrap">
        <div class="hm-head">
          <h2>Cross-Cluster Authority Flow</h2>
          <p>Numero di inlink cross-cluster da → a. Solo cluster con ≥ 5 pagine.</p>
        </div>
        <div id="hm-legend">
          <div id="hm-legend-bar"></div>
          <span class="hm-label">0</span>
          <span class="hm-label">→</span>
          <span class="hm-label" id="hm-max"></span>
        </div>
        <div id="hm-table"></div>
      </div>
    </div>

    <!-- Tab 2: Mappa Sito -->
    <div class="pane" id="pane-map" style="position:absolute;inset:0;">
      <div id="map-cy"></div>
      <div id="map-tooltip"></div>
      <div id="map-legend"></div>
      <div id="map-hint">Scorri per zoom · trascina per spostare · clicca cluster → drill-down</div>
    </div>

    <!-- Tab 3: Drill-down -->
    <div class="pane" id="pane-drill">
      <div class="sidebar">
        <div class="sidebar-head">Cluster</div>
        <div class="sidebar-body" id="drill-cluster-list"></div>
      </div>
      <div id="drill-main">
        <div id="drill-header">
          <span id="drill-title">Seleziona un cluster</span>
        </div>
        <div id="drill-subtabs">
          <button class="subtab active" data-subtab="table">Tabella</button>
          <button class="subtab" data-subtab="graph">Grafo 360°</button>
        </div>
        <div id="drill-filters">
          <label>Filtro:</label>
          <button class="filt-btn active" data-filt="all">Tutti</button>
          <button class="filt-btn" data-filt="orphan">Orfane</button>
          <button class="filt-btn" data-filt="depth">Depth viol.</button>
          <input id="drill-search" type="text" placeholder="Cerca URL o titolo…">
        </div>
        <div id="drill-table-wrap">
          <div id="drill-empty">← Seleziona un cluster dalla sidebar</div>
        </div>
        <div id="drill-graph-wrap">
          <div id="drill-cy"></div>
        </div>
      </div>
    </div>

    <!-- Tab 4: KG Entità -->
    <div class="pane" id="pane-kg">
      <div id="kg-canvas"><svg id="kg-svg"></svg></div>
      <div id="kg-panel">
        <div id="kg-info-box">
          <div id="kg-info-name">—</div>
          <div class="kg-info-row">Tipo: <span id="ki-type">—</span></div>
          <div class="kg-info-row">Degree: <span id="ki-degree">—</span></div>
          <div class="kg-anchors">
            <div class="kg-section-label">Anchor pages</div>
            <div id="ki-anchors"></div>
          </div>
        </div>
        <div id="kg-legend">
          <div class="kg-section-label">Legenda</div>
          <div class="kg-leg-row"><span class="kg-leg-dot" style="background:var(--accent)"></span>Fornitore</div>
          <div class="kg-leg-row"><span class="kg-leg-dot" style="background:var(--success)"></span>Concetto</div>
        </div>
        <div id="kg-hint">Clicca nodo per dettaglio.<br>Trascina per spostare.<br>Scroll per zoom.<br><br>Archi = co-citazione su stessa URL (peso ≥ 3, top 500).</div>
      </div>
    </div>

  </div>
</div>

<script>
// ── Data ──────────────────────────────────────────────────────────────────────
const OVERVIEW = __OVERVIEW_JSON__;
const TAXONOMY = __TAXONOMY_JSON__;
const CLUSTER_DATA = __CLUSTER_DATA_JSON__;
const KG_GRAPH = __KG_GRAPH_JSON__;
const VIP_CAPS = TAXONOMY.vip_caps || {};

// ── View state ────────────────────────────────────────────────────────────────
let currentView = 'crawl'; // 'crawl' | 'cohesion'

// ── Color helpers ─────────────────────────────────────────────────────────────
function colorCrawl(page, vipCaps) {
  if (page.hop_from_hp === 0) return 'gold';
  if (page.hop_from_hp == null) return '#5a5f7a';
  const cap = vipCaps[page.url];
  if (cap != null && page.hop_from_hp > cap) return '#f87171';
  const pathDepth = page.url.replace('https://www.papernest.it/', '').replace(/\/$/, '').split('/').filter(Boolean).length;
  const gap = page.hop_from_hp - pathDepth;
  if (gap <= 0) return '#34d399';
  if (gap === 1) return '#fbbf24';
  return '#f87171';
}

function colorCrawlCss(page, vipCaps) {
  const c = colorCrawl(page, vipCaps);
  if (c === 'gold') return 'badge-gold';
  if (c === '#34d399') return 'badge-green';
  if (c === '#fbbf24') return 'badge-yellow';
  if (c === '#f87171') return 'badge-red';
  return 'badge-grey';
}

function colorCohesionPage(page) {
  if (page.linked_from_madre === null || page.linked_from_madre === undefined) return '#5a5f7a';
  return page.linked_from_madre ? '#34d399' : '#f87171';
}

function colorCohesionPct(pct) {
  if (pct == null) return '#5a5f7a';
  if (pct === 0) return '#34d399';
  if (pct <= 15) return '#fbbf24';
  if (pct <= 40) return '#fb923c';
  return '#f87171';
}

function colorCrawlCluster(cdata) {
  if (!cdata) return '#5a5f7a';
  const pages = cdata.pages || [];
  if (!pages.length) return '#5a5f7a';
  let red = 0;
  pages.forEach(p => { if (colorCrawl(p, VIP_CAPS) === '#f87171') red++; });
  const pct = 100 * red / pages.length;
  return colorCohesionPct(pct);
}

// ── Tab switching ─────────────────────────────────────────────────────────────
const panes = {
  heatmap: document.getElementById('pane-heatmap'),
  map:     document.getElementById('pane-map'),
  drill:   document.getElementById('pane-drill'),
  kg:      document.getElementById('pane-kg'),
};
let currentTab = 'heatmap';
let mapInited = false, kgInited = false;

document.getElementById('meta').textContent =
  `snapshot ${OVERVIEW.snapshot} · ${OVERVIEW.total_pages} pag · ${OVERVIEW.n_clusters} cluster`;

document.querySelectorAll('.tab').forEach(btn => {
  btn.addEventListener('click', () => {
    const t = btn.getAttribute('data-tab');
    if (t === currentTab) return;
    currentTab = t;
    document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b === btn));
    Object.entries(panes).forEach(([k, el]) => {
      const isActive = k === t;
      el.classList.toggle('active', isActive);
      el.style.display = '';
    });
    if (t === 'map' && !mapInited) { mapInited = true; initMap(); }
    if (t === 'kg'  && !kgInited)  { kgInited = true;  initKG(); }
    if (t === 'map') updateMapLegend();
  });
});

// ── View toggle ───────────────────────────────────────────────────────────────
document.querySelectorAll('.view-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const v = btn.getAttribute('data-view');
    if (v === currentView) return;
    currentView = v;
    document.querySelectorAll('.view-btn').forEach(b => b.classList.toggle('active', b === btn));
    recolorMapNodes();
    updateMapLegend();
    // Re-render drill if cluster selected
    if (currentCluster) {
      const safe = currentCluster.replace(/\//g, '__');
      const cmap = CLUSTER_DATA[safe];
      if (cmap) {
        renderDrillTable(cmap.pages || []);
        if (currentSubtab === 'graph') renderDrillGraph(currentCluster);
      }
    }
  });
});

// ── Tab 1: Heatmap ────────────────────────────────────────────────────────────
(function buildHeatmap() {
  const flow = OVERVIEW.flow_matrix || {};
  const clusters = TAXONOMY.clusters
    .filter(c => c.page_count >= 5)
    .sort((a, b) => b.page_count - a.page_count)
    .map(c => c.id);

  let maxVal = 0;
  clusters.forEach(s => clusters.forEach(t => {
    const v = (flow[s] && flow[s][t]) || 0;
    if (v > maxVal) maxVal = v;
  }));
  document.getElementById('hm-max').textContent = maxVal.toLocaleString('it-IT');

  function cellBg(v) {
    if (!v) return '';
    const t = Math.log1p(v) / Math.log1p(maxVal);
    const r = Math.round(15 + 90 * t);
    const g = Math.round(16 + 64 * t);
    const b = Math.round(20 + 200 * t);
    return `rgb(${r},${g},${b})`;
  }
  function shortName(id) { return id.replace('luce-gas/', 'lg/'); }

  let html = '<table class="hm"><thead><tr>';
  html += '<th class="row-head" style="min-width:140px">da \\ a</th>';
  clusters.forEach(c => { html += `<th title="${c}">${shortName(c)}</th>`; });
  html += '</tr></thead><tbody>';
  clusters.forEach(src => {
    html += `<tr><th class="row-head">${shortName(src)}</th>`;
    clusters.forEach(tgt => {
      if (src === tgt) {
        html += `<td class="self" title="${src}">—</td>`;
      } else {
        const v = (flow[src] && flow[src][tgt]) || 0;
        const bg = cellBg(v);
        const style = bg ? ` style="background:${bg}"` : '';
        html += `<td${style} title="${src} → ${tgt}: ${v.toLocaleString('it-IT')}">${v ? v.toLocaleString('it-IT') : ''}</td>`;
      }
    });
    html += '</tr>';
  });
  html += '</tbody></table>';
  document.getElementById('hm-table').innerHTML = html;
})();

// ── Tab 2: Mappa Sito (Cytoscape cluster network) ────────────────────────────
let _mapCy = null;

function getClusterColor(cid) {
  const safe = cid.replace(/\//g, '__');
  const cdata = CLUSTER_DATA[safe];
  if (currentView === 'crawl') {
    return colorCrawlCluster(cdata);
  } else {
    const clusterOv = OVERVIEW.clusters.find(c => c.id === cid);
    return colorCohesionPct(clusterOv ? clusterOv.cohesion_unlinked_pct : null);
  }
}

function initMap() {
  const flow = OVERVIEW.flow_matrix || {};
  const clusterInfo = {};
  TAXONOMY.clusters.forEach(c => { clusterInfo[c.id] = c; });

  const elements = [];
  TAXONOMY.clusters.forEach(c => {
    const color = getClusterColor(c.id);
    elements.push({ data: {
      id: c.id,
      label: c.id.replace('luce-gas/', 'lg/'),
      page_count: c.page_count,
      color,
      size: Math.max(18, Math.min(60, 10 + Math.sqrt(c.page_count) * 4)),
    }});
  });

  const allWeights = [];
  Object.entries(flow).forEach(([src, dests]) => {
    Object.entries(dests).forEach(([tgt, w]) => allWeights.push(w));
  });
  allWeights.sort((a, b) => b - a);
  const threshold = allWeights[Math.min(79, allWeights.length - 1)] || 0;

  Object.entries(flow).forEach(([src, dests]) => {
    if (!clusterInfo[src]) return;
    Object.entries(dests).forEach(([tgt, w]) => {
      if (!clusterInfo[tgt] || w < threshold) return;
      elements.push({ data: {
        id: `e_${src}_${tgt}`, source: src, target: tgt, weight: w,
        width: Math.max(0.5, Math.log1p(w) / 2),
      }});
    });
  });

  _mapCy = cytoscape({
    container: document.getElementById('map-cy'),
    elements,
    style: [
      { selector: 'node', style: {
        'background-color': 'data(color)',
        'label': 'data(label)',
        'width': 'data(size)', 'height': 'data(size)',
        'font-size': '9px', 'font-family': "'Syne', sans-serif",
        'color': '#dde0f0', 'font-weight': '600',
        'text-valign': 'center', 'text-halign': 'center',
        'text-wrap': 'wrap', 'text-max-width': '70px',
        'border-width': 1, 'border-color': '#1e2132',
        'transition-property': 'background-color, border-color, border-width',
        'transition-duration': '200ms',
      }},
      { selector: 'node:selected', style: {
        'border-width': 3, 'border-color': '#818cf8',
      }},
      { selector: 'edge', style: {
        'curve-style': 'bezier',
        'width': 'data(width)',
        'line-color': '#272a3a',
        'target-arrow-shape': 'triangle',
        'target-arrow-color': '#272a3a',
        'arrow-scale': 0.6,
        'opacity': 0.6,
      }},
      { selector: 'edge:selected', style: {
        'line-color': '#818cf8', 'target-arrow-color': '#818cf8', 'opacity': 1,
      }},
    ],
    layout: { name: 'cose', animate: true, randomize: true,
      nodeRepulsion: 8000, idealEdgeLength: 100, gravity: 0.25, numIter: 1000 },
    wheelSensitivity: 0.3,
  });

  const tooltip = document.getElementById('map-tooltip');
  _mapCy.on('mouseover', 'node', evt => {
    const d = evt.target.data();
    const pos = evt.renderedPosition || { x: 0, y: 0 };
    const info = clusterInfo[d.id] || {};
    const safe = d.id.replace(/\//g, '__');
    const cdata = CLUSTER_DATA[safe];
    const pct = (OVERVIEW.clusters.find(c => c.id === d.id) || {}).cohesion_unlinked_pct;
    tooltip.style.display = 'block';
    tooltip.style.left = (pos.x + 15) + 'px';
    tooltip.style.top  = (pos.y - 10) + 'px';
    tooltip.innerHTML = `<div class="tt-title">${d.id}</div>
      <div class="tt-row">Pagine: <span>${info.page_count || 0}</span></div>
      <div class="tt-row">Cohesion unlinked: <span>${pct != null ? pct + '%' : 'n/a'}</span></div>`;
  });
  _mapCy.on('mouseout', 'node', () => { tooltip.style.display = 'none'; });

  _mapCy.on('tap', 'node', evt => {
    const cid = evt.target.data('id');
    tooltip.style.display = 'none';
    document.querySelector('.tab[data-tab="drill"]').click();
    setTimeout(() => selectCluster(cid), 50);
  });

  updateMapLegend();
}

function recolorMapNodes() {
  if (!_mapCy) return;
  _mapCy.nodes().forEach(node => {
    node.data('color', getClusterColor(node.data('id')));
  });
}

function updateMapLegend() {
  const el = document.getElementById('map-legend');
  if (!el) return;
  if (currentView === 'crawl') {
    el.innerHTML = `
      <div style="font-size:9px;font-weight:700;color:var(--muted);margin-bottom:6px;letter-spacing:.08em;text-transform:uppercase">V1 — Crawl Reachability</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#34d399"></span>OK (gap ≤ 0)</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#fbbf24"></span>Gap = 1</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#f87171"></span>Gap ≥ 2 / VIP overflow</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#5a5f7a"></span>Irraggiungibile</div>
      <div style="margin-top:4px;font-size:9px;color:var(--muted)">Cluster: % pagine rosse</div>`;
  } else {
    el.innerHTML = `
      <div style="font-size:9px;font-weight:700;color:var(--muted);margin-bottom:6px;letter-spacing:.08em;text-transform:uppercase">V2 — Cluster Cohesion</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#34d399"></span>0% unlinked</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#fbbf24"></span>1–15% unlinked</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#fb923c"></span>16–40% unlinked</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#f87171"></span>>40% unlinked</div>
      <div class="kg-leg-row"><span class="map-dot" style="background:#5a5f7a"></span>n/a (no madre)</div>
      <div style="margin-top:4px;font-size:9px;color:var(--muted)">Pagine (drill): verde=linkata, rosso=non linkata</div>`;
  }
}

// ── Tab 3: Drill-down ─────────────────────────────────────────────────────────
let currentCluster = null;
let currentSubtab = 'table';
let drillSort = { key: 'inlinks_internal', dir: -1 };
let drillFilter = 'all';
let drillSearch = '';
let _drillCy = null;

// Build cluster list
(function buildClusterList() {
  const list = document.getElementById('drill-cluster-list');
  const sorted = [...TAXONOMY.clusters].sort((a, b) => b.page_count - a.page_count);
  sorted.forEach(c => {
    const safe = c.id.replace(/\//g, '__');
    const cdata = CLUSTER_DATA[safe];
    const el = document.createElement('div');
    el.className = 'cluster-item';
    el.setAttribute('data-cid', c.id);
    el.innerHTML = `<span class="cname" title="${c.id}">${c.id.replace('luce-gas/', 'lg/')}</span>
      <span class="cluster-badge">${c.page_count}</span>`;
    el.addEventListener('click', () => selectCluster(c.id));
    list.appendChild(el);
  });
})();

function selectCluster(cid) {
  currentCluster = cid;
  document.querySelectorAll('.cluster-item').forEach(el => {
    el.classList.toggle('active', el.getAttribute('data-cid') === cid);
  });
  const safe = cid.replace(/\//g, '__');
  const cmap = CLUSTER_DATA[safe];
  if (!cmap) { renderDrillEmpty('Dati non disponibili per: ' + cid); return; }

  const pages = cmap.pages || [];
  const orphans = pages.filter(p => p.is_orphan).length;
  const depths  = pages.filter(p => p.depth_violation != null).length;
  const missingRoot = cmap.missing_root;
  const cohPct = cmap.cohesion_unlinked_pct;

  const header = document.getElementById('drill-header');
  header.innerHTML = `
    <span id="drill-title">${cid}</span>
    <span class="drill-stat">${pages.length} pagine</span>
    ${missingRoot ? '<span class="badge-missing-root">MISSING ROOT</span>' : ''}
    ${orphans ? `<span class="drill-stat danger">${orphans} orfane</span>` : ''}
    ${depths  ? `<span class="drill-stat warn">${depths} depth viol.</span>` : ''}
    ${cohPct != null ? `<span class="drill-stat ${cohPct > 40 ? 'danger' : cohPct > 15 ? 'warn' : ''}">cohesion: ${cohPct}% unlinked</span>` : ''}
    <span class="drill-stat">hub: <code style="font-family:var(--mono);font-size:9px">${(cmap.hub_url || '').replace('https://www.papernest.it','')}</code></span>
  `;

  if (currentSubtab === 'table') renderDrillTable(pages);
  else renderDrillGraph(cid);
}

function renderDrillTable(pages) {
  let rows = pages;
  if (drillFilter === 'orphan') rows = rows.filter(p => p.is_orphan);
  if (drillFilter === 'depth')  rows = rows.filter(p => p.depth_violation != null);
  if (drillSearch) {
    const q = drillSearch.toLowerCase();
    rows = rows.filter(p =>
      p.url.toLowerCase().includes(q) || (p.title || '').toLowerCase().includes(q)
    );
  }
  rows = [...rows].sort((a, b) => {
    const va = a[drillSort.key], vb = b[drillSort.key];
    if (va == null && vb == null) return 0;
    if (va == null) return 1;
    if (vb == null) return -1;
    return drillSort.dir * (va < vb ? -1 : va > vb ? 1 : 0);
  });

  const wrap = document.getElementById('drill-table-wrap');
  if (!rows.length) {
    wrap.innerHTML = '<div id="drill-empty">Nessuna pagina corrisponde ai filtri.</div>';
    return;
  }

  // V1: show hop column; V2: show madre column
  const viewLabel = currentView === 'crawl' ? 'Hop' : 'Madre?';
  const viewKey   = currentView === 'crawl' ? 'hop_from_hp' : 'linked_from_madre';

  const cols = [
    { key: 'url',               label: 'URL',       cls: 'td-url' },
    { key: 'title',             label: 'Titolo',    cls: 'td-title' },
    { key: viewKey,             label: viewLabel,   cls: 'td-num' },
    { key: 'inlinks_internal',  label: 'In↓',       cls: 'td-num' },
    { key: 'outlinks_internal', label: 'Out↑',      cls: 'td-num' },
    { key: '_status',           label: 'Status',    cls: '' },
  ];

  let html = '<table class="dtable"><thead><tr>';
  cols.forEach(c => {
    const sortCls = drillSort.key === c.key
      ? (drillSort.dir === 1 ? 'sort-asc' : 'sort-desc') : '';
    html += `<th class="${sortCls}" data-key="${c.key}">${c.label}</th>`;
  });
  html += '</tr></thead><tbody>';

  rows.forEach(p => {
    const path = p.url.replace('https://www.papernest.it', '') || '/';
    let statusBadge = '<span class="badge badge-ok">ok</span>';
    if (p.is_orphan) statusBadge = '<span class="badge badge-orphan">orfana</span>';
    else if (p.depth_violation != null) statusBadge = '<span class="badge badge-depth">depth</span>';

    const inCls = p.inlinks_internal > 50 ? 'hi' : p.inlinks_internal > 10 ? 'mid' : '';

    // View-specific cell
    let viewCell;
    if (currentView === 'crawl') {
      const cls = colorCrawlCss(p, VIP_CAPS);
      const hop = p.hop_from_hp != null ? p.hop_from_hp : '∞';
      viewCell = `<span class="badge ${cls}">${hop}</span>`;
    } else {
      if (p.linked_from_madre === true)  viewCell = '<span class="badge badge-green">✓</span>';
      else if (p.linked_from_madre === false) viewCell = '<span class="badge badge-red">✗</span>';
      else viewCell = '<span class="badge badge-grey">n/a</span>';
    }

    html += `<tr data-url="${p.url}">
      <td class="td-url"><a href="${p.url}" target="_blank" title="${p.url}">${path}</a></td>
      <td class="td-title" title="${p.title || ''}">${p.title || '<span style="color:var(--muted)">—</span>'}</td>
      <td class="td-num">${viewCell}</td>
      <td class="td-num ${inCls}">${p.inlinks_internal}</td>
      <td class="td-num">${p.outlinks_internal}</td>
      <td>${statusBadge}</td>
    </tr>`;
  });
  html += '</tbody></table>';
  wrap.innerHTML = html;

  wrap.querySelectorAll('thead th[data-key]').forEach(th => {
    th.addEventListener('click', () => {
      const k = th.getAttribute('data-key');
      if (k === '_status') return;
      if (drillSort.key === k) drillSort.dir *= -1;
      else { drillSort.key = k; drillSort.dir = k === 'url' || k === 'title' ? 1 : -1; }
      const safe = currentCluster.replace(/\//g, '__');
      renderDrillTable(CLUSTER_DATA[safe]?.pages || []);
    });
  });

  wrap.querySelectorAll('tbody tr[data-url]').forEach(row => {
    row.addEventListener('click', e => {
      if (e.target.tagName === 'A') return;
      window.open(row.getAttribute('data-url'), '_blank');
    });
  });
}

function renderDrillGraph(cid) {
  const safe = cid.replace(/\//g, '__');
  const cmap = CLUSTER_DATA[safe];
  if (!cmap) return;

  // Destroy previous instance
  if (_drillCy) { _drillCy.destroy(); _drillCy = null; }

  const pages = cmap.pages || [];
  const edges = cmap.intra_edges || [];
  const hubUrl = cmap.hub_url || '';

  const elements = [];
  pages.forEach(p => {
    const isHub = p.url === hubUrl;
    const color = currentView === 'crawl'
      ? (isHub ? 'gold' : colorCrawl(p, VIP_CAPS))
      : (isHub ? '#818cf8' : colorCohesionPage(p));
    elements.push({ data: {
      id: p.url,
      label: p.url.replace('https://www.papernest.it', '') || '/',
      color,
      depth_in_cluster: p.depth_in_cluster != null ? p.depth_in_cluster : 99,
      size: isHub ? 32 : Math.max(14, Math.min(28, 10 + Math.sqrt(p.inlinks_internal || 0))),
      border: isHub ? 3 : 1,
      borderColor: isHub ? '#fbbf24' : '#1e2132',
      isHub,
    }});
  });

  // Dedup edges
  const edgeSet = new Set();
  edges.forEach((e, i) => {
    const key = e.source + '|' + e.target;
    if (!edgeSet.has(key) && e.source !== e.target) {
      edgeSet.add(key);
      elements.push({ data: { id: `de_${i}`, source: e.source, target: e.target }});
    }
  });

  const container = document.getElementById('drill-cy');
  _drillCy = cytoscape({
    container,
    elements,
    style: [
      { selector: 'node', style: {
        'background-color': 'data(color)',
        'label': 'data(label)',
        'width': 'data(size)', 'height': 'data(size)',
        'font-size': '8px', 'font-family': "'JetBrains Mono', monospace",
        'color': '#dde0f0', 'font-weight': '500',
        'text-valign': 'bottom', 'text-margin-y': 3,
        'text-wrap': 'ellipsis', 'text-max-width': '80px',
        'border-width': 'data(border)', 'border-color': 'data(borderColor)',
        'text-outline-width': 0,
      }},
      { selector: 'node[?isHub]', style: {
        'font-weight': '700', 'color': '#fbbf24',
      }},
      { selector: 'node:selected', style: {
        'border-width': 3, 'border-color': '#818cf8',
      }},
      { selector: 'edge', style: {
        'curve-style': 'bezier',
        'width': 1,
        'line-color': '#272a3a',
        'target-arrow-shape': 'triangle',
        'target-arrow-color': '#272a3a',
        'arrow-scale': 0.5,
        'opacity': 0.5,
      }},
    ],
    layout: {
      name: 'concentric',
      concentric: n => -(n.data('depth_in_cluster') != null ? n.data('depth_in_cluster') : 99),
      levelWidth: () => 1,
      minNodeSpacing: 40,
      spacingFactor: 1.5,
      animate: false,
    },
    wheelSensitivity: 0.3,
  });

  // Tooltip on node click
  _drillCy.on('tap', 'node', evt => {
    window.open(evt.target.data('id'), '_blank');
  });
}

function renderDrillEmpty(msg) {
  document.getElementById('drill-table-wrap').innerHTML =
    `<div id="drill-empty">${msg}</div>`;
}

// Subtab switching
document.querySelectorAll('.subtab').forEach(btn => {
  btn.addEventListener('click', () => {
    const st = btn.getAttribute('data-subtab');
    currentSubtab = st;
    document.querySelectorAll('.subtab').forEach(b => b.classList.toggle('active', b === btn));

    const tableFilters = document.getElementById('drill-filters');
    const tableWrap    = document.getElementById('drill-table-wrap');
    const graphWrap    = document.getElementById('drill-graph-wrap');

    if (st === 'table') {
      tableFilters.style.display = '';
      tableWrap.style.display = '';
      graphWrap.style.display = 'none';
      if (currentCluster) {
        const safe = currentCluster.replace(/\//g, '__');
        renderDrillTable(CLUSTER_DATA[safe]?.pages || []);
      }
    } else {
      tableFilters.style.display = 'none';
      tableWrap.style.display = 'none';
      graphWrap.style.display = 'flex';
      if (currentCluster) renderDrillGraph(currentCluster);
    }
  });
});

// Filter buttons
document.querySelectorAll('.filt-btn[data-filt]').forEach(btn => {
  btn.addEventListener('click', () => {
    drillFilter = btn.getAttribute('data-filt');
    document.querySelectorAll('.filt-btn[data-filt]').forEach(b =>
      b.classList.toggle('active', b === btn));
    if (currentCluster) {
      const safe = currentCluster.replace(/\//g, '__');
      renderDrillTable(CLUSTER_DATA[safe]?.pages || []);
    }
  });
});

document.getElementById('drill-search').addEventListener('input', e => {
  drillSearch = e.target.value;
  if (currentCluster) {
    const safe = currentCluster.replace(/\//g, '__');
    renderDrillTable(CLUSTER_DATA[safe]?.pages || []);
  }
});

// ── Tab 4: KG Entità (D3 force) ───────────────────────────────────────────────
function initKG() {
  const container = document.getElementById('kg-canvas');
  const W = container.clientWidth || 800;
  const H = container.clientHeight || 600;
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
  const nodeR  = n => Math.max(5, Math.min(24, 4 + Math.sqrt(n.degree / maxDeg) * 20));

  const g = svg.append('g');
  svg.call(d3.zoom().scaleExtent([0.15, 5]).on('zoom', e => g.attr('transform', e.transform)));

  const link = g.append('g').selectAll('line')
    .data(links).join('line')
    .attr('stroke', '#272a3a')
    .attr('stroke-width', d => Math.max(0.5, d.weight / maxW * 3))
    .attr('stroke-opacity', d => 0.15 + 0.5 * (d.weight / maxW));

  const node = g.append('g').selectAll('circle')
    .data(nodes).join('circle')
    .attr('r', nodeR)
    .attr('fill', d => d.type === 'fornitore' ? '#818cf8' : '#34d399')
    .attr('stroke', '#07080b').attr('stroke-width', 1.5)
    .attr('cursor', 'pointer')
    .call(d3.drag()
      .on('start', (evt, d) => { if (!evt.active) sim.alphaTarget(0.3).restart(); d.fx=d.x; d.fy=d.y; })
      .on('drag',  (evt, d) => { d.fx=evt.x; d.fy=evt.y; })
      .on('end',   (evt, d) => { if (!evt.active) sim.alphaTarget(0); d.fx=null; d.fy=null; })
    );

  const label = g.append('g').selectAll('text')
    .data(nodes.filter(n => n.degree >= 4)).join('text')
    .text(d => d.id.replace(/-/g,' '))
    .attr('font-size', d => Math.max(7, Math.min(11, nodeR(d) * 0.65)) + 'px')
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
      `<div class="kg-anchor-item"><a href="${u}" target="_blank">${u.replace('https://www.papernest.it','')}</a></div>`
    ).join('');
  });

  const sim = d3.forceSimulation(nodes)
    .force('link', d3.forceLink(links).id(d => d.id)
      .distance(d => 50 + 60 / Math.sqrt(d.weight || 1)))
    .force('charge', d3.forceManyBody().strength(-150))
    .force('center', d3.forceCenter(W/2, H/2))
    .force('collide', d3.forceCollide().radius(d => nodeR(d) + 3))
    .on('tick', () => {
      link.attr('x1', d=>d.source.x).attr('y1', d=>d.source.y)
          .attr('x2', d=>d.target.x).attr('y2', d=>d.target.y);
      node.attr('cx', d=>d.x).attr('cy', d=>d.y);
      label.attr('x', d=>d.x).attr('y', d=>d.y);
    });
}
</script>
</body>
</html>
"""


def precompute_kg_graph(kg_path):
    kg = json.loads(kg_path.read_text(encoding="utf-8"))
    url_to_ents = defaultdict(set)
    for edge in kg["edges"]:
        url_to_ents[edge["source_url"]].add(edge["target_entity"])
    cooc = defaultdict(int)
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


def build_cluster_data(taxonomy):
    result = {}
    for c in taxonomy["clusters"]:
        cid = c["id"]
        safe = cid.replace("/", "__")
        path = DATA_DIR / f"{safe}_map_v3.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        result[safe] = {
            "cluster": data["cluster"],
            "hub_url": data.get("hub_url", ""),
            "missing_root": data.get("missing_root", False),
            "page_count": data["page_count"],
            "cohesion_unlinked_pct": data.get("cohesion_unlinked_pct"),
            "cohesion_null_pct": data.get("cohesion_null_pct"),
            "intra_edges": data.get("intra_edges", []),
            "pages": [
                {
                    "url": p["url"],
                    "title": (p.get("title") or "").strip(),
                    "crawl_depth": p["crawl_depth"],
                    "hop_from_hp": p.get("hop_from_hp"),
                    "inlinks_internal": p["inlinks_internal"],
                    "outlinks_internal": p["outlinks_internal"],
                    "is_orphan": p["is_orphan"],
                    "depth_violation": p["depth_violation"],
                    "linked_from_madre": p.get("linked_from_madre"),
                    "linked_from_madre_source": p.get("linked_from_madre_source", "none"),
                    "depth_in_cluster": p.get("depth_in_cluster"),
                }
                for p in data["pages"]
            ],
        }
    return result


def main():
    print("Step 12b — viz v3 (dual-view)")
    for p in [DATA_DIR / "overview_v3.json", DATA_DIR / "cluster_taxonomy_v3.json",
              DATA_DIR / "knowledge_graph_v3.json"]:
        if not p.exists():
            print(f"ERRORE: {p.name} mancante", file=sys.stderr)
            raise SystemExit(1)

    overview = json.loads((DATA_DIR / "overview_v3.json").read_text(encoding="utf-8"))
    taxonomy = json.loads((DATA_DIR / "cluster_taxonomy_v3.json").read_text(encoding="utf-8"))

    print(f"  loading {len(taxonomy['clusters'])} cluster maps...")
    cluster_data = build_cluster_data(taxonomy)

    print("  computing KG co-occurrence...")
    kg_graph = precompute_kg_graph(DATA_DIR / "knowledge_graph_v3.json")
    print(f"  KG: {len(kg_graph['nodes'])} entities, {len(kg_graph['edges'])} edges")

    # Spot-check vip_caps present in taxonomy
    assert "vip_caps" in taxonomy, "vip_caps missing from taxonomy — run Task 3"
    print(f"  VIP caps: {len(taxonomy['vip_caps'])} entries")

    def esc(d):
        return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")

    html = (HTML
            .replace("__OVERVIEW_JSON__",      esc(overview))
            .replace("__TAXONOMY_JSON__",      esc(taxonomy))
            .replace("__CLUSTER_DATA_JSON__",  esc(cluster_data))
            .replace("__KG_GRAPH_JSON__",      esc(kg_graph)))

    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "entity_graph_v3.html"
    out.write_text(html, encoding="utf-8")
    kb = out.stat().st_size // 1024
    print(f"  -> {out}  ({kb} KB)")
    print("OK")


if __name__ == "__main__":
    main()
