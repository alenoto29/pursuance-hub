"""Step 03 — viz dagre 2 livelli del grafo cluster.

L1: HP pseudo-root -> hub -> madri.
L2: click su madre -> sottoalbero madre + sottopagine (verde/rosso).
Layout: dagre bottom-up (L1) / top-down (L2). Neural hover. Filtri sidebar
destra (stato/fornitore/hop). Pannello pagina inferiore. Dark mode papernest.

Topbar: 3 tab — Cluster Map (switch live tra i 13 cluster), Knowledge Graph
(KG entità), Overview (tabella problemi per-cluster: orphan/depth-viol/broken/gap).

Input:  data/{cluster}_map_v2.json per ogni cluster, data/knowledge_graph_v2.json,
        data/overview_v2.json
Output: viz/entity_graph_v2.html  (single file, CDN: cytoscape + dagre)

Flag --serve: lancia http.server porta 8787 (o successiva libera) e apre browser.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"

CLUSTERS = ["fornitori", "operazioni", "compara", "trasloco", "mercato-energetico",
            "distributori", "bolletta", "contatore", "business", "guida",
            "riscaldamento", "climatizzazione", "condominio"]
KG_FILE = "knowledge_graph_v2.json"
OVERVIEW_FILE = "overview_v2.json"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Mappa IA Fornitori — papernest.it</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<script src="https://unpkg.com/dagre@0.8.5/dist/dagre.min.js"></script>
<script src="https://unpkg.com/cytoscape-dagre@2.5.0/cytoscape-dagre.js"></script>
<style>
  :root {
    --bg:#0f1018; --panel:#171924; --panel-2:#1c1e2c; --purple:#5a52ff;
    --purple-h:#3e38b2; --green:#00b67a; --red:#ff2056; --text:#e7e5e4;
    --muted:#81859a; --border:#2a2c3a; --chip:#262834; --chip-on:#3e3f55;
    --glow:#a59bff;
  }
  * { box-sizing:border-box; }
  html, body { height:100%; overflow:hidden; }
  body { margin:0; background:var(--bg); color:var(--text);
         display:flex; flex-direction:column;
         font-family:Inter,Avenir,system-ui,sans-serif; }
  /* Custom scrollbar — sempre presente, evita reflow-flicker quando contenuto cambia */
  ::-webkit-scrollbar { width:8px; height:8px; }
  ::-webkit-scrollbar-track { background:transparent; }
  ::-webkit-scrollbar-thumb { background:#2a2c3a; border-radius:4px; }
  ::-webkit-scrollbar-thumb:hover { background:#3e3f55; }
  #topbar { display:flex; gap:10px; align-items:center; padding:10px 14px;
            background:var(--panel); border-bottom:1px solid var(--border); }
  #brand { font-weight:700; font-size:14px; color:var(--purple); }
  #view-tabs { display:flex; gap:4px; margin-left:6px; }
  .vtab { font-size:12px; padding:5px 11px; border-radius:6px; background:var(--chip);
          border:1px solid var(--border); color:var(--text); cursor:pointer;
          user-select:none; }
  .vtab:hover { background:var(--chip-on); }
  .vtab.active { background:var(--purple); border-color:var(--purple); color:#fff;
                 font-weight:600; }
  /* Overview pane */
  #overview-pane { display:none; position:absolute; inset:0; overflow-y:auto;
                   padding:22px 26px; background:var(--bg); }
  #overview-pane h2 { font-size:15px; margin:0 0 14px; color:var(--purple); }
  #ov-totals { display:flex; gap:14px; flex-wrap:wrap; margin-bottom:22px; }
  .ov-card { background:var(--panel); border:1px solid var(--border); border-radius:9px;
             padding:12px 16px; min-width:150px; }
  .ov-card .n { font-size:26px; font-weight:700; }
  .ov-card .l { font-size:11px; color:var(--muted); margin-top:2px; }
  .ov-card.orphan .n { color:#ff2056; }
  .ov-card.depth .n  { color:#ffc940; }
  .ov-card.broken .n { color:#ff7a59; }
  .ov-card.gap .n    { color:#2ad4ce; }
  table.ov { border-collapse:collapse; width:100%; font-size:12px; }
  table.ov th, table.ov td { padding:7px 10px; border-bottom:1px solid var(--border);
                             text-align:right; }
  table.ov th:first-child, table.ov td:first-child { text-align:left; }
  table.ov th { color:var(--muted); font-weight:600; position:sticky; top:0;
                background:var(--bg); }
  table.ov tbody tr { cursor:pointer; }
  table.ov tbody tr:hover { background:var(--chip); }
  table.ov td.tot { font-weight:700; color:var(--purple); }
  table.ov td.zero { color:var(--muted); }
  /* KG sidebar */
  #kg-sidebar { width:300px; background:var(--panel); border-left:1px solid var(--border);
                padding:14px; overflow-y:scroll; overflow-x:hidden; font-size:12px;
                flex-shrink:0; display:none; }
  #kg-entity-list { max-height:400px; overflow-y:scroll; border:1px solid var(--border);
                    border-radius:6px; padding:6px 8px; background:var(--panel-2); }
  .kg-ent-row { padding:4px 6px; border-radius:4px; cursor:pointer; font-size:11px;
                display:flex; justify-content:space-between; gap:6px; }
  .kg-ent-row:hover { background:var(--chip-on); }
  .kg-ent-row.active { background:var(--purple); color:#fff; }
  .kg-ent-row .ent-meta { color:var(--muted); font-size:10px; }
  .kg-ent-row.active .ent-meta { color:#d9d3ff; }
  .kg-ent-type-fornitore { border-left:3px solid #00b67a; padding-left:5px; }
  .kg-ent-type-concetto { border-left:3px solid #2ad4ce; padding-left:5px; }
  #search { flex:1; max-width:420px; background:var(--chip); border:1px solid var(--border);
            border-radius:8px; padding:8px 12px; color:var(--text); font-size:13px; }
  #search::placeholder { color:var(--muted); }
  #breadcrumb { font-size:12px; color:var(--purple); cursor:pointer;
                padding:4px 10px; border-radius:6px; background:var(--chip); display:none; }
  #breadcrumb:hover { background:var(--chip-on); }
  #meta-counts { font-size:11px; color:var(--muted); margin-left:auto; }

  #main { flex:1; display:flex; min-height:0; min-width:0; }
  #canvas-col { flex:1; display:flex; flex-direction:column; min-width:0; min-height:0;
                position:relative; }
  #cy { flex:1; min-height:0; background:radial-gradient(circle at center,#15172380,#0f101800); }
  #sidebar { width:280px; background:var(--panel); border-left:1px solid var(--border);
             padding:14px; overflow-y:scroll; overflow-x:hidden; font-size:12px;
             flex-shrink:0; }
  #panel { height:0; overflow:hidden; background:rgba(23,25,36,.96);
           border-top:1px solid var(--border); transition:height 180ms ease;
           flex-shrink:0; position:relative; }
  #panel.open { height:240px; overflow-y:scroll; overflow-x:hidden; }
  #panel-body { padding:14px 18px; }
  #panel-close { position:absolute; top:8px; right:12px; color:var(--muted);
                 cursor:pointer; font-size:20px; z-index:2; }
  #panel-close:hover { color:var(--text); }

  h2 { margin:0 0 4px; font-size:14px; }
  .k { color:var(--muted); }
  .red-label { color:#ff6b8a; }
  .row { display:flex; justify-content:space-between; padding:2px 0; }
  .sec-label { color:var(--purple); font-size:10px; letter-spacing:.7px;
               margin:12px 0 6px; text-transform:uppercase; }
  .chip { display:inline-flex; align-items:center; gap:6px;
          font-size:11px; background:var(--chip); border:1px solid var(--border);
          border-radius:999px; padding:5px 10px; color:var(--text); cursor:pointer;
          user-select:none; margin-right:6px; }
  .chip.active { background:var(--chip-on); border-color:var(--purple); }
  .chip .dot { width:8px; height:8px; border-radius:50%; }
  .search-mini { width:100%; background:var(--chip); border:1px solid var(--border);
                 border-radius:6px; padding:5px 8px; color:var(--text); font-size:11px;
                 margin-bottom:6px; }
  .checklist { max-height:160px; overflow-y:scroll; overflow-x:hidden;
               border:1px solid var(--border); border-radius:6px;
               padding:6px 8px; background:var(--panel-2); }
  .checklist label { display:flex; gap:6px; align-items:center; padding:2px 0;
                     cursor:pointer; font-size:11px; }
  .checklist input { accent-color:var(--purple); }
  .filter-row { display:flex; gap:6px; flex-wrap:wrap; }
  #reset-filters { background:var(--chip); border:1px solid var(--border);
                   color:var(--text); border-radius:6px; padding:6px 10px;
                   margin-top:14px; cursor:pointer; font-size:11px; width:100%; }
  #reset-filters:hover { background:var(--chip-on); }
  .lk-line { display:flex; gap:6px; align-items:center; padding:2px 0;
             font-size:11px; }
  .lk-line .pill { font-size:9px; padding:1px 6px; border-radius:999px;
                   background:var(--chip); color:var(--muted); }
  .lk-line.intra .pill { color:#a8eeda; }
  .lk-line.hub .pill   { color:#bba7ff; }
  .lk-clickable { color:var(--text); cursor:pointer; text-decoration:underline dotted; }
  .lk-clickable:hover { color:var(--glow); }

  .legend { position:absolute; left:14px; top:14px; font-size:11px; color:var(--muted);
            background:rgba(15,16,24,.85); padding:6px 10px; border-radius:6px;
            border:1px solid var(--border); pointer-events:none; z-index:1; }
</style>
</head>
<body>
<div id="topbar">
  <span id="brand">papernest entity</span>
  <div id="view-tabs">
    <span class="vtab active" data-view="cluster">Cluster Map</span>
    <span class="vtab" data-view="kg">Knowledge Graph</span>
    <span class="vtab" data-view="overview">Overview</span>
  </div>
  <span id="breadcrumb">← indietro</span>
  <input id="search" placeholder="Cerca pagina (Enter)">
  <span id="meta-counts"></span>
</div>
<div id="main">
  <div id="canvas-col">
    <div id="cy"><div class="legend" id="legend"></div></div>
    <div id="panel"><span id="panel-close">×</span><div id="panel-body"></div></div>
    <div id="overview-pane"></div>
  </div>
  <div id="kg-sidebar">
    <div class="sec-label">View</div>
    <div class="k" style="margin-bottom:10px">Entità (Fornitori + Concetti) collegate alle pagine via LINK (edge body) o MENTION (occorrenze nel testo).</div>

    <div class="sec-label">Filtra tipo</div>
    <div class="filter-row" id="kg-type-row">
      <span class="chip active" data-kgtype="fornitore"><span class="dot" style="background:#00b67a"></span>Fornitore</span>
      <span class="chip active" data-kgtype="concetto"><span class="dot" style="background:#2ad4ce"></span>Concetto</span>
    </div>

    <div class="sec-label">Segnale</div>
    <div class="filter-row" id="kg-signal-row">
      <span class="chip active" data-kgsignal="link"><span class="dot" style="background:#a59bff"></span>LINK</span>
      <span class="chip active" data-kgsignal="mention"><span class="dot" style="background:#ffc940"></span>MENTION</span>
    </div>

    <div class="sec-label">Soglia MENTION (min count)</div>
    <input type="range" id="kg-min-mention" min="2" max="20" value="2" step="1" style="width:100%">
    <div class="k" id="kg-min-mention-label" style="font-size:10px">≥ 2</div>

    <div class="sec-label">Entità</div>
    <input class="search-mini" id="kg-ent-search" placeholder="cerca entità…">
    <div id="kg-entity-list"></div>
  </div>
  <div id="sidebar">
    <div class="sec-label">Stato</div>
    <div class="filter-row">
      <span class="chip active" data-stato="green"><span class="dot" style="background:#00b67a"></span>Verde</span>
      <span class="chip active" data-stato="yellow"><span class="dot" style="background:#ffc940"></span>Giallo</span>
      <span class="chip active" data-stato="red"><span class="dot" style="background:#ff2056"></span>Rosso</span>
    </div>

    <div class="sec-label">Fornitore</div>
    <input class="search-mini" id="forn-search" placeholder="cerca fornitore…">
    <div class="checklist" id="forn-list"></div>

    <div class="sec-label">Hop</div>
    <div class="filter-row" id="hop-row"></div>

    <button id="reset-filters">Reset filtri</button>
  </div>
</div>
<script>
const CLUSTERS_DATA = __DATA_JSON__;          // { fornitori: {...}, operazioni: {...}, compara: {...} }
const KG_DATA = __KG_JSON__;                  // { meta, entities, edges }
const OVERVIEW_DATA = __OVERVIEW_JSON__;      // { meta, clusters, detail }
const CLUSTER_KEYS = Object.keys(CLUSTERS_DATA);

// nodesById globale: union dei nodes di tutti i cluster, con campo `cluster` aggiunto.
// fornById, nodesByForn idem (chiave = fornitore name, unique fra cluster perché
// fornitore name include prefisso URL del cluster nei casi di collisione).
const nodesById = {};
const fornById = {};                          // key: "{cluster}::{fornitore}"
const nodesByForn = {};                       // idem
const HUB_IDS = {};                           // {cluster: hub_id}
const PSEUDO_ROOT_ID = 'pseudo-lg-root';

CLUSTER_KEYS.forEach(ck => {
  const cd = CLUSTERS_DATA[ck];
  cd.nodes.forEach(n => {
    n._cluster = ck;
    nodesById[n.id] = n;
    if (n.fornitore) {
      const key = ck + '::' + n.fornitore;
      (nodesByForn[key] = nodesByForn[key] || []).push(n);
    }
  });
  cd.fornitori.forEach(f => {
    fornById[ck + '::' + f.fornitore] = { ...f, _cluster: ck };
  });
  const hub = cd.nodes.find(n => n.role === 'cluster_root');
  HUB_IDS[ck] = hub ? hub.id : null;
});

function healthColor(h) {
  const g = [0,182,122], r = [255,32,86];
  const c = g.map((v,i) => Math.round(v + (r[i]-v)*h));
  return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')';
}
function statColor(c) {
  if (c === 'red') return '#ff2056';
  if (c === 'yellow') return '#ffc940';
  if (c === 'purple') return '#5a52ff';
  return '#00b67a';
}
function nodeWeight(n, subtreeBoost) {
  // Importanza: links_in + links_out + subtreeBoost*subtree_size.
  // subtreeBoost default 2; bump per madri L1 dove il subtree pesa di più.
  const boost = subtreeBoost || 2;
  return (n.links_in || 0) + (n.links_out || 0) + boost * (n.subtree_size || 0);
}
function nodeSize(n, base, scale, maxSize, subtreeBoost) {
  const w = nodeWeight(n, subtreeBoost);
  const s = base + scale * Math.log2(1 + w);
  return Math.min(maxSize, s);
}
function shortLabel(url) {
  const m = url.replace(/\/$/, '').split('/');
  return m[m.length - 1] || 'home';
}

const cy = cytoscape({
  container: document.getElementById('cy'),
  wheelSensitivity: 0.25,
  style: [
    { selector: 'node', style: {
        'background-color': 'data(color)',
        'label': 'data(label)',
        'font-size': function(ele) {
          const s = ele.data('size') || 12;
          return Math.max(8, Math.min(13, Math.round(s * 0.42))) + 'px';
        },
        'color': '#cfceda',
        'text-margin-y': function(ele) {
          const s = ele.data('size') || 12;
          return -(s * 0.5 + 4) + 'px';
        },
        'width': 'data(size)',
        'height': 'data(size)',
        'border-width': 0,
        'transition-property': 'opacity, border-width, border-color, background-color',
        'transition-duration': '120ms',
    } },
    { selector: 'node.hub', style: {
        'background-color': '#5a52ff', 'color': '#fff', 'font-weight': 'bold',
        'font-size': '10px', 'shape': 'ellipse' } },
    { selector: 'node.hp', style: {
        'background-color': '#7a72ff', 'color': '#fff', 'font-weight': 'bold',
        'font-size': '11px', 'shape': 'ellipse', 'border-width': 2,
        'border-color': '#a59bff' } },
    { selector: 'node.madre-green', style: {
        'background-color': '#00b67a', 'border-width': 0 } },
    { selector: 'node.madre-yellow', style: {
        'background-color': '#ffc940', 'border-width': 0 } },
    { selector: 'node.madre-orange', style: {
        'background-color': '#ff7a1a', 'border-width': 0 } },
    { selector: 'node.madre-red', style: {
        'background-color': '#ff2056', 'border-width': 0 } },
    { selector: 'node.focus', style: {
        'border-width': 4, 'border-color': '#a59bff' } },
    { selector: 'node.neighbor', style: {
        'border-width': 2, 'border-color': '#a59bff' } },
    { selector: 'node.dimmed', style: { 'opacity': 0.12 } },
    { selector: 'node.hidden', style: { 'display': 'none' } },
    { selector: 'edge', style: {
        'width': 1, 'line-color': '#2a2c3a', 'curve-style': 'bezier',
        'target-arrow-shape': 'triangle', 'target-arrow-color': '#2a2c3a',
        'arrow-scale': 0.7, 'opacity': 0,
        'transition-property': 'opacity, line-color, width',
        'transition-duration': '120ms' } },
    { selector: 'edge.tree', style: { 'opacity': 0.35, 'line-color': '#33364a',
                                       'target-arrow-color': '#33364a' } },
    { selector: 'edge.lit', style: { 'opacity': 0.95, 'width': 2,
                                       'line-color': 'data(glow)',
                                       'target-arrow-color': 'data(glow)' } },
    { selector: 'edge.dimmed', style: { 'opacity': 0.04 } },
  ],
});

let level = 1;
let currentForn = null;
let currentCluster = null;       // cluster del fornitore in L2
let pinnedNodeId = null;  // click su nodo = focus pinnato (hover non resetta)
let activeStato = new Set(['green', 'yellow', 'red']);
let activeFornSet = new Set();   // empty = all
let activeHopSet  = new Set();   // empty = all

function setLegend(items) {
  document.getElementById('legend').innerHTML = items.join(' &nbsp; ');
}
function setMetaCounts(s) {
  document.getElementById('meta-counts').innerHTML = s;
}

// ---------------- L1 -----------------
const HUB_LABELS = { fornitori: 'fornitori', operazioni: 'operazioni', compara: 'compara',
  trasloco: 'trasloco', 'mercato-energetico': 'mercato', distributori: 'distributori',
  bolletta: 'bolletta', contatore: 'contatore', business: 'business', guida: 'guida',
  riscaldamento: 'riscaldamento', climatizzazione: 'climatizzazione', condominio: 'condominio' };
// L1 preset positions: pseudo-root in alto al centro, hub clusters affiancati
// (fornitori a sinistra, operazioni a destra). Sotto ogni hub le madri sono
// disposte in due colonne verticali alternate (left/right) per dare contrasto.
const L1_HUB_SPACING = 620;        // distanza X costante tra hub adiacenti (multi-cluster)
const L1_HUB_Y = -200;
const L1_PSEUDO_ROOT_Y = -480;
const L1_MADRE_COL_OFFSET = 220;   // distanza X madre da hub
const L1_MADRE_ROW_GAP = 70;       // gap verticale tra righe di madri
const L1_MADRE_Y_START = 0;
function renderLevel1() {
  level = 1; currentForn = null; currentCluster = null; pinnedNodeId = null;
  document.getElementById('breadcrumb').style.display = 'none';
  closePanel();

  const els = [];
  els.push({ data: { id: PSEUDO_ROOT_ID, label: '/luce-gas/',
                     color: '#7a72ff', size: 36, kind: 'hp' },
             position: { x: 0, y: L1_PSEUDO_ROOT_Y },
             classes: 'hp' });

  // Hub per cluster, distribuiti uniformemente in orizzontale
  // (con 3 cluster: -OFFSET, 0, +OFFSET; con 2: -OFFSET, +OFFSET).
  const nClusters = CLUSTER_KEYS.length;
  CLUSTER_KEYS.forEach((ck, ci) => {
    const hubId = HUB_IDS[ck];
    if (!hubId) return;
    // Spaziatura costante tra hub (scala con N cluster, no overlap colonne madri).
    const hubX = (ci - (nClusters - 1) / 2) * L1_HUB_SPACING;
    els.push({ data: { id: hubId, label: HUB_LABELS[ck] || ck,
                       color: '#5a52ff', size: 30,
                       kind: 'hub', nodeId: hubId, cluster: ck },
               position: { x: hubX, y: L1_HUB_Y },
               classes: 'hub' });
    els.push({ data: { id: 'e_root_' + hubId,
                       source: PSEUDO_ROOT_ID, target: hubId },
               classes: 'tree' });

    // Madri: alternano col sx / col dx, scendono verticalmente
    const cd = CLUSTERS_DATA[ck];
    cd.fornitori.forEach((f, i) => {
      const m = f.madre_id ? nodesById[f.madre_id] : null;
      if (!m) return;
      const state = f.madre_l1_state || (f.madre_color === 'red' ? 'red' : 'green');
      const sz = nodeSize(m, 14, 5.5, 56, 4);
      let cls;
      if (state === 'red')         cls = 'madre-red';
      else if (state === 'orange') cls = 'madre-orange';
      else if (state === 'yellow') cls = 'madre-yellow';
      else                         cls = 'madre-green';
      const side = (i % 2 === 0) ? -1 : +1;
      const row = Math.floor(i / 2);
      const mx = hubX + side * L1_MADRE_COL_OFFSET;
      const my = L1_MADRE_Y_START + row * L1_MADRE_ROW_GAP;
      els.push({ data: { id: m.id, label: f.fornitore, fornitore: f.fornitore,
                         kind: 'madre', size: sz, color: '#00b67a',
                         nodeId: m.id, madreStato: state, l1State: state,
                         cluster: ck, hop: 1, tipo: null },
                 position: { x: mx, y: my },
                 classes: cls });
      const glow = (state === 'red') ? '#ff2056' : '#00b67a';
      els.push({ data: { id: 'e_hub_' + m.id, source: hubId, target: m.id,
                         glow: glow },
                 classes: 'tree' });
    });
  });

  cy.elements().remove();
  cy.add(els);
  // Preset layout: posizioni gia' impostate sopra (pseudo-root top, hub sx/dx,
  // madri in 2 colonne verticali alternate sotto ogni hub).
  cy.layout({ name: 'preset', animate: true, animationDuration: 350 }).run();
  setTimeout(() => cy.fit(undefined, 40), 360);

  // Counts per L1 state (somma fra tutti i cluster)
  const stateCounts = { red:0, green:0, yellow:0, orange:0 };
  let totMadri = 0, totSotto = 0;
  CLUSTER_KEYS.forEach(ck => {
    const cd = CLUSTERS_DATA[ck];
    cd.fornitori.forEach(f => {
      const s = f.madre_l1_state || (f.madre_color === 'red' ? 'red' : 'green');
      if (stateCounts[s] !== undefined) stateCounts[s]++;
    });
    totMadri += cd.meta.n_madri || 0;
    totSotto += cd.meta.n_sottopagine || 0;
  });
  setLegend([
    '<span style="color:#ff2056">●</span> madre non hub-linkata',
    '<span style="color:#ff7a1a">●</span> hub-linkata · ≤50% figlie linkate',
    '<span style="color:#ffc940">●</span> hub-linkata · &gt;50% figlie linkate',
    '<span style="color:#00b67a">●</span> hub-linkata · 100% figlie linkate',
  ]);
  setMetaCounts(
    `${totMadri} madri · ` +
    `<span style="color:#00b67a">●</span>${stateCounts.green} ` +
    `<span style="color:#ffc940">●</span>${stateCounts.yellow} ` +
    `<span style="color:#ff7a1a">●</span>${stateCounts.orange} ` +
    `<span style="color:#ff2056">●</span>${stateCounts.red} · ` +
    `${totSotto} sottopagine`
  );
  applyFilters();
}

// ---------------- L2 -----------------
function renderLevel2(forn, cluster) {
  level = 2; currentForn = forn; currentCluster = cluster; pinnedNodeId = null;
  document.getElementById('breadcrumb').style.display = 'inline-block';
  closePanel();

  const group = nodesByForn[cluster + '::' + forn] || [];
  if (!group.length) { renderLevel1(); return; }
  const groupIds = new Set(group.map(n => n.id));
  const madre = group.find(n => n.role === 'madre');

  // Scala dimensione sottopagine in funzione della densità del fornitore.
  // Fornitori grossi (Enel 60+ pagine) ricevono base più alta + cap più alto
  // così i pallini restano leggibili a colpo d'occhio.
  const nSotto = group.filter(n => n.role !== 'madre').length;
  const densityBoost = Math.min(8, Math.floor(nSotto / 10));   // 0..8
  const subBase = 14 + densityBoost;       // 14..22
  const subScale = 4.0 + densityBoost * 0.2;
  const subMax = 44 + densityBoost * 2;    // 44..60

  const els = [];
  group.forEach(n => {
    let sz;
    if (n.role === 'madre') { sz = nodeSize(n, 28, 5.5, 64, 4); }
    else { sz = nodeSize(n, subBase, subScale, subMax, 3); }
    let lbl;
    if (n.role === 'madre') { lbl = forn; }
    else if (n.hop > 2) { lbl = shortLabel(n.url); }  // hop>2 → mostra slug, non tipo
    else { lbl = n.tipo || shortLabel(n.url); }
    const fill = (n.role === 'madre') ? '#5a52ff' : statColor(n.color);
    els.push({ data: {
      id: n.id, label: lbl, color: fill, size: sz,
      kind: 'node', nodeId: n.id, fornitore: forn, tipo: n.tipo,
      stato: n.color, hop: n.hop, role: n.role,
    }, classes: n.role === 'madre' ? 'hub' : '' });
  });

  // Tree edges strict URL path hierarchy: parent diretto -> figlio.
  // Edge tipo "madre skip-link to deep" (caso giallo) NON disegnata come tree
  // edge: viene segnalata dal colore del nodo (giallo).
  const urlToId = {};
  group.forEach(n => { urlToId[n.url.replace(/\/$/, '')] = n.id; });
  group.forEach(n => {
    if (n.role === 'madre') return;
    const parentUrl = (n.direct_parent_url || '').replace(/\/$/, '');
    const parentId = urlToId[parentUrl];
    if (!parentId) return;
    const glow = statColor(n.color);
    els.push({ data: { id: 'e_' + parentId + '_' + n.id,
                       source: parentId, target: n.id, glow: glow },
               classes: 'tree' });
  });

  cy.elements().remove();
  cy.add(els);
  // L2 cascata top-down: madre in alto, sottopagine ramificano in basso
  // seguendo gerarchia URL path (madre -> /x/ -> /x/y/ -> ...).
  // nodeSep adattivo: fornitori densi (Enel-like) hanno bisogno di più aria.
  const ns = Math.max(28, Math.min(48, 28 + densityBoost * 2));
  const rs = Math.max(100, Math.min(160, 100 + densityBoost * 6));
  cy.layout({ name: 'dagre', rankDir: 'TB', nodeSep: ns, rankSep: rs,
              animate: true, animationDuration: 350 }).run();
  setTimeout(() => cy.fit(undefined, 40), 360);

  const reds = group.filter(n => n.color === 'red').length;
  const yellows = group.filter(n => n.color === 'yellow').length;
  setLegend([
    '<span style="color:#00b67a">●</span> linkata dal parent diretto',
    '<span style="color:#ffc940">●</span> solo dalla madre (skip intermedio)',
    '<span style="color:#ff2056">●</span> non linkata',
    '<span class="k">hover = neuroni</span>',
  ]);
  setMetaCounts(
    `<b>${forn}</b> · ${group.length - 1} sottopagine · ` +
    `${yellows} gialle · ${reds} rosse`
  );
  applyFilters();
}

// --------------- Neural hover ---------------
function neuralFocus(node) {
  const nb = node.neighborhood().union(node);
  cy.batch(() => {
    cy.nodes().addClass('dimmed').removeClass('focus neighbor');
    cy.edges().addClass('dimmed').removeClass('lit');
    nb.nodes().removeClass('dimmed');
    nb.nodes().forEach(n => {
      if (n.id() !== node.id()) { n.addClass('neighbor'); }
    });
    node.addClass('focus');
    node.connectedEdges().removeClass('dimmed').addClass('lit');
  });
}
function neuralReset() {
  cy.batch(() => {
    cy.nodes().removeClass('dimmed focus neighbor');
    cy.edges().removeClass('dimmed lit');
  });
}

cy.on('mouseover', 'node', evt => {
  if (pinnedNodeId) return;  // focus pinnato: hover non interferisce
  neuralFocus(evt.target);
});
cy.on('mouseout', 'node', () => {
  if (pinnedNodeId) return;
  neuralReset();
});

cy.on('tap', 'node', evt => {
  const d = evt.target.data();
  if (level === 1 && d.kind === 'madre') {
    // Drill-down L2 + apre panel auto sulla madre (con summary violations).
    pinnedNodeId = null;
    renderLevel2(d.fornitore, d.cluster);
    const madreNode = nodesById[d.nodeId];
    if (madreNode) {
      setTimeout(() => {
        const target = cy.getElementById(madreNode.id);
        if (target.nonempty()) {
          pinnedNodeId = madreNode.id;
          neuralFocus(target);
        }
        showPanel(madreNode);
      }, 380);
    }
    return;
  }
  // Pin focus su questo nodo
  pinnedNodeId = evt.target.id();
  neuralFocus(evt.target);
  if (d.nodeId && nodesById[d.nodeId]) {
    showPanel(nodesById[d.nodeId]);
  }
});
cy.on('tap', evt => {
  if (evt.target === cy) {
    pinnedNodeId = null;
    closePanel();
    neuralReset();
  }
});

document.getElementById('breadcrumb').onclick = renderLevel1;

// --------------- Pannello pagina ---------------
function closePanel() {
  const p = document.getElementById('panel');
  pinnedNodeId = null;
  neuralReset();
  if (!p.classList.contains('open')) return;
  p.classList.remove('open');
  setTimeout(() => cy.resize(), 200);
}
function showPanel(n) {
  // Cluster del nodo: usa _cluster annotato in rebuild.
  const ck = n._cluster || (n.url && (n.url.indexOf('/operazioni/') > -1 ? 'operazioni' : 'fornitori'));
  const clusterEdges = (CLUSTERS_DATA[ck] && CLUSTERS_DATA[ck].edges) || [];
  const links_in_ids = clusterEdges.filter(e => e.to_id === n.id).map(e => e.from_id);
  const links_out_ids = clusterEdges.filter(e => e.from_id === n.id).map(e => e.to_id);
  const linksInIntra = [];
  const linksInHub = [];
  links_in_ids.forEach(srcId => {
    const src = nodesById[srcId];
    if (!src) return;
    if (src.role === 'cluster_root') { linksInHub.push(src); }
    else { linksInIntra.push(src); }
  });
  const linksOutNodes = links_out_ids.map(id => nodesById[id]).filter(Boolean);
  const totalIn = n.links_in || 0;
  const knownIn = links_in_ids.length;
  const externalCount = Math.max(0, totalIn - knownIn);

  let pageTitle;
  if (n.role === 'cluster_root') { pageTitle = 'fornitori (hub)'; }
  else if (n.role === 'madre') { pageTitle = n.fornitore; }
  else if (n.hop > 2) { pageTitle = shortLabel(n.url); }
  else { pageTitle = n.tipo || shortLabel(n.url); }
  let html = '<div class="row"><h2>' + pageTitle + '</h2>' +
             '<span style="font-weight:700;color:' + statColor(n.color) +
             '">' + (n.color || '').toUpperCase() + '</span></div>';
  html += '<div class="k" style="margin-bottom:8px;font-size:11px">' + n.url + '</div>';
  html += '<div class="row"><span class="k">Role</span><span>' + n.role + '</span></div>';
  html += '<div class="row"><span class="k">Hop</span><span>' + n.hop + '</span></div>';
  html += '<div class="row"><span class="k">Tipo</span><span>' + (n.tipo || '—') + '</span></div>';
  html += '<div class="row"><span class="k">Fornitore</span><span>' + (n.fornitore || '—') + '</span></div>';
  if (n.role === 'sottopagina') {
    html += '<div class="row"><span class="k">Linkata dalla madre</span><span>' +
            (n.linked_from_madre === true ? '✓' : '✗') + '</span></div>';
    if (n.hop > 2) {
      html += '<div class="row"><span class="k">Linkata dal parent diretto</span><span>' +
              (n.linked_from_parent === true ? '✓' : '✗') + '</span></div>';
    }
  }
  if (n.role === 'madre') {
    html += '<div class="row"><span class="k">Linkata dall\'hub</span><span>' +
            (n.linked_from_hub === true ? '✓' : '✗') + '</span></div>';
  }
  html += '<div class="row"><span class="k">Links in / out</span><span>' +
          n.links_in + ' / ' + n.links_out + '</span></div>';
  html += '<div class="row"><span class="k">Flag</span><span>' +
          (n.flags.length ? n.flags.join(', ') : '—') + '</span></div>';

  // Summary depth-schema (solo per madre): elenco sottopagine che non rispettano
  // gerarchia URL (parent diretto non le linka, o madre stessa non linka hop=2).
  const fornKey = n._cluster ? (n._cluster + '::' + n.fornitore) : n.fornitore;
  if (n.role === 'madre' && fornById[fornKey]) {
    const f = fornById[fornKey];
    const viols = f.depth_violations || [];
    const stateLbl = {
      red:    'rosso · madre non hub-linkata',
      green:  'verde · 100% figlie linkate',
      yellow: 'giallo · >50% figlie linkate',
      orange: 'arancione · ≤50% figlie linkate',
    }[f.madre_l1_state || ''] || f.madre_l1_state || '—';
    html += '<div class="sec-label">DEPTH SCHEMA</div>';
    html += '<div class="row"><span class="k">Stato L1</span><span>' + stateLbl + '</span></div>';
    html += '<div class="row"><span class="k">Figlie ok / totali</span><span>' +
            f.n_linked_ok + ' / ' + f.n_sottopagine +
            ' (' + f.pct_linked_ok + '%)</span></div>';
    html += '<div class="row"><span class="k">Violazioni</span><span>' +
            f.n_violations + '</span></div>';
    if (viols.length) {
      html += '<div class="sec-label">PAGINE FUORI SCHEMA (' + viols.length + ')</div>';
      viols.slice(0, 50).forEach(v => {
        const lbl = (v.tipo ? v.tipo + ' · ' : '') + shortLabel(v.url) +
                    ' <span class="k">[h' + v.hop + ' — ' + v.reason + ']</span>';
        html += '<div class="lk-line"><span class="pill red-label">!</span>' +
                '<span class="lk-clickable" data-jump="' + v.id + '">' + lbl + '</span></div>';
      });
      if (viols.length > 50) {
        html += '<div class="k">+ ' + (viols.length - 50) + ' altre…</div>';
      }
    }
  }

  html += '<div class="sec-label">LINKS IN ENTRATA (intra-cluster · ' +
          linksInIntra.length + ')</div>';
  if (!linksInIntra.length && !linksInHub.length) {
    html += '<div class="k">Nessun link intra-cluster.</div>';
  } else {
    linksInHub.forEach(s => {
      html += '<div class="lk-line hub"><span class="pill">hub</span>' +
              '<span class="lk-clickable" data-jump="' + s.id + '">/fornitori-energia-elettrica/</span></div>';
    });
    linksInIntra.slice(0, 30).forEach(s => {
      const label = shortLabel(s.url) + (s.fornitore ? ' (' + s.fornitore + ')' : '');
      html += '<div class="lk-line intra"><span class="pill">intra</span>' +
              '<span class="lk-clickable" data-jump="' + s.id + '">' + label + '</span></div>';
    });
    if (linksInIntra.length > 30) {
      html += '<div class="k">+ ' + (linksInIntra.length - 30) + ' altri intra…</div>';
    }
  }
  if (externalCount > 0) {
    html += '<div class="sec-label">FUORI CLUSTER (' + externalCount + ')</div>';
    html += '<div class="k">' + externalCount + ' link da pagine fuori dal cluster ' +
            ck + ' (non visualizzati nel tree).</div>';
  }

  // LINKS OUT intra-cluster (target visibili nel viz)
  if (linksOutNodes.length > 0) {
    html += '<div class="sec-label">LINKS IN USCITA (intra-cluster · ' +
            linksOutNodes.length + ')</div>';
    linksOutNodes.slice(0, 30).forEach(t => {
      const label = shortLabel(t.url) + (t.fornitore ? ' (' + t.fornitore + ')' : '');
      html += '<div class="lk-line intra"><span class="pill">intra</span>' +
              '<span class="lk-clickable" data-jump="' + t.id + '">' + label + '</span></div>';
    });
    if (linksOutNodes.length > 30) {
      html += '<div class="k">+ ' + (linksOutNodes.length - 30) + ' altri intra…</div>';
    }
  }
  const linksOutExternalCount = Math.max(0, (n.links_out || 0) - linksOutNodes.length);
  if (linksOutExternalCount > 0) {
    html += '<div class="sec-label">USCITE FUORI CLUSTER (' + linksOutExternalCount + ')</div>';
    html += '<div class="k">' + linksOutExternalCount + ' link verso pagine fuori dal cluster ' +
            ck + '.</div>';
  }

  const panel = document.getElementById('panel');
  document.getElementById('panel-body').innerHTML = html;
  const wasOpen = panel.classList.contains('open');
  panel.classList.add('open');
  if (!wasOpen) { setTimeout(() => cy.resize(), 200); }

  panel.querySelectorAll('[data-jump]').forEach(el => {
    el.addEventListener('click', () => {
      const targetId = el.getAttribute('data-jump');
      const target = cy.getElementById(targetId);
      if (target.nonempty()) { neuralFocus(target); }
    });
  });
}
document.getElementById('panel-close').onclick = closePanel;

// --------------- Filtri sidebar ---------------
function buildSidebar() {
  // Stato chips
  document.querySelectorAll('.chip[data-stato]').forEach(chip => {
    chip.addEventListener('click', () => {
      const s = chip.getAttribute('data-stato');
      if (activeStato.has(s)) {
        if (activeStato.size === 1) { return; } // sempre almeno 1 attivo
        activeStato.delete(s); chip.classList.remove('active');
      } else { activeStato.add(s); chip.classList.add('active'); }
      applyFilters();
    });
  });

  // Fornitore checklist: union di tutti i cluster, label prefisso cluster
  const fornList = document.getElementById('forn-list');
  const allForn = [];
  CLUSTER_KEYS.forEach(ck => {
    CLUSTERS_DATA[ck].fornitori.forEach(f => {
      allForn.push({ name: f.fornitore, cluster: ck });
    });
  });
  allForn.sort((a, b) => a.name.localeCompare(b.name));
  allForn.forEach(f => {
    const id = 'cb-f-' + f.cluster + '-' + f.name;
    const lbl = f.name + ' <span class="k">[' + f.cluster + ']</span>';
    fornList.insertAdjacentHTML('beforeend',
      '<label><input type="checkbox" id="' + id + '" data-forn="' + f.name +
      '">' + lbl + '</label>');
  });
  fornList.addEventListener('change', evt => {
    const cb = evt.target;
    if (!cb.dataset.forn) return;
    const f = cb.dataset.forn;
    if (cb.checked) { activeFornSet.add(f); } else { activeFornSet.delete(f); }
    applyFilters();
  });
  document.getElementById('forn-search').addEventListener('input', evt => {
    const q = evt.target.value.toLowerCase();
    fornList.querySelectorAll('label').forEach(lab => {
      lab.style.display = lab.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });

  // Hop
  const hopRow = document.getElementById('hop-row');
  ['1','2','3','3+'].forEach(h => {
    hopRow.insertAdjacentHTML('beforeend',
      '<span class="chip" data-hop="' + h + '">' + h + '</span>');
  });
  hopRow.addEventListener('click', evt => {
    const chip = evt.target.closest('.chip[data-hop]');
    if (!chip) return;
    const h = chip.getAttribute('data-hop');
    if (activeHopSet.has(h)) { activeHopSet.delete(h); chip.classList.remove('active'); }
    else { activeHopSet.add(h); chip.classList.add('active'); }
    applyFilters();
  });

  document.getElementById('reset-filters').addEventListener('click', () => {
    activeStato = new Set(['green','yellow','red']);
    activeFornSet.clear(); activeHopSet.clear();
    document.querySelectorAll('.chip[data-stato]').forEach(c => c.classList.add('active'));
    document.querySelectorAll('#forn-list input').forEach(cb => cb.checked = false);
    document.querySelectorAll('.chip[data-hop]').forEach(c => c.classList.remove('active'));
    applyFilters();
  });
}

function nodeMatches(d) {
  // Sempre mostra pseudo-root + hub
  if (d.kind === 'hp' || d.kind === 'hub') return true;
  const n = d.nodeId ? nodesById[d.nodeId] : null;
  if (!n) return true;
  // In L2 madre sempre visibile (focal point della cascata)
  if (level === 2 && n.role === 'madre') return true;
  // Stato
  if (n.color !== 'purple' && !activeStato.has(n.color)) return false;
  // Fornitore
  if (activeFornSet.size > 0 && (!n.fornitore || !activeFornSet.has(n.fornitore))) return false;
  // Hop
  if (activeHopSet.size > 0) {
    const h = n.hop;
    const tag = h <= 2 ? String(h) : (h === 3 ? '3' : '3+');
    if (!activeHopSet.has(tag)) return false;
  }
  return true;
}

function applyFilters() {
  cy.batch(() => {
    cy.nodes().forEach(node => {
      const d = node.data();
      node.toggleClass('hidden', !nodeMatches(d));
    });
    cy.edges().forEach(edge => {
      const s = edge.source(), t = edge.target();
      const visible = !s.hasClass('hidden') && !t.hasClass('hidden');
      edge.toggleClass('hidden', !visible);
    });
  });
}

// --------------- Search globale (multi-cluster) ---------------
document.getElementById('search').addEventListener('keydown', evt => {
  if (evt.key !== 'Enter') { return; }
  const q = evt.target.value.trim().toLowerCase();
  if (!q) { return; }
  let hit = null;
  for (const ck of CLUSTER_KEYS) {
    hit = CLUSTERS_DATA[ck].nodes.find(n =>
      (n.url && n.url.toLowerCase().includes(q)) ||
      (n.fornitore && n.fornitore.toLowerCase().includes(q)) ||
      (n.tipo && n.tipo.toLowerCase().includes(q)));
    if (hit) break;
  }
  if (!hit) { return; }
  const hck = hit._cluster;
  if (hit.role === 'sottopagina' && hit.fornitore &&
      (level === 1 || currentForn !== hit.fornitore || currentCluster !== hck)) {
    renderLevel2(hit.fornitore, hck);
    setTimeout(() => focusOnHit(hit), 380);
  } else if (hit.role === 'madre' && (level === 1 ||
             currentForn !== hit.fornitore || currentCluster !== hck)) {
    renderLevel2(hit.fornitore, hck);
    setTimeout(() => focusOnHit(hit), 380);
  } else {
    focusOnHit(hit);
  }
});
function focusOnHit(hit) {
  const target = cy.getElementById(hit.id);
  if (target.nonempty()) {
    neuralFocus(target);
    cy.animate({ center: { eles: target }, zoom: 1.4 }, { duration: 350 });
    showPanel(hit);
  }
}

// =================== Knowledge Graph view ===================
// Render flat: tutte entità (Fornitori + Concetti) + tutte pagine con ≥1 edge KG.
// Click su entità o pagina = neural focus + panel dettaglio.
// Filtri: type (fornitore/concetto) + signal (link/mention) + min_count MENTION.

let kgActiveType = new Set(['fornitore', 'concetto']);
let kgActiveSignal = new Set(['link', 'mention']);
let kgMinMention = 2;
let kgPinnedEntId = null;

const KG_PAGES_BY_ID = {};  // page_id → node from any cluster (for label/cluster_l2)
// Costruisci union pagine da tutti i cluster + inventory (fallback per pagine
// fuori-cluster). Per pagine non in cluster, costruisci nodo minimo dall'edge.
CLUSTER_KEYS.forEach(ck => {
  CLUSTERS_DATA[ck].nodes.forEach(n => {
    KG_PAGES_BY_ID[n.id] = n;
  });
});

function kgPageLabel(pid) {
  const n = KG_PAGES_BY_ID[pid];
  if (n) {
    return shortLabel(n.url);
  }
  return String(pid);
}
function kgPageClusterL2(pid) {
  const n = KG_PAGES_BY_ID[pid];
  if (!n) return null;
  // Deriva cluster_l2 dal url se non disponibile (compat con cluster maps che
  // non hanno cluster_l2 nel node).
  const m = n.url.match(/\/luce-gas\/([^\/]+)\//);
  return m ? m[1] : null;
}
function kgPageColor(pid) {
  const c = kgPageClusterL2(pid);
  if (c === 'fornitori-energia-elettrica') return '#1f8e60';
  if (c === 'compara') return '#7a72ff';
  if (c === 'operazioni') return '#3a5fc8';
  return '#5a5d6e';
}

function kgVisibleEdges() {
  return KG_DATA.edges.filter(e => {
    if (!kgActiveSignal.has(e.signal)) return false;
    if (e.signal === 'mention' && e.count < kgMinMention) return false;
    const ent = KG_ENT_BY_ID[e.entity_id];
    if (!ent || !kgActiveType.has(ent.type)) return false;
    return true;
  });
}

const KG_ENT_BY_ID = {};
KG_DATA.entities.forEach(e => { KG_ENT_BY_ID[e.id] = e; });

function renderKG() {
  level = 0; currentForn = null; currentCluster = null; pinnedNodeId = null;
  document.getElementById('breadcrumb').style.display = 'none';
  closePanel();

  const edges = kgVisibleEdges();
  const connectedPages = new Set();
  const usedEntities = new Set();
  edges.forEach(e => {
    connectedPages.add(e.page_id);
    usedEntities.add(e.entity_id);
  });

  const els = [];
  // Entità: nodi grandi colorati per tipo
  KG_DATA.entities.forEach(ent => {
    if (!kgActiveType.has(ent.type)) return;
    if (!usedEntities.has(ent.id)) return;
    const fill = ent.type === 'fornitore' ? '#00b67a' : '#2ad4ce';
    els.push({ data: {
      id: ent.id, label: ent.label, color: fill, size: 28,
      kind: 'kg-entity', entType: ent.type, entId: ent.id,
    }, classes: 'kg-ent' });
  });
  // Pagine: dot piccolo
  connectedPages.forEach(pid => {
    const fill = kgPageColor(pid);
    els.push({ data: {
      id: 'kgp_' + pid, label: kgPageLabel(pid), color: fill, size: 10,
      kind: 'kg-page', pageId: pid,
    }, classes: 'kg-page' });
  });
  // Edge: page → entity
  edges.forEach((e, idx) => {
    const glow = e.signal === 'link' ? '#a59bff' : '#ffc940';
    const w = e.signal === 'mention'
      ? Math.min(4, 1 + Math.log2(e.count))
      : 1.6;
    els.push({ data: {
      id: 'kge_' + idx,
      source: 'kgp_' + e.page_id, target: e.entity_id,
      glow: glow, signal: e.signal, count: e.count,
      ewidth: w,
    }, classes: 'kg-edge kg-edge-' + e.signal });
  });

  cy.elements().remove();
  cy.add(els);

  cy.style().selector('node.kg-page').style({
    'background-color': 'data(color)',
    'label': '',  // pagine senza label fissa, mostrate solo on focus
    'width': 'data(size)', 'height': 'data(size)',
    'border-width': 0,
  }).update();
  cy.style().selector('node.kg-ent').style({
    'background-color': 'data(color)',
    'label': 'data(label)',
    'font-size': '11px',
    'font-weight': 'bold',
    'color': '#fff',
    'text-margin-y': '-14px',
    'width': 'data(size)', 'height': 'data(size)',
    'border-width': 0,
  }).update();
  cy.style().selector('edge.kg-edge').style({
    'width': 'data(ewidth)',
    'line-color': 'data(glow)',
    'target-arrow-color': 'data(glow)',
    'target-arrow-shape': 'triangle',
    'curve-style': 'bezier',
    'arrow-scale': 0.5,
    'opacity': 0.15,
  }).update();
  cy.style().selector('edge.kg-edge-mention').style({
    'line-style': 'dashed',
  }).update();

  cy.layout({
    name: 'cose',
    animate: false,
    nodeRepulsion: 8000,
    idealEdgeLength: 90,
    edgeElasticity: 100,
    gravity: 0.4,
    numIter: 800,
    randomize: true,
  }).run();
  setTimeout(() => cy.fit(undefined, 40), 100);

  setLegend([
    '<span style="color:#00b67a">●</span> Fornitore',
    '<span style="color:#2ad4ce">●</span> Concetto',
    '<span style="color:#a59bff">━</span> LINK',
    '<span style="color:#ffc940">┄</span> MENTION',
  ]);
  setMetaCounts(
    `${usedEntities.size} entità · ${connectedPages.size} pagine · ` +
    `${edges.filter(e=>e.signal==='link').length} LINK + ` +
    `${edges.filter(e=>e.signal==='mention').length} MENTION`
  );

  renderKGEntityList();
}

function renderKGEntityList() {
  const q = (document.getElementById('kg-ent-search').value || '').toLowerCase();
  const list = document.getElementById('kg-entity-list');
  const edges = kgVisibleEdges();
  const countByEnt = {};
  edges.forEach(e => {
    countByEnt[e.entity_id] = (countByEnt[e.entity_id] || 0) + 1;
  });
  const ents = KG_DATA.entities
    .filter(e => kgActiveType.has(e.type))
    .filter(e => !q || e.label.toLowerCase().includes(q))
    .sort((a, b) => (countByEnt[b.id] || 0) - (countByEnt[a.id] || 0));
  list.innerHTML = ents.map(e => {
    const n = countByEnt[e.id] || 0;
    return '<div class="kg-ent-row kg-ent-type-' + e.type +
           '" data-entid="' + e.id + '">' +
           '<span>' + e.label + '</span>' +
           '<span class="ent-meta">' + n + '</span></div>';
  }).join('');
  list.querySelectorAll('.kg-ent-row').forEach(row => {
    row.addEventListener('click', () => {
      const entId = row.getAttribute('data-entid');
      kgPinnedEntId = entId;
      const node = cy.getElementById(entId);
      if (node.nonempty()) {
        neuralFocus(node);
        cy.animate({ center: { eles: node }, zoom: 1.2 }, { duration: 300 });
        showKGEntityPanel(entId);
      }
      document.querySelectorAll('.kg-ent-row').forEach(r => r.classList.remove('active'));
      row.classList.add('active');
    });
  });
}

function showKGEntityPanel(entId) {
  const ent = KG_ENT_BY_ID[entId];
  if (!ent) return;
  const connected = KG_DATA.edges
    .filter(e => e.entity_id === entId)
    .filter(e => kgActiveSignal.has(e.signal))
    .filter(e => e.signal !== 'mention' || e.count >= kgMinMention);
  const byPage = {};
  connected.forEach(e => {
    if (!byPage[e.page_id]) byPage[e.page_id] = { link: 0, mention: 0 };
    byPage[e.page_id][e.signal] = e.count;
  });
  let html = '<div class="row"><h2>' + ent.label + '</h2>' +
             '<span style="font-weight:700;color:' +
             (ent.type === 'fornitore' ? '#00b67a' : '#2ad4ce') + '">' +
             ent.type.toUpperCase() + '</span></div>';
  if (ent.url) {
    html += '<div class="k" style="margin-bottom:8px;font-size:11px">' + ent.url + '</div>';
  }
  html += '<div class="row"><span class="k">Slug</span><span>' + ent.slug + '</span></div>';
  html += '<div class="row"><span class="k">Aliases</span><span>' + ent.aliases.join(', ') + '</span></div>';
  html += '<div class="row"><span class="k">Pagine collegate</span><span>' + Object.keys(byPage).length + '</span></div>';

  // Group pagine per cluster_l2
  const groups = {};
  Object.entries(byPage).forEach(([pid, sig]) => {
    const c = kgPageClusterL2(pid) || '(altro)';
    (groups[c] = groups[c] || []).push({ pid, sig });
  });
  const groupKeys = Object.keys(groups).sort();
  groupKeys.forEach(g => {
    html += '<div class="sec-label">/' + g + '/ (' + groups[g].length + ')</div>';
    groups[g]
      .sort((a, b) => (b.sig.mention + b.sig.link*10) - (a.sig.mention + a.sig.link*10))
      .slice(0, 100)
      .forEach(r => {
        const n = KG_PAGES_BY_ID[r.pid];
        const lbl = n ? shortLabel(n.url) : r.pid;
        const url = n ? n.url : '#';
        const linkBadge = r.sig.link ? '<span class="pill" style="color:#a59bff">LINK</span>' : '';
        const mentBadge = r.sig.mention ? '<span class="pill" style="color:#ffc940">×' + r.sig.mention + '</span>' : '';
        html += '<div class="lk-line"><span class="lk-clickable" data-jumpkgpage="' + r.pid + '">' +
                lbl + '</span> ' + linkBadge + ' ' + mentBadge +
                ' <span class="k" style="font-size:10px">' + url + '</span></div>';
      });
  });

  const panel = document.getElementById('panel');
  document.getElementById('panel-body').innerHTML = html;
  const wasOpen = panel.classList.contains('open');
  panel.classList.add('open');
  if (!wasOpen) { setTimeout(() => cy.resize(), 200); }
  panel.querySelectorAll('[data-jumpkgpage]').forEach(el => {
    el.addEventListener('click', () => {
      const pid = el.getAttribute('data-jumpkgpage');
      const target = cy.getElementById('kgp_' + pid);
      if (target.nonempty()) { neuralFocus(target); }
    });
  });
}

// KG sidebar wiring
document.getElementById('kg-type-row').addEventListener('click', evt => {
  const chip = evt.target.closest('.chip[data-kgtype]');
  if (!chip) return;
  const t = chip.getAttribute('data-kgtype');
  if (kgActiveType.has(t)) {
    if (kgActiveType.size === 1) return;
    kgActiveType.delete(t); chip.classList.remove('active');
  } else { kgActiveType.add(t); chip.classList.add('active'); }
  if (currentView === 'kg') renderKG();
});
document.getElementById('kg-signal-row').addEventListener('click', evt => {
  const chip = evt.target.closest('.chip[data-kgsignal]');
  if (!chip) return;
  const s = chip.getAttribute('data-kgsignal');
  if (kgActiveSignal.has(s)) {
    if (kgActiveSignal.size === 1) return;
    kgActiveSignal.delete(s); chip.classList.remove('active');
  } else { kgActiveSignal.add(s); chip.classList.add('active'); }
  if (currentView === 'kg') renderKG();
});
document.getElementById('kg-min-mention').addEventListener('input', evt => {
  kgMinMention = parseInt(evt.target.value, 10);
  document.getElementById('kg-min-mention-label').textContent = '≥ ' + kgMinMention;
  if (currentView === 'kg') renderKG();
});
document.getElementById('kg-ent-search').addEventListener('input', renderKGEntityList);

// --------------- Overview ---------------
function renderOverview() {
  const pane = document.getElementById('overview-pane');
  const ov = OVERVIEW_DATA;
  if (!ov || !ov.clusters || !ov.clusters.length) {
    pane.innerHTML = '<h2>Overview non disponibile — riesegui 02b_overview.py</h2>';
    return;
  }
  const t = ov.meta.totals || {};
  const card = (cls, n, l) =>
    '<div class="ov-card ' + cls + '"><div class="n">' + (n || 0) +
    '</div><div class="l">' + l + '</div></div>';
  let h = '<h2>Overview problemi Grafo-sito — ' + (ov.meta.n_pages_covered || 0) +
          ' pagine · ' + (ov.meta.n_clusters || 0) + ' cluster · run ' +
          (ov.meta.run_date || '') + '</h2>';
  h += '<div id="ov-totals">' +
    card('orphan', t.orphan, 'Orphan (0 link in entrata)') +
    card('depth',  t.depth_violation, 'Depth-violation') +
    card('broken', t.broken, 'Broken link') +
    card('gap',    t.gap, 'Gap interlinking (MENTION≠LINK)') + '</div>';
  h += '<table class="ov"><thead><tr><th>Cluster</th><th>Pagine</th><th>Orphan</th>' +
       '<th>Depth-viol</th><th>Broken</th><th>Gap</th><th>Tot</th></tr></thead><tbody>';
  const cell = (v, extra) =>
    '<td class="' + (v === 0 ? 'zero ' : '') + (extra || '') + '">' + v + '</td>';
  ov.clusters.forEach(c => {
    h += '<tr data-cluster="' + c.cluster + '"><td>' + c.cluster + '</td><td>' +
      c.n_pages + '</td>' + cell(c.orphan) + cell(c.depth_violation) +
      cell(c.broken) + cell(c.gap) + cell(c.problem_total, 'tot') + '</tr>';
  });
  h += '</tbody></table>';
  pane.innerHTML = h;
  pane.querySelectorAll('tr[data-cluster]').forEach(row => {
    row.addEventListener('click', () => {
      const tab = document.querySelector('.vtab[data-view="cluster"]');
      if (tab) tab.click();
    });
  });
}

// View switcher
let currentView = 'cluster';
document.querySelectorAll('.vtab').forEach(t => {
  t.addEventListener('click', () => {
    const v = t.getAttribute('data-view');
    if (v === currentView) return;
    currentView = v;
    document.querySelectorAll('.vtab').forEach(x => x.classList.toggle('active', x === t));
    document.getElementById('sidebar').style.display = (v === 'cluster') ? '' : 'none';
    document.getElementById('kg-sidebar').style.display = (v === 'kg') ? 'block' : 'none';
    document.getElementById('overview-pane').style.display = (v === 'overview') ? 'block' : 'none';
    document.getElementById('cy').style.display = (v === 'overview') ? 'none' : '';
    setTimeout(() => cy.resize(), 50);
    if (v === 'cluster') renderLevel1();
    else if (v === 'kg') renderKG();
    else renderOverview();
  });
});

// KG click handler (override standard tap when in KG view)
cy.on('tap', 'node.kg-ent', evt => {
  if (currentView !== 'kg') return;
  const entId = evt.target.data('entId');
  kgPinnedEntId = entId;
  neuralFocus(evt.target);
  showKGEntityPanel(entId);
  document.querySelectorAll('.kg-ent-row').forEach(r => {
    r.classList.toggle('active', r.getAttribute('data-entid') === entId);
  });
});

// --------------- Boot ---------------
buildSidebar();
renderLevel1();
</script>
</body>
</html>
"""


def build_viz_html(clusters_data, kg_data=None, overview_data=None):
    """Ritorna l'HTML (single file) viz multi-cluster + tab KG + tab Overview.

    Accetta:
    - dict cluster_name -> cluster_map  (multi-cluster, modalità attuale)
    - cluster_map singolo (back-compat per i test pre-multi-cluster: viene
      wrappato automaticamente come {"fornitori": cluster_map})
    `kg_data` opzionale: knowledge_graph_v2.json caricato. Se None → KG vuoto.
    `overview_data` opzionale: overview_v2.json caricato. Se None → tab vuoto.
    """
    if isinstance(clusters_data, dict) and "nodes" in clusters_data and "fornitori" in clusters_data:
        clusters_data = {"fornitori": clusters_data}
    data_json = json.dumps(clusters_data, ensure_ascii=False).replace("</", "<\\/")
    kg_json = json.dumps(kg_data or {"meta": {}, "entities": [], "edges": []},
                        ensure_ascii=False).replace("</", "<\\/")
    overview_json = json.dumps(overview_data or {"meta": {}, "clusters": [], "detail": {}},
                               ensure_ascii=False).replace("</", "<\\/")
    return (HTML_TEMPLATE
            .replace("__DATA_JSON__", data_json)
            .replace("__KG_JSON__", kg_json)
            .replace("__OVERVIEW_JSON__", overview_json))


def _serve(viz_dir, filename, start_port=8787):
    """Avvia http.server e apre il browser. Incrementa porta se occupata."""
    import http.server
    import os
    import socket
    import threading
    import webbrowser

    os.chdir(viz_dir)
    port = start_port
    for _ in range(10):
        try:
            httpd = http.server.HTTPServer(("", port), http.server.SimpleHTTPRequestHandler)
            break
        except OSError as exc:
            if exc.errno not in (48, 98):  # macOS/Linux EADDRINUSE
                raise
            print(f"  porta {port} occupata, provo {port + 1}...", file=sys.stderr)
            port += 1
    else:
        print("  ERRORE: nessuna porta libera 8787-8796.", file=sys.stderr)
        return

    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    url = f"http://localhost:{port}/{filename}"
    print(f"  -> {url}")
    webbrowser.open(url)
    try:
        input("  Premi ENTER per uscire...\n")
    except (EOFError, KeyboardInterrupt):
        pass
    httpd.shutdown()


def main():
    print("Step 03 — viz")
    clusters_data = {}
    for name in CLUSTERS:
        path = DATA_DIR / f"{name}_map_v2.json"
        if not path.exists():
            print(f"ERRORE: data/{name}_map_v2.json mancante — riesegui lo step 01.",
                  file=sys.stderr)
            sys.exit(1)
        clusters_data[name] = load_json(path)
        m = clusters_data[name]["meta"]
        print(f"  cluster {name}: {m['n_nodes']} nodi, {m['n_madri']} madri")
    kg_path = DATA_DIR / KG_FILE
    if kg_path.exists():
        kg_data = load_json(kg_path)
        km = kg_data.get("meta", {})
        print(f"  KG: {km.get('n_entities', 0)} entità, "
              f"{km.get('n_link_edges', 0)} LINK + {km.get('n_mention_edges', 0)} MENTION")
    else:
        kg_data = None
        print(f"  KG: data/{KG_FILE} mancante — tab Knowledge Graph vuota.",
              file=sys.stderr)
    ov_path = DATA_DIR / OVERVIEW_FILE
    if ov_path.exists():
        overview_data = load_json(ov_path)
        ot = overview_data.get("meta", {}).get("totals", {})
        print(f"  Overview: orphan {ot.get('orphan', 0)} · "
              f"depth-viol {ot.get('depth_violation', 0)} · "
              f"broken {ot.get('broken', 0)} · gap {ot.get('gap', 0)}")
    else:
        overview_data = None
        print(f"  Overview: data/{OVERVIEW_FILE} mancante — tab Overview vuota. "
              f"Riesegui 02b_overview.py.", file=sys.stderr)
    html = build_viz_html(clusters_data, kg_data, overview_data)
    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "entity_graph_v2.html"
    out.write_text(html, encoding="utf-8")
    print(f"  -> {out}")
    # Mantieni alias storico per compat link esistenti
    alias = VIZ_DIR / "fornitori_graph_v2.html"
    alias.write_text(html, encoding="utf-8")
    print(f"  -> {alias} (alias)")
    if "--serve" in sys.argv:
        _serve(VIZ_DIR, out.name)


if __name__ == "__main__":
    main()
