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
const fmt = (v) => typeof v === 'number' ? v.toLocaleString('it-IT') : v;

async function getJSON(path) {
  if (cache[path]) return cache[path];
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${res.status} ${path}`);
  cache[path] = await res.json();
  return cache[path];
}

/* ---------- router (hash = #tab?k=v&…) ---------- */
function parseHash() {
  const [id, qs] = location.hash.slice(1).split('?');
  return { id: id || 'overview', params: new URLSearchParams(qs || '') };
}
function setHash(id, params) {
  const qs = params && [...params.keys()].length ? '?' + params.toString() : '';
  const next = '#' + id + qs;
  if (location.hash !== next) history.replaceState(null, '', next);
}

function buildTabs() {
  const nav = $('#tabs');
  nav.innerHTML = TABS.map(t =>
    `<div class="tab" data-tab="${t.id}">${esc(t.label)}</div>`).join('');
  $$('.tab', nav).forEach(el => el.onclick = () => go(el.dataset.tab));
}

function go(id, params) {
  $$('#tabs .tab').forEach(t => t.classList.toggle('active', t.dataset.tab === id));
  $$('.view').forEach(v => v.classList.toggle('active', v.dataset.view === id));
  setHash(id, params);
  render(id, params || new URLSearchParams());
}

function render(id, params) {
  switch (id) {
    case 'overview':         return renderOverview();
    case 'internal_linking': return mountFrame('#il-frame', manifest.frames.internal_linking);
    case 'screaming_frog':   return renderSimple('screaming_frog', '#sf-content');
    case 'gsc':              return renderGSC(params);
    case 'knowledge_graph':  return mountFrame('#kg-frame', manifest.frames.knowledge_graph);
    case 'transcript':       return mountFrame('#tr-frame', manifest.frames.transcript);
  }
}

/* ---------- primitives ---------- */
function barChart(rows, max) {
  const m = max || Math.max(1, ...rows.map(r => r.value));
  return rows.map(r => `
    <div class="bar-row">
      <span class="lab" title="${esc(r.label)}">${esc(r.label)}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${(r.value / m * 100).toFixed(1)}%"></div></div>
      <span class="val">${fmt(r.value)}</span>
    </div>`).join('');
}

function kpi(n, label, cls = '', delta = null) {
  let d = '';
  if (delta) {
    const dcls = delta.good ? 'good' : 'bad';
    d = delta.pct == null
      ? `<div class="kpi-delta ${dcls}">nuovo</div>`
      : `<div class="kpi-delta ${dcls}">${delta.pct > 0 ? '▲' : delta.pct < 0 ? '▼' : '•'} ${Math.abs(delta.pct)}%</div>`;
  }
  return `<div class="kpi ${cls}"><div class="n">${fmt(n)}</div><div class="l">${esc(label)}</div>${d}</div>`;
}
const cellText = (c) => (c && typeof c === 'object') ? String(c.t ?? '') : String(c ?? '');

/* ---------- virtual table (real windowing) ---------- */
const ROW_H = 38;
function colTemplate(n) {
  return n > 2 ? `minmax(0,3fr) repeat(${n - 1},minmax(72px,1fr))` : `repeat(${n},1fr)`;
}
function virtualTable(host, table) {
  const cols = table.columns, allRows = table.rows || [];
  const tpl = colTemplate(cols.length);
  const searchable = allRows.length > 12;
  host.innerHTML = `
    <div class="vt-bar">
      <div class="sec-label">${esc(table.title || 'Dati')}</div>
      ${searchable ? '<input class="search vt-search" type="search" placeholder="Cerca…">' : ''}
      <span class="count-pill"></span>
    </div>
    <div class="vtable-wrap">
      <div class="vthead" style="grid-template-columns:${tpl}">
        ${cols.map(c => `<div>${esc(c)}</div>`).join('')}
      </div>
      <div class="vtbody">
        <div class="vtspacer"></div>
        <div class="vtrows"></div>
      </div>
    </div>`;

  const body = $('.vtbody', host), spacer = $('.vtspacer', host),
        rowsEl = $('.vtrows', host), pill = $('.count-pill', host);
  let rows = allRows;

  function paint() {
    const top = body.scrollTop, h = body.clientHeight || 460;
    const start = Math.max(0, Math.floor(top / ROW_H) - 6);
    const end = Math.min(rows.length, Math.ceil((top + h) / ROW_H) + 6);
    spacer.style.height = (rows.length * ROW_H) + 'px';
    let html = '';
    for (let i = start; i < end; i++) {
      const r = rows[i];
      html += `<div class="vtrow" style="grid-template-columns:${tpl};top:${i * ROW_H}px;height:${ROW_H}px">${
        r.map((cell, ci) => {
          if (ci === 0) return `<div class="vt-title" title="${esc(cell)}">${esc(cell)}</div>`;
          if (cell && typeof cell === 'object')
            return `<div class="vt-num ${esc(cell.cls || '')}">${esc(cell.t)}</div>`;
          return `<div class="vt-num">${esc(cell)}</div>`;
        }).join('')}</div>`;
    }
    rowsEl.innerHTML = html;
    pill.textContent = rows.length === allRows.length
      ? `${fmt(allRows.length)} righe`
      : `${fmt(rows.length)} / ${fmt(allRows.length)}`;
  }

  body.onscroll = () => requestAnimationFrame(paint);
  if (searchable) {
    const inp = $('.vt-search', host);
    inp.oninput = debounce(() => {
      const q = inp.value.trim().toLowerCase();
      rows = q ? allRows.filter(r => r.some(c => cellText(c).toLowerCase().includes(q))) : allRows;
      body.scrollTop = 0; paint();
    }, 150);
  }
  paint();
}

/* ---------- unified block renderer (kpi + charts + table) ---------- */
function renderBlock(host, data) {
  host.innerHTML = '';
  if (data.kpi) {
    const row = document.createElement('div');
    row.className = 'kpi-row';
    row.innerHTML = Object.entries(data.kpi)
      .map(([k, v]) => kpi(v, k.replace(/_/g, ' '), '', data.delta ? data.delta[k] : null)).join('');
    host.appendChild(row);
  }
  const charts = data.charts || (data.chart ? [data.chart] : []);
  charts.forEach(c => {
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `<div class="sec-label">${esc(c.title)}</div>
      <div class="bars">${barChart(c.rows)}</div>`;
    host.appendChild(card);
  });
  if (data.table) {
    const card = document.createElement('div');
    card.className = 'card';
    host.appendChild(card);
    virtualTable(card, data.table);
  }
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

  bars.innerHTML = il
    ? barChart(il.by_category.map(c => ({ label: c.category, value: c.pages })))
    : '<div class="loading">Nessun dato internal linking.</div>';
  loaded.overview = true;
}

async function sourceState(key) {
  try { await getJSON(manifest.sources[key].file); return '✓'; }
  catch { return '—'; }
}

/* ---------- GSC (multi-periodo, stato in URL) ---------- */
const GSC = { data: null, period: null, dim: 'queries' };
const DIM_LABEL = { queries: 'Query', pages: 'Pagine', devices: 'Device' };

async function renderGSC(params) {
  const host = $('#gsc-content');
  if (!loaded.gsc) {
    try { GSC.data = await getJSON(manifest.sources.gsc.file); }
    catch { host.innerHTML = emptyHTML(manifest.sources.gsc.ingest); loaded.gsc = true; return; }
    const order = GSC.data.period_order;
    GSC.period = order[order.length - 1];               // default = piu recente
    const periodChips = order.map(k =>
      `<div class="tab" data-gp="${k}">${esc(GSC.data.periods[k].label)}</div>`).join('');
    const dimChips = Object.keys(DIM_LABEL).map(d =>
      `<div class="tab" data-gd="${d}">${esc(DIM_LABEL[d])}</div>`).join('');
    host.innerHTML = `
      <div class="toolbar">
        <div class="tabs-inline" id="gsc-periods">${periodChips}</div>
        <span style="color:var(--muted)">·</span>
        <div class="tabs-inline" id="gsc-dims">${dimChips}</div>
      </div>
      <div id="gsc-panel"></div>`;
    $$('#gsc-periods .tab').forEach(el => el.onclick = () => { GSC.period = el.dataset.gp; syncGSC(); });
    $$('#gsc-dims .tab').forEach(el => el.onclick = () => { GSC.dim = el.dataset.gd; syncGSC(); });
    loaded.gsc = true;
  }
  // restore state from URL if present
  if (params) {
    const p = params.get('p'), d = params.get('d');
    if (p && GSC.data.periods[p]) GSC.period = p;
    if (d && DIM_LABEL[d]) GSC.dim = d;
  }
  paintGSC();
}

function syncGSC() {
  const params = new URLSearchParams({ p: GSC.period, d: GSC.dim });
  setHash('gsc', params);
  paintGSC();
}

async function paintGSC() {
  $$('#gsc-periods .tab').forEach(t => t.classList.toggle('active', t.dataset.gp === GSC.period));
  $$('#gsc-dims .tab').forEach(t => t.classList.toggle('active', t.dataset.gd === GSC.dim));
  const panel = $('#gsc-panel');
  let block;
  if (GSC.data.split) {                         // formato split: fetch on-demand
    panel.innerHTML = '<div class="loading">Carico…</div>';
    const want = `${GSC.period}/${GSC.dim}`;
    GSC.pending = want;
    try { block = await getJSON(`data/gsc/${GSC.period}_${GSC.dim}.json`); }
    catch { if (GSC.pending === want) panel.innerHTML = '<div class="loading">Nessun dato.</div>'; return; }
    if (GSC.pending !== want) return;            // race: utente ha gia cambiato selezione
  } else {                                       // formato inline (legacy)
    block = GSC.data.periods[GSC.period][GSC.dim];
  }
  if (!block) { panel.innerHTML = '<div class="loading">Nessun dato.</div>'; return; }
  renderBlock(panel, block);
}

/* ---------- generic source (SF) ---------- */
async function renderSimple(key, sel) {
  if (loaded[key]) return;
  const host = $(sel);
  let data;
  try { data = await getJSON(manifest.sources[key].file); }
  catch { host.innerHTML = emptyHTML(manifest.sources[key].ingest); loaded[key] = true; return; }
  renderBlock(host, data);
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
  try {
    const il = await getJSON(manifest.sources.internal_linking.file);
    if (il.meta && il.meta.updated) $('#updated').textContent = 'IL aggiornato: ' + il.meta.updated;
  } catch { /* ignore */ }

  const { id, params } = parseHash();
  const start = TABS.some(t => t.id === id) ? id : 'overview';
  go(start, params);
})();
