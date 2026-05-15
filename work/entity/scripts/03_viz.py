"""Step 03 — viz dagre 2 livelli del grafo fornitori.

L1: HP pseudo-root -> hub -> madri (gradiente subtree_health, bordo rosso se madre
non linkata dall'hub).
L2: click su madre -> sottoalbero madre + sottopagine (verde/rosso).
Layout: dagre bottom-up. Neural hover: hover nodo -> neighbors evidenziati,
edge visibili solo durante hover. Filtri sidebar destra (stato/fornitore/tipo/hop).
Pannello pagina inferiore con dettagli e links_in. Dark mode papernest.

Input:  data/fornitori_map_v2.json
Output: viz/fornitori_graph_v2.html  (single file, CDN: cytoscape + dagre)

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
  <span id="brand">papernest entity · fornitori</span>
  <span id="breadcrumb">← fornitori</span>
  <input id="search" placeholder="Cerca pagina o fornitore (Enter)">
  <span id="meta-counts"></span>
</div>
<div id="main">
  <div id="canvas-col">
    <div id="cy"><div class="legend" id="legend"></div></div>
    <div id="panel"><span id="panel-close">×</span><div id="panel-body"></div></div>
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

    <div class="sec-label">Tipo sottopagina</div>
    <input class="search-mini" id="tipo-search" placeholder="cerca tipo…">
    <div class="checklist" id="tipo-list"></div>

    <div class="sec-label">Hop</div>
    <div class="filter-row" id="hop-row"></div>

    <button id="reset-filters">Reset filtri</button>
  </div>
</div>
<script>
const DATA = __DATA_JSON__;

const nodesById = {};
DATA.nodes.forEach(n => { nodesById[n.id] = n; });
const fornById = {};
DATA.fornitori.forEach(f => { fornById[f.fornitore] = f; });
const nodesByForn = {};
DATA.nodes.forEach(n => {
  if (n.fornitore) { (nodesByForn[n.fornitore] = nodesByForn[n.fornitore] || []).push(n); }
});

// PREFIX hub URL (cluster_root) — usato per identificare la madre/hub.
const HUB_URL = 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/';
const hubNode = DATA.nodes.find(n => n.role === 'cluster_root');
const HUB_ID = hubNode ? hubNode.id : null;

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
    { selector: 'node.madre-red-border', style: {
        'border-width': 2, 'border-color': '#ff2056' } },
    { selector: 'node.focus', style: {
        'border-width': 3, 'border-color': '#fff' } },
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
let pinnedNodeId = null;  // click su nodo = focus pinnato (hover non resetta)
let activeStato = new Set(['green', 'yellow', 'red']);
let activeFornSet = new Set();   // empty = all
let activeTipoSet = new Set();   // empty = all
let activeHopSet  = new Set();   // empty = all

function setLegend(items) {
  document.getElementById('legend').innerHTML = items.join(' &nbsp; ');
}
function setMetaCounts(s) {
  document.getElementById('meta-counts').innerHTML = s;
}

// ---------------- L1 -----------------
function renderLevel1() {
  level = 1; currentForn = null; pinnedNodeId = null;
  document.getElementById('breadcrumb').style.display = 'none';
  closePanel();

  const els = [];
  els.push({ data: { id: 'hp-synthetic', label: 'papernest.it',
                     color: '#7a72ff', size: 32, kind: 'hp' },
             classes: 'hp' });

  if (HUB_ID) {
    els.push({ data: { id: HUB_ID, label: 'fornitori', color: '#5a52ff',
                       size: 26, kind: 'hub', nodeId: HUB_ID },
               classes: 'hub' });
    els.push({ data: { id: 'e_hp_hub', source: 'hp-synthetic', target: HUB_ID },
               classes: 'tree' });
  }

  DATA.fornitori.forEach(f => {
    const m = f.madre_id ? nodesById[f.madre_id] : null;
    if (!m) return;
    const isRed = (f.madre_color === 'red');
    const fillColor = healthColor(f.subtree_health);
    // Madri L1: size scala aggressiva con subtree (più offerte/sottopagine = pallino più grande)
    const sz = nodeSize(m, 14, 5.5, 56, 4);
    els.push({ data: { id: m.id, label: f.fornitore, fornitore: f.fornitore,
                       kind: 'madre', color: fillColor, size: sz,
                       nodeId: m.id, madreStato: f.madre_color,
                       hop: 1, tipo: null },
               classes: isRed ? 'madre-red-border' : '' });
    if (HUB_ID) {
      els.push({ data: { id: 'e_hub_' + m.id, source: HUB_ID, target: m.id,
                         glow: isRed ? '#ff2056' : '#00b67a' },
                 classes: 'tree' });
    }
  });

  cy.elements().remove();
  cy.add(els);
  cy.layout({ name: 'dagre', rankDir: 'BT', nodeSep: 20, rankSep: 60,
              animate: true, animationDuration: 350 }).run();
  setTimeout(() => cy.fit(undefined, 40), 360);

  setLegend([
    '<span style="color:#00b67a">●</span> sottoalbero sano',
    '<span style="color:#ff2056">●</span> molte sottopagine rosse',
    '<span style="color:#ff6b8a">○ bordo rosso</span> = madre non linkata dall\'hub',
  ]);
  setMetaCounts(
    `${DATA.meta.n_madri} madri · ${DATA.meta.n_madri_green || 0} verdi / ` +
    `${DATA.meta.n_madri_red || 0} rosse · ${DATA.meta.n_sottopagine} sottopagine`
  );
  applyFilters();
}

// ---------------- L2 -----------------
function renderLevel2(forn) {
  level = 2; currentForn = forn; pinnedNodeId = null;
  document.getElementById('breadcrumb').style.display = 'inline-block';
  closePanel();

  const group = nodesByForn[forn] || [];
  if (!group.length) { renderLevel1(); return; }
  const groupIds = new Set(group.map(n => n.id));
  const madre = group.find(n => n.role === 'madre');

  const els = [];
  group.forEach(n => {
    let sz;
    if (n.role === 'madre') { sz = nodeSize(n, 24, 5.0, 58, 4); }
    else { sz = nodeSize(n, 9, 3.5, 34, 3); }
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
  cy.layout({ name: 'dagre', rankDir: 'TB', nodeSep: 28, rankSep: 90,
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
    pinnedNodeId = null;  // drill-down resetta pin
    renderLevel2(d.fornitore); return;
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
  const links_in_ids = DATA.edges.filter(e => e.to_id === n.id).map(e => e.from_id);
  const linksInIntra = [];
  const linksInHub = [];
  links_in_ids.forEach(srcId => {
    const src = nodesById[srcId];
    if (!src) return;
    if (src.role === 'cluster_root') { linksInHub.push(src); }
    else { linksInIntra.push(src); }
  });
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
            'fornitori (non visualizzati nel tree).</div>';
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

  // Fornitore checklist
  const fornList = document.getElementById('forn-list');
  const forniSorted = DATA.fornitori.map(f => f.fornitore).sort();
  forniSorted.forEach(f => {
    const id = 'cb-f-' + f;
    fornList.insertAdjacentHTML('beforeend',
      '<label><input type="checkbox" id="' + id + '" data-forn="' + f + '">' + f + '</label>');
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

  // Tipo checklist
  const tipoList = document.getElementById('tipo-list');
  const tipi = [...new Set(DATA.nodes.map(n => n.tipo).filter(Boolean))].sort();
  tipi.forEach(t => {
    tipoList.insertAdjacentHTML('beforeend',
      '<label><input type="checkbox" data-tipo="' + t + '">' + t + '</label>');
  });
  tipoList.addEventListener('change', evt => {
    const cb = evt.target;
    if (!cb.dataset.tipo) return;
    const t = cb.dataset.tipo;
    if (cb.checked) { activeTipoSet.add(t); } else { activeTipoSet.delete(t); }
    applyFilters();
  });
  document.getElementById('tipo-search').addEventListener('input', evt => {
    const q = evt.target.value.toLowerCase();
    tipoList.querySelectorAll('label').forEach(lab => {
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
    activeFornSet.clear(); activeTipoSet.clear(); activeHopSet.clear();
    document.querySelectorAll('.chip[data-stato]').forEach(c => c.classList.add('active'));
    document.querySelectorAll('#forn-list input').forEach(cb => cb.checked = false);
    document.querySelectorAll('#tipo-list input').forEach(cb => cb.checked = false);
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
  // Tipo (solo applicato a sottopagine; madri passano se filtro vuoto)
  if (activeTipoSet.size > 0) {
    if (!n.tipo || !activeTipoSet.has(n.tipo)) return false;
  }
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

// --------------- Search globale ---------------
document.getElementById('search').addEventListener('keydown', evt => {
  if (evt.key !== 'Enter') { return; }
  const q = evt.target.value.trim().toLowerCase();
  if (!q) { return; }
  const hit = DATA.nodes.find(n =>
    (n.url && n.url.toLowerCase().includes(q)) ||
    (n.fornitore && n.fornitore.toLowerCase().includes(q)) ||
    (n.tipo && n.tipo.toLowerCase().includes(q)));
  if (!hit) { return; }
  if (hit.role === 'sottopagina' && hit.fornitore &&
      (level === 1 || currentForn !== hit.fornitore)) {
    renderLevel2(hit.fornitore);
    setTimeout(() => focusOnHit(hit), 380);
  } else if (hit.role === 'madre' && level === 2 && currentForn !== hit.fornitore) {
    renderLevel2(hit.fornitore);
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

// --------------- Boot ---------------
buildSidebar();
renderLevel1();
</script>
</body>
</html>
"""


def build_viz_html(fornitori_map):
    """Ritorna l'HTML completo (single file) della viz dagre a due livelli."""
    data_json = json.dumps(fornitori_map, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__DATA_JSON__", data_json)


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
    in_path = DATA_DIR / "fornitori_map_v2.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map_v2.json mancante — riesegui lo step 01.",
              file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    html = build_viz_html(fornitori_map)
    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "fornitori_graph_v2.html"
    out.write_text(html, encoding="utf-8")
    print(f"  -> {out}")
    if "--serve" in sys.argv:
        _serve(VIZ_DIR, out.name)


if __name__ == "__main__":
    main()
