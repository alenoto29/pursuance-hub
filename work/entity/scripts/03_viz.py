"""Step 03 — viz drill-down a due livelli del grafo fornitori.

Livello 1: centro FORNITORI + i fornitori (colore = subtree_health).
Livello 2: zoom su un fornitore, sottoalbero ramificato per hop, colore verde/rosso.
Edge tree faint sempre visibili; link edge rivelati su hover. Dark mode papernest.

Input:  data/fornitori_map_v2.json
Output: viz/fornitori_graph_v2.html  (single file, Cytoscape.js via CDN)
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
<style>
  :root {
    --bg:#16171f; --panel:#1c1e28; --purple:#5a52ff; --purple-h:#3e38b2;
    --green:#00b67a; --red:#ff2056; --text:#e7e5e4; --muted:#81859a;
    --border:#2a2c3a; --chip:#262834;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text); height:100vh;
         display:flex; flex-direction:column;
         font-family:Inter,Avenir,system-ui,sans-serif; }
  #topbar { display:flex; gap:10px; align-items:center; padding:10px 14px;
            background:var(--panel); border-bottom:1px solid var(--border); }
  #search { flex:1; background:var(--chip); border:1px solid var(--border);
            border-radius:8px; padding:8px 12px; color:var(--text); font-size:13px; }
  #search::placeholder { color:var(--muted); }
  .chip { font-size:12px; background:var(--chip); border:1px solid var(--border);
          border-radius:999px; padding:6px 12px; color:var(--text); cursor:pointer; }
  #breadcrumb { padding:7px 14px; font-size:12px; color:var(--purple);
                background:var(--panel); border-bottom:1px solid var(--border);
                cursor:pointer; display:none; }
  #main { flex:1; display:flex; min-height:0; }
  #cy { flex:1; position:relative; }
  #panel { width:280px; background:var(--panel); border-left:1px solid var(--border);
           padding:14px; overflow:auto; font-size:12px; }
  .k { color:var(--muted); }
  .row { display:flex; justify-content:space-between; padding:3px 0; }
  .sec-label { color:var(--purple); font-size:10px; letter-spacing:.6px; margin:14px 0 6px; }
  .red-label { color:#ff6b8a; }
  .nv-item { display:flex; gap:6px; padding:3px 0; }
  .legend { position:absolute; left:16px; bottom:14px; font-size:11px; color:var(--muted);
            background:rgba(22,23,31,.85); padding:5px 9px; border-radius:6px; }
  h2 { margin:0 0 8px; font-size:15px; }
</style>
</head>
<body>
<div id="topbar">
  <input id="search" placeholder="Cerca pagina o fornitore…">
  <span class="k" style="font-size:12px">Filtri:</span>
  <select id="f-tipo" class="chip"><option value="">Tipo</option></select>
  <select id="f-stato" class="chip"><option value="">Stato</option>
    <option value="green">Verde</option><option value="red">Rosso</option></select>
  <select id="f-forn" class="chip"><option value="">Fornitore</option></select>
</div>
<div id="breadcrumb">← torna ai fornitori</div>
<div id="main">
  <div id="cy"><div class="legend" id="legend"></div></div>
  <div id="panel"><em class="k">Clicca un nodo per i dettagli.</em></div>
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
const linkAdj = {};
DATA.edges.forEach(e => {
  (linkAdj[e.from_id] = linkAdj[e.from_id] || []).push(e.to_id);
  (linkAdj[e.to_id] = linkAdj[e.to_id] || []).push(e.from_id);
});

function healthColor(h) {
  const g = [0,182,122], r = [255,32,86];
  const c = g.map((v,i) => Math.round(v + (r[i]-v)*h));
  return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')';
}
function statColor(c) {
  return c === 'red' ? '#ff2056' : (c === 'purple' ? '#5a52ff' : '#00b67a');
}
function shortLabel(url) {
  const m = url.replace(/\/$/, '').split('/');
  return m[m.length - 1] || 'home';
}

const cy = cytoscape({
  container: document.getElementById('cy'),
  style: [
    { selector: 'node', style: {
        'background-color': 'data(color)', 'label': 'data(label)',
        'font-size': '7px', 'color': '#cfceda', 'text-margin-y': '-5px',
        'width': 'data(size)', 'height': 'data(size)' } },
    { selector: 'node.center', style: {
        'background-color': '#5a52ff', 'color': '#fff', 'font-weight': 'bold',
        'font-size': '9px' } },
    { selector: 'node.dimmed', style: { 'opacity': 0.12 } },
    { selector: 'node.hl', style: { 'border-width': 3, 'border-color': '#fff' } },
    { selector: 'edge.tree', style: {
        'width': 1, 'line-color': '#3a3d55', 'curve-style': 'bezier', 'opacity': 0.6 } },
    { selector: 'edge.link', style: {
        'width': 1.4, 'line-color': '#5a52ff', 'curve-style': 'bezier', 'opacity': 0 } },
    { selector: 'edge.revealed', style: { 'opacity': 0.9 } },
  ],
});

let level = 1;
let currentForn = null;

function setLegend(items) {
  document.getElementById('legend').innerHTML = items.join(' &nbsp; ');
}

function renderLevel1() {
  level = 1; currentForn = null;
  document.getElementById('breadcrumb').style.display = 'none';
  const els = [{ data: { id: 'CENTER', label: 'FORNITORI', color: '#5a52ff', size: 34 },
                 classes: 'center' }];
  DATA.fornitori.forEach(f => {
    els.push({ data: { id: 'f_' + f.fornitore, label: f.fornitore, fornitore: f.fornitore,
                       kind: 'forn', color: healthColor(f.subtree_health), size: 11 } });
    els.push({ data: { id: 'fe_' + f.fornitore, source: 'CENTER', target: 'f_' + f.fornitore },
               classes: 'tree' });
  });
  cy.elements().remove();
  cy.add(els);
  cy.layout({ name: 'concentric', concentric: n => n.id() === 'CENTER' ? 2 : 1,
              levelWidth: () => 1, minNodeSpacing: 16, animate: true,
              animationDuration: 400 }).run();
  setLegend(['<span style="color:#00b67a">●</span> sottoalbero sano',
             '<span style="color:#ff2056">●</span> molte sottopagine rosse']);
  refreshFilterOptions();
  applyFilters();
}

function renderLevel2(forn) {
  level = 2; currentForn = forn;
  document.getElementById('breadcrumb').style.display = 'block';
  const group = nodesByForn[forn] || [];
  const madre = group.find(n => n.role === 'madre');
  const centerId = madre ? madre.id : 'C_' + forn;
  const els = [{ data: { id: centerId, label: forn, color: '#5a52ff', size: 30,
                         kind: 'node', nodeId: madre ? madre.id : null },
                 classes: 'center' }];
  const inGroup = new Set(group.map(n => n.id));
  group.forEach(n => {
    if (n.role === 'madre') { return; }
    els.push({ data: { id: n.id, label: n.tipo || shortLabel(n.url),
                       color: statColor(n.color), size: n.hop === 2 ? 10 : 6,
                       kind: 'node', nodeId: n.id, tipo: n.tipo, stato: n.color,
                       fornitore: forn } });
  });
  group.forEach(n => {
    if (n.role === 'madre') { return; }
    let src = centerId;
    if (n.hop > 2) {
      const parentUrl = n.url.replace(/[^/]+\/$/, '');
      const p = group.find(g => g.url === parentUrl);
      if (p) { src = p.id; }
    }
    els.push({ data: { id: 'te_' + n.id, source: src, target: n.id }, classes: 'tree' });
  });
  DATA.edges.forEach(e => {
    if (inGroup.has(e.from_id) && inGroup.has(e.to_id)) {
      els.push({ data: { id: 'le_' + e.from_id + '_' + e.to_id,
                         source: e.from_id, target: e.to_id }, classes: 'link' });
    }
  });
  cy.elements().remove();
  cy.add(els);
  cy.layout({ name: 'concentric',
              concentric: n => n.id() === centerId ? 5 : (4 - (nodesById[n.data('nodeId')] ?
                          nodesById[n.data('nodeId')].hop : 2)),
              levelWidth: () => 1, minNodeSpacing: 12, animate: true,
              animationDuration: 400 }).run();
  setLegend(['<span style="color:#00b67a">●</span> linkata dalla madre',
             '<span style="color:#ff2056">●</span> non linkata',
             '<span class="k">hover = mostra collegamenti</span>']);
  refreshFilterOptions();
  applyFilters();
}

cy.on('mouseover', 'node', evt => {
  const id = evt.target.id();
  cy.edges('.link').forEach(e => {
    if (e.source().id() === id || e.target().id() === id) { e.addClass('revealed'); }
  });
});
cy.on('mouseout', 'node', () => { cy.edges('.link').removeClass('revealed'); });

cy.on('tap', 'node', evt => {
  const d = evt.target.data();
  if (level === 1 && d.kind === 'forn') { renderLevel2(d.fornitore); return; }
  const n = d.nodeId ? nodesById[d.nodeId] : null;
  if (n) { showPanel(n); }
});

document.getElementById('breadcrumb').onclick = renderLevel1;

function showPanel(n) {
  const forn = n.fornitore;
  const reds = (nodesByForn[forn] || []).filter(
      x => x.color === 'red' && x.role === 'sottopagina');
  let html = '<div class="sec-label">PAGINA SELEZIONATA</div>';
  html += '<h2>' + (n.tipo || n.fornitore || shortLabel(n.url)) + '</h2>';
  html += '<div class="k" style="margin-bottom:8px">' + n.url + '</div>';
  html += '<div class="row"><span class="k">Role</span><span>' + n.role + '</span></div>';
  html += '<div class="row"><span class="k">Hop</span><span>' + n.hop + '</span></div>';
  html += '<div class="row"><span class="k">Tipo</span><span>' + (n.tipo || '—') + '</span></div>';
  html += '<div class="row"><span class="k">Link in / out</span><span>'
        + n.links_in + ' / ' + n.links_out + '</span></div>';
  html += '<div class="row"><span class="k">Linkata da madre</span><span>'
        + (n.linked_from_madre === null ? 'N/A' : n.linked_from_madre) + '</span></div>';
  html += '<div class="row"><span class="k">Flag</span><span>'
        + (n.flags.length ? n.flags.join(', ') : '—') + '</span></div>';
  html += '<div class="sec-label red-label">NON VERDI DI ' + (forn || '').toUpperCase()
        + ' (' + reds.length + ')</div>';
  if (!reds.length) {
    html += '<div class="k">Nessuna sottopagina rossa.</div>';
  } else {
    reds.forEach(r => {
      html += '<div class="nv-item"><span style="color:#ff2056">●</span><span>'
            + (r.tipo || shortLabel(r.url)) + ' <span class="k">— hop ' + r.hop
            + (r.flags.length ? ', ' + r.flags.join(', ') : '') + '</span></span></div>';
    });
  }
  document.getElementById('panel').innerHTML = html;
}

function refreshFilterOptions() {
  const tipoSel = document.getElementById('f-tipo');
  const fornSel = document.getElementById('f-forn');
  if (tipoSel.options.length <= 1) {
    const tipi = [...new Set(DATA.nodes.map(n => n.tipo).filter(Boolean))].sort();
    tipi.forEach(t => { tipoSel.add(new Option(t, t)); });
  }
  if (fornSel.options.length <= 1) {
    DATA.fornitori.map(f => f.fornitore).sort().forEach(
        f => { fornSel.add(new Option(f, f)); });
  }
}
function applyFilters() {
  const tipo = document.getElementById('f-tipo').value;
  const stato = document.getElementById('f-stato').value;
  const forn = document.getElementById('f-forn').value;
  cy.nodes().forEach(node => {
    const d = node.data();
    let show = true;
    if (node.hasClass('center')) { show = true; }
    else {
      const n = d.nodeId ? nodesById[d.nodeId] : null;
      if (tipo && (!n || n.tipo !== tipo)) { show = false; }
      if (stato && (!n || n.color !== stato)) { show = false; }
      if (forn && d.fornitore !== forn && d.kind === 'forn') { show = false; }
      if (forn && n && n.fornitore !== forn) { show = false; }
    }
    node.toggleClass('dimmed', !show);
  });
}
['f-tipo', 'f-stato', 'f-forn'].forEach(id => {
  document.getElementById(id).addEventListener('change', applyFilters);
});

document.getElementById('search').addEventListener('keydown', evt => {
  if (evt.key !== 'Enter') { return; }
  const q = evt.target.value.trim().toLowerCase();
  if (!q) { return; }
  const hit = DATA.nodes.find(n =>
    (n.url && n.url.toLowerCase().includes(q)) ||
    (n.fornitore && n.fornitore.toLowerCase().includes(q)));
  if (!hit) { return; }
  if (hit.fornitore && (level === 1 || currentForn !== hit.fornitore)) {
    renderLevel2(hit.fornitore);
  }
  const target = cy.getElementById(hit.id);
  if (target.nonempty()) {
    cy.nodes().removeClass('hl');
    target.addClass('hl');
    cy.animate({ center: { eles: target }, zoom: 1.5 }, { duration: 400 });
    showPanel(hit);
  }
});

renderLevel1();
</script>
</body>
</html>
"""


def build_viz_html(fornitori_map):
    """Ritorna l'HTML completo (single file) della viz a due livelli."""
    data_json = json.dumps(fornitori_map, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__DATA_JSON__", data_json)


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


if __name__ == "__main__":
    main()
