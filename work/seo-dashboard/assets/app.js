'use strict';

const TABS = [
  { id: 'overview',        label: 'Overview' },
  { id: 'internal_linking', label: 'Internal Linking' },
  { id: 'screaming_frog',  label: 'Screaming Frog' },
  { id: 'gsc',             label: 'GSC' },
  { id: 'knowledge_graph', label: 'Knowledge Graph' },
  { id: 'transcript',      label: 'Transcript' },
];

const cache = {};          // dataset cache (fetch once)
let manifest = null;
const loaded = {};         // which tab already rendered

const $  = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function getJSON(path) {
  if (cache[path]) return cache[path];
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${res.status} ${path}`);
  cache[path] = await res.json();
  return cache[path];
}

/* ---------- router ---------- */
function buildTabs() {
  const nav = $('#tabs');
  nav.innerHTML = TABS.map(t =>
    `<div class="tab" data-tab="${t.id}">${esc(t.label)}</div>`).join('');
  $$('.tab', nav).forEach(el =>
    el.onclick = () => go(el.dataset.tab));
}

function go(id) {
  $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === id));
  $$('.view').forEach(v => v.classList.toggle('active', v.dataset.view === id));
  if (location.hash !== '#' + id) history.replaceState(null, '', '#' + id);
  render(id);
}

function render(id) {
  switch (id) {
    case 'overview':         return renderOverview();
    case 'internal_linking': return mountFrame('#il-frame', manifest.frames.internal_linking);
    case 'screaming_frog':   return renderSimple('screaming_frog', '#sf-content', 'sf');
    case 'gsc':              return renderGSC();
    case 'knowledge_graph':  return mountFrame('#kg-frame', manifest.frames.knowledge_graph);
    case 'transcript':       return mountFrame('#tr-frame', manifest.frames.transcript);
  }
}

/* ---------- charts ---------- */
function barChart(rows, max) {
  const m = max || Math.max(1, ...rows.map(r => r.value));
  return rows.map(r => `
    <div class="bar-row">
      <span class="lab" title="${esc(r.label)}">${esc(r.label)}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${(r.value / m * 100).toFixed(1)}%"></div></div>
      <span class="val">${r.value}</span>
    </div>`).join('');
}

function kpi(n, label, cls = '') {
  return `<div class="kpi ${cls}"><div class="n">${n}</div><div class="l">${esc(label)}</div></div>`;
}

/* ---------- overview ---------- */
async function renderOverview() {
  if (loaded.overview) return;
  const kp = $('#ov-kpis'), bars = $('#ov-cat-bars');
  let il = null;
  try { il = await getJSON(manifest.sources.internal_linking.file); } catch { /* none */ }

  const tiles = [];
  if (il) {
    tiles.push(kpi(il.kpi.pages, 'Pagine IL'));
    tiles.push(kpi(il.kpi.categories, 'Categorie'));
    tiles.push(kpi(il.kpi.total_anchors, 'Anchor totali'));
    tiles.push(kpi(il.kpi.pages_without_anchor, 'Senza anchor',
      il.kpi.pages_without_anchor ? 'warn' : 'good'));
  }
  tiles.push(kpi(await sourceState('screaming_frog'), 'Screaming Frog'));
  tiles.push(kpi(await sourceState('gsc'), 'GSC'));
  kp.innerHTML = tiles.join('');

  if (il) {
    bars.innerHTML = barChart(il.by_category.map(c => ({ label: c.category, value: c.pages })));
  } else {
    bars.innerHTML = '<div class="loading">Nessun dato internal linking.</div>';
  }
  loaded.overview = true;
}

async function sourceState(key) {
  try { await getJSON(manifest.sources[key].file); return '✓'; }
  catch { return '—'; }
}

/* ---------- GSC (multi-periodo) ---------- */
const GSC = { data: null, period: null, dim: 'queries' };
const DIM_LABEL = { queries: 'Query', pages: 'Pagine', devices: 'Device' };

async function renderGSC() {
  if (loaded.gsc) { paintGSC(); return; }
  const host = $('#gsc-content');
  try { GSC.data = await getJSON(manifest.sources.gsc.file); }
  catch { host.innerHTML = emptyHTML(manifest.sources.gsc.ingest); loaded.gsc = true; return; }

  GSC.period = GSC.data.period_order[GSC.data.period_order.length - 1]; // default = piu recente
  const periodChips = GSC.data.period_order.map(k =>
    `<div class="tab" data-gp="${k}">${esc(GSC.data.periods[k].label)}</div>`).join('');
  const dimChips = Object.keys(DIM_LABEL).map(d =>
    `<div class="tab" data-gd="${d}">${esc(DIM_LABEL[d])}</div>`).join('');

  host.innerHTML = `
    <div class="toolbar">
      <div class="tabs-inline" id="gsc-periods" style="display:flex;gap:4px">${periodChips}</div>
      <span style="color:var(--muted)">·</span>
      <div class="tabs-inline" id="gsc-dims" style="display:flex;gap:4px">${dimChips}</div>
    </div>
    <div id="gsc-panel"></div>`;

  $$('#gsc-periods .tab').forEach(el => el.onclick = () => { GSC.period = el.dataset.gp; paintGSC(); });
  $$('#gsc-dims .tab').forEach(el => el.onclick = () => { GSC.dim = el.dataset.gd; paintGSC(); });
  loaded.gsc = true;
  paintGSC();
}

function paintGSC() {
  $$('#gsc-periods .tab').forEach(t => t.classList.toggle('active', t.dataset.gp === GSC.period));
  $$('#gsc-dims .tab').forEach(t => t.classList.toggle('active', t.dataset.gd === GSC.dim));
  const block = GSC.data.periods[GSC.period][GSC.dim];
  const panel = $('#gsc-panel');
  if (!block) { panel.innerHTML = '<div class="loading">Nessun dato.</div>'; return; }

  let html = '<div class="kpi-row">' +
    Object.entries(block.kpi).map(([k, v]) =>
      kpi(typeof v === 'number' ? v.toLocaleString('it-IT') : v, k.replace(/_/g, ' '))).join('') +
    '</div>';
  html += `<div class="card"><div class="sec-label">${esc(block.chart.title)}</div>
    <div class="bars">${barChart(block.chart.rows)}</div></div>`;

  const cols = block.table.columns, rows = block.table.rows;
  const cap = 200, shown = rows.slice(0, cap);
  html += `<div class="card"><div class="sec-label">${esc(block.table.title)}${
    rows.length > cap ? ` — mostrate prime ${cap}` : ''}</div>
    <div class="vtable-wrap"><div class="vthead" style="grid-template-columns:minmax(0,3fr) repeat(${cols.length - 1},90px)">
    ${cols.map(c => `<div>${esc(c)}</div>`).join('')}</div>
    <div class="vtbody" style="max-height:460px;position:static">
    ${shown.map(r => `<div class="vtrow" style="position:static;grid-template-columns:minmax(0,3fr) repeat(${cols.length - 1},90px)">
      ${r.map((cell, i) => i === 0
        ? `<div class="vt-title" title="${esc(cell)}">${esc(cell)}</div>`
        : `<div style="font-variant-numeric:tabular-nums">${esc(cell)}</div>`).join('')}
    </div>`).join('')}
    </div></div></div>`;
  panel.innerHTML = html;
}

/* ---------- generic source (SF / GSC placeholder) ---------- */
async function renderSimple(key, sel, prefix) {
  if (loaded[key]) return;
  const host = $(sel);
  let data;
  try { data = await getJSON(manifest.sources[key].file); }
  catch { host.innerHTML = emptyHTML(manifest.sources[key].ingest); loaded[key] = true; return; }

  // KPI tiles from data.kpi (oggetto piatto)
  let html = '';
  if (data.kpi) {
    html += '<div class="kpi-row">' +
      Object.entries(data.kpi).map(([k, v]) => kpi(v, k.replace(/_/g, ' '))).join('') +
      '</div>';
  }
  // charts from data.charts = [{title, rows:[{label,value}]}]
  (data.charts || []).forEach(c => {
    html += `<div class="card"><div class="sec-label">${esc(c.title)}</div>
      <div class="bars">${barChart(c.rows)}</div></div>`;
  });
  // table from data.table = {columns:[], rows:[[...]]}
  if (data.table) {
    const cols = data.table.columns;
    html += `<div class="card"><div class="sec-label">${esc(data.table.title || 'Dati')}</div>
      <div class="vtable-wrap"><div class="vthead" style="grid-template-columns:repeat(${cols.length},1fr)">
      ${cols.map(c => `<div>${esc(c)}</div>`).join('')}</div>
      <div class="vtbody" style="max-height:420px;position:static">
      ${data.table.rows.slice(0, 500).map(row =>
        `<div class="vtrow" style="position:static;grid-template-columns:repeat(${cols.length},1fr)">
          ${row.map(cell => `<div>${esc(cell)}</div>`).join('')}</div>`).join('')}
      </div></div></div>`;
  }
  host.innerHTML = html || emptyHTML(manifest.sources[key].ingest);
  loaded[key] = true;
}

function emptyHTML(cmd) {
  return `<div class="empty"><div class="ico">📂</div>
    <p>Nessun export caricato ancora.</p>
    <p>Genera i dati con:<br><code>${esc(cmd)}</code></p>
    <p style="margin-top:8px">Poi ricarica la pagina.</p></div>`;
}

/* ---------- iframes ---------- */
function mountFrame(sel, src) {
  const host = $(sel);
  if (host.dataset.mounted) return;
  host.innerHTML = `<iframe src="${esc(src)}" loading="lazy"></iframe>`;
  host.dataset.mounted = '1';
}

/* ---------- utils ---------- */
function debounce(fn, ms) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

/* ---------- boot ---------- */
(async function init() {
  buildTabs();
  try {
    manifest = await getJSON('data/manifest.json');
    if (manifest.title) document.title = manifest.title;
  } catch (e) {
    $('#main').innerHTML = `<div class="empty"><div class="ico">⚠️</div>
      <p>manifest.json non trovato. Avvia il server: <code>./serve.sh</code></p></div>`;
    return;
  }
  // update label
  try {
    const il = await getJSON(manifest.sources.internal_linking.file);
    if (il.meta && il.meta.updated) $('#updated').textContent = 'IL aggiornato: ' + il.meta.updated;
  } catch { /* ignore */ }

  const start = (location.hash || '#overview').slice(1);
  go(TABS.some(t => t.id === start) ? start : 'overview');
})();
