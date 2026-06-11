'use strict';

const TABS = [
  { id: 'overview',        label: 'Overview' },
  { id: 'content',         label: 'Content' },
  { id: 'internal_linking', label: 'Internal Linking' },
  { id: 'screaming_frog',  label: 'Screaming Frog' },
  { id: 'gsc',             label: 'GSC' },
  { id: 'knowledge_graph', label: 'Knowledge Graph' },
  { id: 'transcript',      label: 'Transcript' },
];

/* normalizzazione URL — speculare a ingest/lib_urls.py */
function normURL(u) {
  u = String(u || '').trim();
  if (!u) return '';
  try { if (/^https?:\/\//i.test(u)) u = new URL(u).pathname; } catch { /* keep */ }
  u = u.split('?')[0].split('#')[0].toLowerCase();
  if (!u.startsWith('/')) u = '/' + u;
  if (u.length > 1) u = u.replace(/\/+$/, '') || '/';
  return u;
}
const profileHref = (u) => '#page?u=' + encodeURIComponent(normURL(u));
const isPpnURL = (s) => /^https?:\/\/(www\.)?papernest\.it\//i.test(String(s));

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
  // bundle file://: fetch bloccato da CORS -> dati precaricati da build_bundle.py
  if (window.__DATA) {
    if (!(path in window.__DATA)) throw new Error(`no bundled data: ${path}`);
    return (cache[path] = window.__DATA[path]);
  }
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
    case 'content':          return renderContent();
    case 'page':             return renderProfile(params);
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
const ROW_H = parseInt(getComputedStyle(document.documentElement)
  .getPropertyValue('--row-h')) || 38;
function colTemplate(n) {
  return n > 2 ? `minmax(0,3fr) repeat(${n - 1},minmax(72px,1fr))` : `repeat(${n},1fr)`;
}
function cellHTML(cell, ci) {
  // cella prima colonna: titolo; link al profilo se {t,u} o se URL papernest
  if (ci === 0) {
    if (cell && typeof cell === 'object' && cell.u != null)
      return `<div class="vt-title" title="${esc(cell.t)}"><a class="vt-link" href="${esc(profileHref(cell.u))}">${esc(cell.t)}</a></div>`;
    if (isPpnURL(cell))
      return `<div class="vt-title" title="${esc(cell)}"><a class="vt-link" href="${esc(profileHref(cell))}">${esc(cell)}</a></div>`;
    return `<div class="vt-title" title="${esc(cell)}">${esc(cell)}</div>`;
  }
  if (cell && typeof cell === 'object')
    return `<div class="vt-num ${esc(cell.cls || '')}">${esc(cell.t)}</div>`;
  return `<div class="vt-num">${esc(cell)}</div>`;
}

function sortVal(c) {
  const t = cellText(c).replace(/[▲▼%]/g, '').replace(/\./g, '').replace(',', '.').trim();
  const n = parseFloat(t);
  return isNaN(n) ? null : n;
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
        ${cols.map((c, i) => `<div class="vth" data-ci="${i}">${esc(c)}<span class="sort-ind"></span></div>`).join('')}
      </div>
      <div class="vtbody">
        <div class="vtspacer"></div>
        <div class="vtrows"></div>
      </div>
    </div>`;

  const body = $('.vtbody', host), spacer = $('.vtspacer', host),
        rowsEl = $('.vtrows', host), pill = $('.count-pill', host);
  let rows = allRows, q = '', sort = null;   // sort = {ci, dir}

  function applyView() {
    rows = q ? allRows.filter(r => r.some(c => cellText(c).toLowerCase().includes(q))) : [...allRows];
    if (sort) {
      const { ci, dir } = sort;
      rows = [...rows].sort((a, b) => {
        const na = sortVal(a[ci]), nb = sortVal(b[ci]);
        let cmp;
        if (na != null && nb != null) cmp = na - nb;
        else cmp = cellText(a[ci]).localeCompare(cellText(b[ci]), 'it');
        return dir * cmp;
      });
    }
    body.scrollTop = 0; paint();
  }

  function paint() {
    const top = body.scrollTop, h = body.clientHeight || 460;
    const start = Math.max(0, Math.floor(top / ROW_H) - 6);
    const end = Math.min(rows.length, Math.ceil((top + h) / ROW_H) + 6);
    spacer.style.height = (rows.length * ROW_H) + 'px';
    let html = '';
    for (let i = start; i < end; i++) {
      html += `<div class="vtrow" style="grid-template-columns:${tpl};top:${i * ROW_H}px;height:${ROW_H}px">${
        rows[i].map(cellHTML).join('')}</div>`;
    }
    rowsEl.innerHTML = html;
    pill.textContent = rows.length === allRows.length
      ? `${fmt(allRows.length)} righe`
      : `${fmt(rows.length)} / ${fmt(allRows.length)}`;
  }

  body.onscroll = () => requestAnimationFrame(paint);
  $$('.vth', host).forEach(el => el.onclick = () => {
    const ci = +el.dataset.ci;
    sort = (sort && sort.ci === ci) ? (sort.dir === -1 ? null : { ci, dir: -1 }) : { ci, dir: 1 };
    $$('.vth .sort-ind', host).forEach(s => s.textContent = '');
    if (sort) $('.sort-ind', el).textContent = sort.dir === 1 ? ' ↑' : ' ↓';
    applyView();
  });
  if (searchable) {
    const inp = $('.vt-search', host);
    inp.oninput = debounce(() => { q = inp.value.trim().toLowerCase(); applyView(); }, 150);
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

/* ---------- overview (KPI cliccabili + alert) ---------- */
function kpiLink(n, label, href, cls = '') {
  return `<a class="kpi kpi-link ${cls}" href="${esc(href)}"><div class="n">${fmt(n)}</div><div class="l">${esc(label)}</div></a>`;
}

async function renderOverview() {
  if (loaded.overview) return;
  const kp = $('#ov-kpis'), bars = $('#ov-cat-bars');
  let il = null, ov = null;
  try { il = await getJSON(manifest.sources.internal_linking.file); } catch { /* none */ }
  try { ov = await getJSON(manifest.index.overview); } catch { /* none */ }

  const tiles = [];
  if (ov) {
    tiles.push(kpiLink(ov.kpi.pagine_export, 'Pagine export WP', '#content'));
    tiles.push(kpiLink(ov.kpi.pagine_gsc, `Pagine GSC (${ov.meta.gsc_period})`, `#gsc?p=${ov.meta.gsc_period}&d=pages`));
    tiles.push(kpiLink(ov.kpi.pagine_linking, 'Pagine linking DB', '#internal_linking'));
    tiles.push(kpi((ov.kpi.match_gsc_pct ?? '—') + '%', 'Match export ↔ GSC',
      (ov.kpi.match_gsc_pct ?? 100) >= 80 ? 'good' : 'warn'));
  }
  if (il) {
    tiles.push(kpiLink(il.kpi.total_anchors, 'Anchor totali', '#internal_linking'));
    tiles.push(kpi(il.kpi.pages_without_anchor, 'Senza anchor',
      il.kpi.pages_without_anchor ? 'warn' : 'good'));
  }
  kp.innerHTML = tiles.join('');

  // alert cards
  const alertsHost = $('#ov-alerts');
  if (ov && alertsHost) {
    alertsHost.innerHTML = ov.alerts.map(a => `
      <details class="alert-card ${a.count ? 'has-items' : 'clear'}">
        <summary><span class="alert-count">${fmt(a.count)}</span> ${esc(a.label)}</summary>
        <div class="alert-urls">${
          a.count
            ? a.urls.map(u => `<a href="${esc(profileHref(u))}">${esc(u)}</a>`).join('')
            : '<span class="alert-ok">Nessuna pagina — tutto ok.</span>'
        }</div>
      </details>`).join('');
  }

  bars.innerHTML = il
    ? barChart(il.by_category.map(c => ({ label: c.category, value: c.pages })))
    : '<div class="loading">Nessun dato internal linking.</div>';
  loaded.overview = true;
}

/* ---------- content tab ---------- */
async function renderContent() {
  if (loaded.content) return;
  const host = $('#content-body');
  host.innerHTML = '<div class="loading">Carico…</div>';
  let data;
  try { data = await getJSON(manifest.sources.content.file); }
  catch { host.innerHTML = emptyHTML(manifest.sources.content.ingest); loaded.content = true; return; }

  const k = data.kpi;
  const rows = data.pages.map(p => [
    { t: p.title || p.url, u: p.url },
    p.url,
    p.words,
    p.gulpease ? { t: String(p.gulpease), cls: p.gulpease >= 50 ? 'good' : 'bad' } : '—',
    p.heading_count,
    p.internal_links,
    p.has_cta ? { t: '✓', cls: 'good' } : { t: '—', cls: 'bad' },
  ]);
  host.innerHTML = `
    <div class="kpi-row">
      ${kpi(k.pagine, 'Pagine pubblicate')}
      ${kpi(k.thin_300, 'Corte (<300 parole)', k.thin_300 ? 'warn' : 'good')}
      ${kpi(k.senza_cta, 'Senza CTA ppn', k.senza_cta ? 'warn' : 'good')}
      ${kpi(k.gulpease_medio, 'Gulpease medio', k.gulpease_medio >= 50 ? 'good' : 'warn')}
    </div>
    <div class="card" id="content-table"></div>`;
  virtualTable($('#content-table'), {
    title: `Inventario contenuti (${data.pages.length})`,
    columns: ['Pagina', 'URL', 'Parole', 'Gulpease', 'Heading', 'Link int.', 'CTA'],
    rows,
  });
  loaded.content = true;
}

/* ---------- page profile (#page?u=...) ---------- */
function profSection(title, inner) {
  return `<div class="card prof-card"><div class="sec-label">${esc(title)}</div>${inner}</div>`;
}
const noData = (msg) => `<div class="prof-nodata">${esc(msg)}</div>`;
const stat = (label, val, cls = '') =>
  `<div class="stat"><div class="stat-v ${cls}">${val}</div><div class="stat-l">${esc(label)}</div></div>`;

async function renderProfile(params) {
  const host = $('#page-profile');
  const u = normURL(decodeURIComponent(params.get('u') || ''));
  if (!u) { host.innerHTML = noData('URL mancante.'); return; }
  host.innerHTML = '<div class="loading">Carico…</div>';

  let idx;
  try { idx = await getJSON(manifest.index.pages); }
  catch { host.innerHTML = noData('pages-index.json mancante: esegui ingest/build_index.py'); return; }
  const e = idx.pages[u];

  // dettaglio content + linking (lazy, cache condivisa)
  let cpage = null, ilpage = null;
  if (e && e.c) {
    try {
      const c = await getJSON(manifest.sources.content.file);
      cpage = c.pages.find(p => p.url === u) || null;
    } catch { /* ignore */ }
  }
  try {
    const il = await getJSON(manifest.sources.internal_linking.file);
    ilpage = il.pages.find(p => normURL(p.url) === u) || null;
  } catch { /* ignore */ }

  const live = 'https://www.papernest.it' + (u === '/' ? '/' : u + '/');
  const title = (e && e.t) || (cpage && cpage.title) || u;

  const contentSec = cpage ? `
    <div class="stat-row">
      ${stat('Parole', fmt(cpage.words), cpage.words < 300 ? 'bad' : '')}
      ${stat('Gulpease', cpage.gulpease, cpage.gulpease >= 50 ? 'good' : 'bad')}
      ${stat('Heading', cpage.heading_count)}
      ${stat('Link interni', cpage.internal_links)}
      ${stat('Link esterni', cpage.external_links)}
    </div>
    <div class="prof-tags">${
      cpage.ppn_tags.length
        ? cpage.ppn_tags.map(t => `<span class="cat-tag">&lt;${esc(t)}&gt;</span>`).join(' ')
        : '<span class="prof-nodata-inline">nessun componente ppn</span>'}
    </div>
    ${cpage.parse_ok ? '' : '<div class="prof-warn">⚠ parsing fallito: contenuto vuoto nell\'export</div>'}`
    : noData("Pagina fuori dall'export WP (template o non-nrj0).");

  const gsec = e && e.gsc ? `
    <div class="stat-row">
      ${stat('Clic', fmt(e.gsc.clicks))}
      ${stat('Impressioni', fmt(e.gsc.impr))}
      ${stat('CTR', esc(e.gsc.ctr || '—'))}
      ${stat('Posizione', esc(String(e.gsc.pos || '—')))}
    </div>
    <div class="prof-note">Periodo ${esc(idx.meta.gsc_period)} — varianti URL sommate.
      <a href="#gsc?p=${esc(idx.meta.gsc_period)}&d=pages">Apri in GSC →</a></div>`
    : noData('Nessun dato GSC nel periodo di join.');

  const ilsec = ilpage ? `
    <div class="stat-row">
      ${stat('Categoria', `<span class="cat-tag">${esc(ilpage.category)}</span>`)}
      ${stat('Anchor in entrata', (ilpage.anchors || []).length, (ilpage.anchors || []).length ? '' : 'bad')}
    </div>
    <div class="anchor-chips">${(ilpage.anchors || []).map(a => `<span class="anchor-chip">${esc(a)}</span>`).join('')}</div>`
    : noData('Pagina assente dal linking DB.');

  const sfsec = e && e.gap
    ? '<div class="prof-warn">⚠ Nel crawl risulta <b>senza anchor in entrata</b> (gap di linking).</div>'
    : (ilpage ? '<div class="prof-note">Presente nel crawl, nessun gap segnalato.</div>'
              : noData('Nessun dato crawl per-URL disponibile.'));

  host.innerHTML = `
    <div class="prof-head">
      <a class="prof-back" href="#content">← Content</a>
      <h1 class="view-title">${esc(title)}</h1>
      <div class="prof-url"><code>${esc(u)}</code> · <a href="${esc(live)}" target="_blank" rel="noopener">apri live ↗</a></div>
    </div>
    <div class="prof-grid">
      ${profSection('Contenuto', contentSec)}
      ${profSection('Google Search Console', gsec)}
      ${profSection('Internal linking', ilsec)}
      ${profSection('Crawl / gap', sfsec)}
    </div>`;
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
  host.innerHTML = src
    ? `<iframe src="${esc(src)}" loading="lazy"></iframe>`
    : `<div class="empty"><div class="ico">📦</div>
        <p>Tab non incluso nella versione single-file.</p>
        <p>Usa il bundle zip o la dashboard dev (<code>./serve.sh</code>).</p></div>`;
  host.dataset.mounted = '1';
}

/* ---------- utils ---------- */
function debounce(fn, ms) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

/* ---------- cmd+K palette ---------- */
const PAL = { items: null, sel: 0, results: [] };

async function paletteItems() {
  if (PAL.items) return PAL.items;
  const items = TABS.map(t => ({ kind: 'tab', label: t.label, key: t.label.toLowerCase(), id: t.id }));
  try {
    const idx = await getJSON(manifest.index.pages);
    for (const [url, e] of Object.entries(idx.pages)) {
      items.push({
        kind: 'page', label: e.t || url, url,
        key: (url + ' ' + (e.t || '')).toLowerCase(),
        clicks: (e.gsc && e.gsc.clicks) || 0,
      });
    }
  } catch { /* index assente: solo tab */ }
  PAL.items = items;
  return items;
}

function paletteOpen() {
  $('#palette').hidden = false;
  const inp = $('#palette-input');
  inp.value = ''; PAL.sel = 0;
  paletteItems().then(() => paletteQuery(''));
  inp.focus();
}
function paletteClose() { $('#palette').hidden = true; }

function paletteQuery(q) {
  q = q.trim().toLowerCase();
  const items = PAL.items || [];
  let hits = q
    ? items.filter(i => i.key.includes(q))
    : items.filter(i => i.kind === 'tab');
  hits.sort((a, b) => (a.kind === 'tab' ? -1 : 0) - (b.kind === 'tab' ? -1 : 0)
    || (b.clicks || 0) - (a.clicks || 0));
  PAL.results = hits.slice(0, 20);
  PAL.sel = Math.min(PAL.sel, Math.max(0, PAL.results.length - 1));
  $('#palette-results').innerHTML = PAL.results.map((r, i) => `
    <div class="pal-item ${i === PAL.sel ? 'sel' : ''}" data-i="${i}">
      <span class="pal-kind">${r.kind === 'tab' ? 'tab' : 'pagina'}</span>
      <span class="pal-label">${esc(r.label)}</span>
      ${r.kind === 'page' ? `<span class="pal-url">${esc(r.url)}</span>` : ''}
    </div>`).join('') || '<div class="pal-empty">Nessun risultato.</div>';
  $$('.pal-item').forEach(el => {
    el.onclick = () => { PAL.sel = +el.dataset.i; paletteGo(); };
  });
}

function paletteGo() {
  const r = PAL.results[PAL.sel];
  if (!r) return;
  paletteClose();
  if (r.kind === 'tab') go(r.id);
  else location.hash = profileHref(r.url);
}

function paletteInit() {
  document.addEventListener('keydown', (ev) => {
    if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === 'k') {
      ev.preventDefault();
      $('#palette').hidden ? paletteOpen() : paletteClose();
      return;
    }
    if ($('#palette').hidden) return;
    if (ev.key === 'Escape') { paletteClose(); }
    else if (ev.key === 'ArrowDown') { ev.preventDefault(); PAL.sel = Math.min(PAL.sel + 1, PAL.results.length - 1); paletteQuery($('#palette-input').value); }
    else if (ev.key === 'ArrowUp') { ev.preventDefault(); PAL.sel = Math.max(PAL.sel - 1, 0); paletteQuery($('#palette-input').value); }
    else if (ev.key === 'Enter') { ev.preventDefault(); paletteGo(); }
  });
  $('#palette-input').addEventListener('input', debounce(() => {
    PAL.sel = 0; paletteQuery($('#palette-input').value);
  }, 60));
  $('#palette').addEventListener('click', (ev) => {
    if (ev.target.id === 'palette') paletteClose();
  });
}

/* ---------- boot ---------- */
const ROUTES = new Set([...TABS.map(t => t.id), 'page']);

function route() {
  const { id, params } = parseHash();
  go(ROUTES.has(id) ? id : 'overview', params);
}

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

  paletteInit();
  $('#theme-toggle').onclick = () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    localStorage.setItem('theme', next);
  };
  window.addEventListener('hashchange', route);
  route();
})();
