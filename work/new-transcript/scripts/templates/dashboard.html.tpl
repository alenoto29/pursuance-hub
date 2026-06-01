<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>New-Transcript Dashboard — Pain Point Analysis</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --ink: #17201a;
    --muted: #69726d;
    --line: #dfe4df;
    --panel: #ffffff;
    --wash: #f3f5f1;
    --convert: #256d3b;
    --no-convert: #b64242;
    --accent: #315f72;
    --warn: #9a6b12;
  }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         background: var(--wash); color: var(--ink); padding: 20px; line-height: 1.4; }
  h1 { font-size: 22px; margin-bottom: 8px; }
  .meta { color: var(--muted); font-size: 13px; margin-bottom: 24px; }
  .filters { background: var(--panel); border: 1px solid var(--line); border-radius: 6px;
             padding: 12px; margin-bottom: 20px; display: flex; gap: 16px; flex-wrap: wrap; align-items: center; }
  .filters label { font-size: 13px; font-weight: 600; }
  .filters select, .filters input { padding: 6px 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 13px; }
  .filters .check { display: flex; gap: 6px; align-items: center; }
  .filters .check input { width: auto; }
  .stats { display: grid; grid-template-columns: repeat(5, minmax(120px, 1fr)); gap: 10px; margin-bottom: 20px; }
  .stat { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px; min-height: 74px; }
  .stat-label { color: var(--muted); font-size: 11px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase; }
  .stat-value { color: #111; font-size: 24px; line-height: 1.1; margin-top: 8px; font-weight: 750; }
  .stat-sub { color: var(--muted); font-size: 12px; margin-top: 4px; }
  .insights { display: grid; grid-template-columns: repeat(4, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px; }
  .insight { background: #fff; border: 1px solid var(--line); border-radius: 6px; padding: 14px; min-height: 132px; }
  .insight h3 { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .03em; margin-bottom: 10px; }
  .insight-main { font-size: 18px; font-weight: 760; line-height: 1.2; margin-bottom: 7px; }
  .insight-detail { color: var(--muted); font-size: 12px; }
  .insight-list { display: grid; gap: 7px; font-size: 12px; }
  .insight-row { display: grid; grid-template-columns: 1fr auto; gap: 10px; border-top: 1px solid #edf0ed; padding-top: 7px; }
  .insight-row:first-child { border-top: 0; padding-top: 0; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 16px; }
  .card h2 { font-size: 16px; margin-bottom: 12px; }
  .card.full { grid-column: 1 / -1; }
  canvas { max-width: 100%; }
  #drillDown { display: none; margin-top: 16px; max-height: 520px; overflow-y: auto;
               background: #f5f5f5; padding: 12px; border-radius: 4px; }
  .pp-item { background: #fff; border-left: 3px solid #999; padding: 10px 12px; margin-bottom: 8px; font-size: 13px; }
  .pp-item.convert { border-left-color: #2c7a3f; }
  .pp-item.no_convert { border-left-color: #c14d4d; }
  .pp-row { display: grid; grid-template-columns: 1fr auto; gap: 12px; align-items: start; }
  .pp-meta { color: #777; font-size: 11px; margin-top: 6px; }
  .pp-evidence { color: #555; margin-top: 6px; font-size: 12px; }
  .btn { border: 1px solid #bbb; background: #fff; color: #1a1a1a; border-radius: 4px; padding: 6px 9px;
         font-size: 12px; font-weight: 700; cursor: pointer; white-space: nowrap; }
  .btn:hover { border-color: #777; background: #f7f7f7; }
  .btn.primary { border-color: #1f5f36; background: #2c7a3f; color: #fff; }
  .btn.ghost { color: #555; }
  .btn.small { padding: 4px 7px; font-size: 11px; }
  .topic-table-wrap { max-height: 520px; overflow: auto; border: 1px solid #edf0ed; border-radius: 4px; }
  .topic-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .topic-table th, .topic-table td { padding: 8px 9px; border-bottom: 1px solid #edf0ed; text-align: right; }
  .topic-table th { position: sticky; top: 0; background: #f7f8f6; color: #4d5852; font-size: 11px; text-transform: uppercase; letter-spacing: .025em; z-index: 1; }
  .topic-table th:first-child, .topic-table td:first-child { text-align: left; }
  .topic-table tbody tr:hover { background: #f8faf7; }
  .topic-name { font-weight: 700; max-width: 480px; }
  .topic-sub { color: var(--muted); font-size: 11px; margin-top: 2px; }
  .ratio-bar { height: 6px; background: #ecefed; border-radius: 999px; overflow: hidden; min-width: 90px; }
  .ratio-bar span { display: block; height: 100%; background: var(--no-convert); }
  .heatmap-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .heatmap-table th, .heatmap-table td { padding: 4px 6px; border: 1px solid #eee; text-align: center; }
  .heatmap-table th { background: #f0f0f0; position: sticky; top: 0; }
  .heatmap-table th.label { text-align: left; }
  .heatmap-table td.label { text-align: left; font-weight: 600; cursor: pointer; }
  .heatmap-table td.label:hover { text-decoration: underline; }
  .drawer-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,.32); display: none; z-index: 20; }
  .drawer { position: fixed; top: 0; right: 0; width: min(920px, 96vw); height: 100vh; background: #fff;
            box-shadow: -20px 0 60px rgba(0,0,0,.18); transform: translateX(100%); transition: transform .18s ease;
            z-index: 21; display: grid; grid-template-rows: auto auto 1fr; border-left: 1px solid #ddd; }
  .drawer.open { transform: translateX(0); }
  .drawer-backdrop.open { display: block; }
  .drawer-head { padding: 16px; border-bottom: 1px solid #e6e6e6; display: grid; gap: 10px; }
  .drawer-title { display: flex; justify-content: space-between; gap: 12px; align-items: start; }
  .drawer-title h2 { font-size: 17px; line-height: 1.25; }
  .badge { display: inline-block; padding: 3px 7px; border-radius: 999px; font-size: 11px; font-weight: 750; }
  .badge.convert { background: #e8f3ec; color: #1f6d39; }
  .badge.no_convert { background: #f8e9e9; color: #9f3535; }
  .drawer-meta { color: #666; display: flex; gap: 8px; flex-wrap: wrap; font-size: 12px; }
  .selected-evidence { background: #f8f5e8; border-top: 1px solid #eee1ad; border-bottom: 1px solid #eee1ad;
                       padding: 12px 16px; font-size: 13px; }
  .selected-evidence strong { display: block; margin-bottom: 5px; }
  .drawer-body { min-height: 0; display: grid; grid-template-columns: 280px 1fr; }
  .transcript-points { border-right: 1px solid #e6e6e6; padding: 12px; overflow: auto; background: #fbfbfb; }
  .transcript-points h3 { font-size: 12px; margin-bottom: 8px; color: #555; text-transform: uppercase; letter-spacing: .03em; }
  .point-chip { width: 100%; text-align: left; border: 1px solid #ddd; background: #fff; border-radius: 4px;
                padding: 8px; margin-bottom: 7px; font-size: 12px; cursor: pointer; }
  .point-chip.active { border-color: #2c7a3f; box-shadow: inset 3px 0 0 #2c7a3f; }
  .transcript-box { padding: 16px; overflow: auto; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
                    white-space: pre-wrap; font-size: 12px; line-height: 1.65; background: #fff; }
  mark.evidence-hit { background: #ffe66d; color: #111; padding: 1px 2px; border-radius: 2px; }
  mark.evidence-approx { background: #ffd1a6; color: #111; padding: 1px 2px; border-radius: 2px; }
  .empty-state { color: #777; padding: 16px; font-size: 13px; }
  @media (max-width: 860px) {
    .stats { grid-template-columns: repeat(2, minmax(120px, 1fr)); }
    .insights { grid-template-columns: 1fr; }
    .grid { grid-template-columns: 1fr; }
    .drawer-body { grid-template-columns: 1fr; }
    .transcript-points { max-height: 220px; border-right: 0; border-bottom: 1px solid #e6e6e6; }
  }
</style>
</head>
<body>

<h1>Pain Point Analysis — Centralino Papernest</h1>
<div class="meta" id="metaBar">Loading…</div>

<div class="filters">
  <label>Esito:
    <select id="filterEsito">
      <option value="all">Tutti</option>
      <option value="convert">Convertiti</option>
      <option value="no_convert">Non convertiti</option>
    </select>
  </label>
  <label>Fornitore:
    <select id="filterFornitore"><option value="all">Tutti</option></select>
  </label>
  <label>Ricerca pain point:
    <input type="text" id="filterSearch" placeholder="keyword..." size="20">
  </label>
  <label>Ordina topic:
    <select id="sortTopics">
      <option value="volume">Volume</option>
      <option value="no_convert_share">No convert %</option>
      <option value="convert_share">Convert %</option>
      <option value="lift_no_convert">Lift no convert</option>
    </select>
  </label>
  <label class="check">
    <input type="checkbox" id="hideOutlier" checked>
    Nascondi outlier
  </label>
</div>

<div class="stats">
  <div class="stat"><div class="stat-label">Transcript filtrati</div><div class="stat-value" id="statTranscripts">0</div><div class="stat-sub" id="statTranscriptsSub">0 convert / 0 no_convert</div></div>
  <div class="stat"><div class="stat-label">Pain point</div><div class="stat-value" id="statPainpoints">0</div><div class="stat-sub">estratti nel filtro corrente</div></div>
  <div class="stat"><div class="stat-label">Topic visibili</div><div class="stat-value" id="statTopics">0</div><div class="stat-sub">con almeno 1 pain point</div></div>
  <div class="stat"><div class="stat-label">Fornitori</div><div class="stat-value" id="statFornitori">0</div><div class="stat-sub">nel filtro corrente</div></div>
  <div class="stat"><div class="stat-label">Transcript leggibili</div><div class="stat-value" id="statReadable">0</div><div class="stat-sub">con testo cleaned embedded</div></div>
</div>

<div class="insights">
  <div class="insight" id="insightNoConvert"></div>
  <div class="insight" id="insightConvert"></div>
  <div class="insight" id="insightSupplier"></div>
  <div class="insight" id="insightQuality"></div>
</div>

<div class="grid">
  <div class="card full">
    <h2>Topic × Esito (convert / no_convert)</h2>
    <canvas id="chartTopicEsito" height="100"></canvas>
    <div id="drillDown"><strong>Pain point per topic selezionato:</strong><div id="ppList"></div></div>
  </div>

  <div class="card full">
    <h2>Topic explorer</h2>
    <div id="topicTableHost"></div>
  </div>

  <div class="card full">
    <h2>Topic × Fornitore — heatmap</h2>
    <div id="heatmapHost" style="max-height: 500px; overflow: auto;"></div>
  </div>

  <div class="card">
    <h2>Failure reason — distribuzione</h2>
    <canvas id="chartFailure"></canvas>
  </div>

  <div class="card">
    <h2>Failure reason × Fornitore (top fornitori)</h2>
    <canvas id="chartFailureFornitore"></canvas>
  </div>
</div>

<div class="drawer-backdrop" id="transcriptBackdrop"></div>
<aside class="drawer" id="transcriptDrawer" aria-hidden="true">
  <div class="drawer-head">
    <div class="drawer-title">
      <h2 id="drawerTitle">Transcript</h2>
      <button type="button" class="btn ghost" id="closeDrawer">Chiudi</button>
    </div>
    <div class="drawer-meta" id="drawerMeta"></div>
  </div>
  <div class="selected-evidence" id="selectedEvidence"></div>
  <div class="drawer-body">
    <div class="transcript-points">
      <h3>Pain point nella chiamata</h3>
      <div id="transcriptPointList"></div>
    </div>
    <div class="transcript-box" id="transcriptBox"></div>
  </div>
</aside>

<script>
const DATA = __DATA_JSON__;
window.__DATA__ = DATA;
const ROWS = Object.values(DATA.row_index || {});
const ALL_PAINPOINTS = Object.entries(DATA.drill_down_painpoints || {}).flatMap(([topic, items]) =>
  (items || []).map((pp, index) => ({ ...pp, topic_label: topic, item_id: `${topic}::${pp.row_id}::${index}` }))
);
let selectedTopicLabel = null;
let activeTranscriptRowId = null;
let activePainpointKey = null;

// === Utils ===
function currentFilters() {
  return {
    esito: document.getElementById('filterEsito').value,
    fornitore: document.getElementById('filterFornitore').value,
    search: document.getElementById('filterSearch').value.trim().toLowerCase(),
    sortTopics: document.getElementById('sortTopics').value,
    hideOutlier: document.getElementById('hideOutlier').checked,
  };
}

function isOutlierTopic(label) {
  return (label || '').toLowerCase().includes('outlier') ||
    (label || '').toLowerCase().includes('singleton') ||
    (label || '').toLowerCase().includes('unici');
}

function pointMatchesFilters(pp, f) {
  if (f.esito !== 'all' && pp.esito !== f.esito) return false;
  if (f.fornitore !== 'all' && pp.fornitore !== f.fornitore) return false;
  if (f.hideOutlier && isOutlierTopic(pp.topic_label)) return false;
  if (f.search) {
    const haystack = [pp.topic_label, pp.text, pp.evidence_span, pp.category, pp.fornitore, pp.row_id]
      .filter(Boolean).join(' ').toLowerCase();
    if (!haystack.includes(f.search)) return false;
  }
  return true;
}

function rowMatchesFilters(row, f, rowIdsFromSearch) {
  if (f.esito !== 'all' && row.esito !== f.esito) return false;
  if (f.fornitore !== 'all' && row.fornitore !== f.fornitore) return false;
  if (f.search && rowIdsFromSearch && !rowIdsFromSearch.has(row.row_id)) return false;
  return true;
}

function filteredPainpoints() {
  const f = currentFilters();
  return ALL_PAINPOINTS.filter(pp => pointMatchesFilters(pp, f));
}

function filteredRows(points) {
  const f = currentFilters();
  const rowIdsFromSearch = f.search ? new Set(points.map(pp => pp.row_id)) : null;
  return ROWS.filter(row => rowMatchesFilters(row, f, rowIdsFromSearch));
}

function uniqueCount(values) {
  return new Set(values.filter(Boolean)).size;
}

function uniquePainpoints(points) {
  const seen = new Set();
  return points.filter(pp => {
    const key = `${pp.row_id}|${pp.text}|${pp.evidence_span}|${pp.category}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function groupCount(values) {
  return values.reduce((acc, value) => {
    if (value) acc[value] = (acc[value] || 0) + 1;
    return acc;
  }, {});
}

function topEntry(counts) {
  return Object.entries(counts).sort((a, b) => b[1] - a[1])[0] || ['', 0];
}

function pct(value) {
  return `${Math.round(value * 100)}%`;
}

function buildTopicRows() {
  const grouped = {};
  uniquePainpoints(filteredPainpoints()).forEach(pp => {
    grouped[pp.topic_label] ||= { topic: pp.topic_label, total: 0, convert: 0, no_convert: 0, fornitori: {}, categories: {} };
    const row = grouped[pp.topic_label];
    row.total += 1;
    row[pp.esito] = (row[pp.esito] || 0) + 1;
    row.fornitori[pp.fornitore] = (row.fornitori[pp.fornitore] || 0) + 1;
    row.categories[pp.category] = (row.categories[pp.category] || 0) + 1;
  });
  const allPoints = uniquePainpoints(filteredPainpoints());
  const baselineNoConvert = allPoints.length ? allPoints.filter(pp => pp.esito === 'no_convert').length / allPoints.length : 0;
  const rows = Object.values(grouped).map(row => {
    const noConvertShare = row.total ? row.no_convert / row.total : 0;
    const convertShare = row.total ? row.convert / row.total : 0;
    const [topSupplier, topSupplierCount] = topEntry(row.fornitori);
    const [topCategory] = topEntry(row.categories);
    return {
      ...row,
      noConvertShare,
      convertShare,
      liftNoConvert: noConvertShare - baselineNoConvert,
      topSupplier,
      topSupplierCount,
      topCategory,
    };
  });
  const sort = currentFilters().sortTopics;
  rows.sort((a, b) => {
    if (sort === 'no_convert_share') return (b.noConvertShare - a.noConvertShare) || (b.total - a.total);
    if (sort === 'convert_share') return (b.convertShare - a.convertShare) || (b.total - a.total);
    if (sort === 'lift_no_convert') return (b.liftNoConvert - a.liftNoConvert) || (b.total - a.total);
    return b.total - a.total;
  });
  return rows;
}

// === Meta bar ===
document.getElementById('metaBar').textContent =
  `Transcript: ${DATA.meta.total_transcripts} (${DATA.meta.total_convert} convert / ${DATA.meta.total_no_convert} no_convert) | ` +
  `Topic: ${DATA.meta.total_topics} | Painpoint: ${DATA.meta.total_painpoints}`;

// === Populate fornitore filter ===
const fornitoreSelect = document.getElementById('filterFornitore');
DATA.meta.fornitori.forEach(f => {
  const opt = document.createElement('option');
  opt.value = f; opt.textContent = f;
  fornitoreSelect.appendChild(opt);
});

// === Filter-aware stats ===
function renderStats() {
  const points = filteredPainpoints();
  const uniquePoints = uniquePainpoints(points);
  const rows = filteredRows(points);
  const convert = rows.filter(r => r.esito === 'convert').length;
  const noConvert = rows.filter(r => r.esito === 'no_convert').length;
  document.getElementById('statTranscripts').textContent = rows.length;
  document.getElementById('statTranscriptsSub').textContent = `${convert} convert / ${noConvert} no_convert`;
  document.getElementById('statPainpoints').textContent = uniquePoints.length;
  document.getElementById('statTopics').textContent = uniqueCount(points.map(pp => pp.topic_label));
  document.getElementById('statFornitori').textContent = uniqueCount(rows.map(r => r.fornitore));
  document.getElementById('statReadable').textContent = uniqueCount(uniquePoints.filter(pp => DATA.transcripts[pp.row_id]).map(pp => pp.row_id));
}

function renderInsights() {
  const rows = buildTopicRows();
  const substantial = rows.filter(row => row.total >= 8);
  const noConvert = substantial.slice().sort((a, b) => (b.noConvertShare - a.noConvertShare) || (b.no_convert - a.no_convert)).slice(0, 3);
  const convert = substantial.slice().sort((a, b) => (b.convertShare - a.convertShare) || (b.convert - a.convert)).slice(0, 3);
  const supplierCounts = groupCount(uniquePainpoints(filteredPainpoints()).map(pp => pp.fornitore));
  const [topSupplier, topSupplierCount] = topEntry(supplierCounts);
  const q = DATA.quality || {};
  const evidence = q.evidence || {};
  const evidenceTotal = Object.values(evidence).reduce((a, b) => a + b, 0);
  const strongMatches = (evidence.exact || 0) + (evidence.case || 0) + (evidence.normalized || 0);
  const matchRate = evidenceTotal ? strongMatches / evidenceTotal : 0;

  document.getElementById('insightNoConvert').innerHTML = `
    <h3>Friction no convert</h3>
    <div class="insight-list">${renderInsightRows(noConvert, row => `${row.no_convert} no convert`, row => pct(row.noConvertShare))}</div>
  `;
  document.getElementById('insightConvert').innerHTML = `
    <h3>Friction convertita</h3>
    <div class="insight-list">${renderInsightRows(convert, row => `${row.convert} convert`, row => pct(row.convertShare))}</div>
  `;
  document.getElementById('insightSupplier').innerHTML = `
    <h3>Fornitore dominante</h3>
    <div class="insight-main">${escapeHtml(topSupplier || 'n/d')}</div>
    <div class="insight-detail">${topSupplierCount || 0} pain point nel filtro corrente</div>
  `;
  document.getElementById('insightQuality').innerHTML = `
    <h3>Qualità estrazione</h3>
    <div class="insight-main">${pct(matchRate)} evidence forti</div>
    <div class="insight-detail">${q.analysis_count || 0}/${q.cleaned_count || 0} transcript analizzati · ${(evidence.not_found || 0)} evidence non trovate · ${(q.empty_painpoint_files || 0)} vuoti</div>
  `;
}

function renderInsightRows(rows, leftFn, rightFn) {
  if (!rows.length) return '<div class="empty-state">Nessun segmento sufficiente.</div>';
  return rows.map(row => `
    <div class="insight-row">
      <span>${escapeHtml(row.topic)}<br><span class="insight-detail">${escapeHtml(leftFn(row))}</span></span>
      <strong>${escapeHtml(rightFn(row))}</strong>
    </div>
  `).join('');
}

function renderTopicTable() {
  const rows = buildTopicRows().slice(0, 120);
  if (!rows.length) {
    document.getElementById('topicTableHost').innerHTML = '<div class="empty-state">Nessun topic nel filtro corrente.</div>';
    return;
  }
  let html = '<div class="topic-table-wrap"><table class="topic-table"><thead><tr>' +
    '<th>Topic</th><th>Totale</th><th>Convert</th><th>No convert</th><th>No convert %</th><th>Top fornitore</th><th></th>' +
    '</tr></thead><tbody>';
  rows.forEach(row => {
    html += `<tr>
      <td><div class="topic-name">${escapeHtml(row.topic)}</div><div class="topic-sub">${escapeHtml(row.topCategory || 'other')}</div></td>
      <td>${row.total}</td>
      <td>${row.convert}</td>
      <td>${row.no_convert}</td>
      <td><div>${pct(row.noConvertShare)}</div><div class="ratio-bar"><span style="width:${Math.round(row.noConvertShare * 100)}%"></span></div></td>
      <td>${escapeHtml(row.topSupplier || '')}<div class="topic-sub">${row.topSupplierCount || 0} pp</div></td>
      <td><button type="button" class="btn small topic-open" data-topic="${escapeHtml(row.topic)}">Apri</button></td>
    </tr>`;
  });
  html += '</tbody></table></div>';
  document.getElementById('topicTableHost').innerHTML = html;
  document.querySelectorAll('.topic-open').forEach(btn => {
    btn.addEventListener('click', () => showDrillDown(btn.dataset.topic));
  });
}

// === Chart 1: Topic × Esito (stacked bar) ===
let chartTopicEsito;
function renderChart1() {
  const f = currentFilters();
  const topicRows = buildTopicRows().slice(0, 40);
  const labels = topicRows.map(row => row.topic);
  const convertData = topicRows.map(row => f.esito === 'no_convert' ? 0 : row.convert);
  const noConvertData = topicRows.map(row => f.esito === 'convert' ? 0 : row.no_convert);

  if (chartTopicEsito) chartTopicEsito.destroy();
  const ctx = document.getElementById('chartTopicEsito').getContext('2d');
  chartTopicEsito = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { label: 'Convert', data: convertData, backgroundColor: '#2c7a3f' },
        { label: 'No convert', data: noConvertData, backgroundColor: '#c14d4d' },
      ],
    },
    options: {
      responsive: true,
      scales: { x: { stacked: true, ticks: { autoSkip: false, maxRotation: 60, minRotation: 45 } },
                 y: { stacked: true } },
      onClick: (evt, els) => {
        if (els.length) {
          const idx = els[0].index;
          selectedTopicLabel = labels[idx];
          showDrillDown(labels[idx]);
        }
      },
    },
  });
}

// === Drill-down ===
function showDrillDown(topicLabel) {
  selectedTopicLabel = topicLabel;
  const f = currentFilters();
  const items = uniquePainpoints(ALL_PAINPOINTS.filter(pp => pp.topic_label === topicLabel && pointMatchesFilters(pp, f)));

  const host = document.getElementById('drillDown');
  const list = document.getElementById('ppList');
  list.innerHTML = `<p style="margin: 8px 0 12px 0;"><strong>${topicLabel}</strong> — ${items.length} pain point</p>`;
  if (!items.length) {
    list.innerHTML += '<div class="empty-state">Nessun pain point nel filtro corrente.</div>';
    host.style.display = 'block';
    return;
  }
  items.slice(0, 200).forEach(pp => {
    const div = document.createElement('div');
    div.className = `pp-item ${pp.esito}`;
    div.innerHTML = `
      <div class="pp-row">
        <div>
          <strong>${escapeHtml(pp.text)}</strong>
          <div class="pp-meta">${escapeHtml(pp.fornitore)} | ${escapeHtml(pp.category)} | ${escapeHtml(pp.esito)} | row ${escapeHtml(pp.row_id)}</div>
          <div class="pp-evidence">evidence: "${escapeHtml((pp.evidence_span || '').slice(0, 180))}"</div>
        </div>
        <button type="button" class="btn primary pp-open" data-item-id="${escapeHtml(pp.item_id)}">Leggi transcript</button>
      </div>`;
    list.appendChild(div);
  });
  host.style.display = 'block';
  list.querySelectorAll('.pp-open').forEach(btn => {
    btn.addEventListener('click', () => {
      const point = ALL_PAINPOINTS.find(pp => pp.item_id === btn.dataset.itemId);
      if (point) openTranscript(point);
    });
  });
}

function escapeHtml(s) {
  return (s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

// === Heatmap topic × fornitore ===
function renderHeatmap() {
  const f = currentFilters();
  const pivot = {};
  uniquePainpoints(filteredPainpoints()).forEach(pp => {
    pivot[pp.topic_label] ||= {};
    pivot[pp.topic_label][pp.fornitore] = (pivot[pp.topic_label][pp.fornitore] || 0) + 1;
  });
  let topics = Object.keys(pivot);
  // sort topics by total
  topics.sort((a, b) => {
    const sa = Object.values(pivot[a]).reduce((x,y)=>x+y,0);
    const sb = Object.values(pivot[b]).reduce((x,y)=>x+y,0);
    return sb - sa;
  });
  topics = topics.slice(0, 50);

  let fornitori = DATA.meta.fornitori;
  if (f.fornitore !== 'all') fornitori = [f.fornitore];

  // calcola top 12 fornitori by total counts (per leggibilità)
  const fornitoreTotals = {};
  fornitori.forEach(fr => {
    fornitoreTotals[fr] = topics.reduce((sum, t) => sum + (pivot[t][fr] || 0), 0);
  });
  fornitori = fornitori.slice().sort((a,b) => fornitoreTotals[b] - fornitoreTotals[a]).slice(0, 12);

  // build table
  let html = '<table class="heatmap-table"><thead><tr><th class="label">Topic</th>';
  fornitori.forEach(fr => { html += `<th>${escapeHtml(fr)}</th>`; });
  html += '</tr></thead><tbody>';

  // max for color scale
  let maxVal = 1;
  topics.forEach(t => fornitori.forEach(fr => { maxVal = Math.max(maxVal, pivot[t][fr] || 0); }));

  topics.forEach(t => {
    html += `<tr><td class="label" data-topic="${escapeHtml(t)}">${escapeHtml(t)}</td>`;
    fornitori.forEach(fr => {
      const v = pivot[t][fr] || 0;
      const intensity = v / maxVal;
      const bg = `rgba(44, 122, 63, ${intensity})`;  // green scale
      html += `<td style="background:${bg};color:${intensity > 0.5 ? '#fff' : '#333'}">${v || ''}</td>`;
    });
    html += '</tr>';
  });
  html += '</tbody></table>';
  document.getElementById('heatmapHost').innerHTML = html;
  document.querySelectorAll('#heatmapHost td.label').forEach(td => {
    td.addEventListener('click', () => showDrillDown(td.dataset.topic));
  });
}

// === Chart: Failure reason donut ===
let chartFailure;
function renderFailure() {
  const f = currentFilters();
  const points = filteredPainpoints();
  const rows = filteredRows(points);
  const counts = {};
  rows.forEach(row => {
    const reason = row.sale_failure_reason_llm || 'Unknown';
    counts[reason] = (counts[reason] || 0) + 1;
  });
  const reasons = Object.keys(counts).sort((a, b) => counts[b] - counts[a]);
  const totals = reasons.map(r => counts[r]);

  if (chartFailure) chartFailure.destroy();
  const ctx = document.getElementById('chartFailure').getContext('2d');
  chartFailure = new Chart(ctx, {
    type: 'doughnut',
    data: { labels: reasons, datasets: [{ data: totals,
      backgroundColor: ['#c14d4d','#e89c5e','#dab85a','#5b9bd5','#7a5b9b','#5b9b7a','#9b5b7a','#a0a0a0','#666','#444','#d0a0a0','#a0d0a0','#a0a0d0','#d0d0a0'] }] },
    options: { plugins: { legend: { position: 'right', labels: { font: { size: 10 } } } } },
  });
}

// === Chart: Failure reason × Top fornitori (grouped bar) ===
let chartFailureFornitore;
function renderFailureFornitore() {
  const f = currentFilters();
  const points = filteredPainpoints();
  const rows = filteredRows(points);
  const fr = {};
  rows.forEach(row => {
    const reason = row.sale_failure_reason_llm || 'Unknown';
    fr[reason] ||= {};
    fr[reason][row.fornitore] = (fr[reason][row.fornitore] || 0) + 1;
  });
  const reasons = Object.keys(fr);

  // top 6 fornitori
  const fornitoreTotals = {};
  reasons.forEach(r => Object.entries(fr[r]).forEach(([forn, c]) => {
    fornitoreTotals[forn] = (fornitoreTotals[forn] || 0) + c;
  }));
  let topForn = Object.keys(fornitoreTotals).sort((a,b)=>fornitoreTotals[b]-fornitoreTotals[a]).slice(0, 6);
  if (f.fornitore !== 'all') topForn = [f.fornitore];

  const datasets = topForn.map((forn, i) => ({
    label: forn,
    data: reasons.map(r => (fr[r][forn] || 0)),
    backgroundColor: ['#c14d4d','#e89c5e','#dab85a','#5b9bd5','#7a5b9b','#5b9b7a'][i],
  }));

  if (chartFailureFornitore) chartFailureFornitore.destroy();
  const ctx = document.getElementById('chartFailureFornitore').getContext('2d');
  chartFailureFornitore = new Chart(ctx, {
    type: 'bar',
    data: { labels: reasons, datasets },
    options: { scales: { x: { ticks: { font: { size: 10 } } } } },
  });
}

// === Transcript drawer ===
function openTranscript(point) {
  activeTranscriptRowId = point.row_id;
  activePainpointKey = point.item_id;
  renderTranscriptDrawer(point);
  document.getElementById('transcriptBackdrop').classList.add('open');
  document.getElementById('transcriptDrawer').classList.add('open');
  document.getElementById('transcriptDrawer').setAttribute('aria-hidden', 'false');
}

function closeTranscript() {
  document.getElementById('transcriptBackdrop').classList.remove('open');
  document.getElementById('transcriptDrawer').classList.remove('open');
  document.getElementById('transcriptDrawer').setAttribute('aria-hidden', 'true');
}

function renderTranscriptDrawer(point) {
  const row = DATA.row_index[point.row_id] || {};
  const transcript = DATA.transcripts[point.row_id] || '';
  const sameTranscript = dedupePoints(ALL_PAINPOINTS.filter(pp => pp.row_id === point.row_id));
  const title = point.text || point.topic_label || 'Pain point';
  document.getElementById('drawerTitle').textContent = title;
  document.getElementById('drawerMeta').innerHTML = `
    <span class="badge ${escapeHtml(row.esito || point.esito)}">${escapeHtml(row.esito || point.esito || 'unknown')}</span>
    <span>${escapeHtml(row.fornitore || point.fornitore || 'unknown')}</span>
    <span>${escapeHtml(point.category || 'other')}</span>
    <span>row ${escapeHtml(point.row_id)}</span>
    ${row.url ? `<a href="${escapeHtml(row.url)}" target="_blank" rel="noopener">URL sorgente</a>` : ''}
  `;
  document.getElementById('selectedEvidence').innerHTML = `
    <strong>Evidence selezionata</strong>
    <div>${escapeHtml(point.evidence_span || 'Nessuna evidence disponibile')}</div>
  `;

  const pointList = document.getElementById('transcriptPointList');
  pointList.innerHTML = '';
  sameTranscript.forEach(pp => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `point-chip ${pp.item_id === point.item_id ? 'active' : ''}`;
    btn.textContent = pp.text || pp.topic_label || 'Pain point';
    btn.addEventListener('click', () => {
      activePainpointKey = pp.item_id;
      renderTranscriptDrawer(pp);
    });
    pointList.appendChild(btn);
  });

  const box = document.getElementById('transcriptBox');
  if (!transcript) {
    box.innerHTML = '<div class="empty-state">Transcript cleaned non disponibile per questo pain point.</div>';
    return;
  }
  const rendered = highlightTranscript(transcript, point.evidence_span || '');
  const note = rendered.status === 'exact' ? '' :
    rendered.status === 'approx' ? '<div class="empty-state">Match evidence approssimato: evidenzio la riga più vicina.</div>' :
    '<div class="empty-state">Evidence non trovata nel testo cleaned: mostro il transcript senza highlight.</div>';
  box.innerHTML = note + rendered.html;
}

function dedupePoints(points) {
  const seen = new Set();
  return points.filter(pp => {
    const key = `${pp.text}|${pp.evidence_span}|${pp.category}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function highlightTranscript(text, evidence) {
  const range = findEvidenceRange(text, evidence) || findApproxEvidenceRange(text, evidence);
  if (!range) return { html: escapeHtml(text), status: 'none' };
  const cls = range.approx ? 'evidence-approx' : 'evidence-hit';
  return {
    html: escapeHtml(text.slice(0, range.start)) +
      `<mark class="${cls}">` + escapeHtml(text.slice(range.start, range.end)) + '</mark>' +
      escapeHtml(text.slice(range.end)),
    status: range.approx ? 'approx' : 'exact',
  };
}

function findEvidenceRange(text, evidence) {
  if (!text || !evidence) return null;
  let idx = text.indexOf(evidence);
  if (idx >= 0) return { start: idx, end: idx + evidence.length };
  idx = text.toLowerCase().indexOf(evidence.toLowerCase());
  if (idx >= 0) return { start: idx, end: idx + evidence.length };

  const indexedText = buildSearchIndex(text);
  const indexedEvidence = buildSearchIndex(evidence);
  const needle = indexedEvidence.norm.trim();
  if (!needle) return null;
  const normIdx = indexedText.norm.indexOf(needle);
  if (normIdx < 0) return null;
  const start = indexedText.map[normIdx];
  const end = (indexedText.map[normIdx + needle.length - 1] || start) + 1;
  return { start, end };
}

function buildSearchIndex(str) {
  let norm = '';
  const map = [];
  let lastSpace = true;
  for (let i = 0; i < str.length; i++) {
    const ch = str[i].toLowerCase();
    if (/[\p{L}\p{N}]/u.test(ch)) {
      norm += ch;
      map.push(i);
      lastSpace = false;
    } else if (!lastSpace) {
      norm += ' ';
      map.push(i);
      lastSpace = true;
    }
  }
  return { norm, map };
}

function findApproxEvidenceRange(text, evidence) {
  const tokens = tokenize(evidence);
  if (tokens.length < 3) return null;
  let best = null;
  let offset = 0;
  text.split('\n').forEach(line => {
    const lineTokens = new Set(tokenize(line));
    const overlap = tokens.filter(t => lineTokens.has(t)).length;
    const score = overlap / tokens.length;
    if (!best || score > best.score) {
      best = { score, overlap, start: offset, end: offset + line.length };
    }
    offset += line.length + 1;
  });
  if (best && best.overlap >= 3 && best.score >= 0.35) {
    return { start: best.start, end: best.end, approx: true };
  }
  return null;
}

function tokenize(s) {
  return (s || '').toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) || [];
}

// === Bind filters ===
['filterEsito', 'filterFornitore', 'filterSearch', 'sortTopics', 'hideOutlier'].forEach(id => {
  document.getElementById(id).addEventListener('input', () => {
    renderStats(); renderInsights(); renderChart1(); renderTopicTable(); renderHeatmap(); renderFailure(); renderFailureFornitore();
    if (selectedTopicLabel) showDrillDown(selectedTopicLabel);
  });
});
document.getElementById('closeDrawer').addEventListener('click', closeTranscript);
document.getElementById('transcriptBackdrop').addEventListener('click', closeTranscript);
document.addEventListener('keydown', evt => {
  if (evt.key === 'Escape') closeTranscript();
});

// === Initial render ===
renderStats();
renderInsights();
renderChart1();
renderTopicTable();
renderHeatmap();
renderFailure();
renderFailureFornitore();
</script>

</body>
</html>
