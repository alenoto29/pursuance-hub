<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>New-Transcript Dashboard — Pain Point Analysis</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         background: #fafafa; color: #1a1a1a; padding: 20px; line-height: 1.4; }
  h1 { font-size: 22px; margin-bottom: 8px; }
  .meta { color: #666; font-size: 13px; margin-bottom: 24px; }
  .filters { background: #fff; border: 1px solid #ddd; border-radius: 6px;
             padding: 12px; margin-bottom: 20px; display: flex; gap: 16px; flex-wrap: wrap; align-items: center; }
  .filters label { font-size: 13px; font-weight: 600; }
  .filters select, .filters input { padding: 6px 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 13px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .card { background: #fff; border: 1px solid #ddd; border-radius: 6px; padding: 16px; }
  .card h2 { font-size: 16px; margin-bottom: 12px; }
  .card.full { grid-column: 1 / -1; }
  canvas { max-width: 100%; }
  #drillDown { display: none; margin-top: 16px; max-height: 400px; overflow-y: auto;
               background: #f5f5f5; padding: 12px; border-radius: 4px; }
  .pp-item { background: #fff; border-left: 3px solid #999; padding: 8px 10px; margin-bottom: 6px; font-size: 13px; }
  .pp-item.convert { border-left-color: #2c7a3f; }
  .pp-item.no_convert { border-left-color: #c14d4d; }
  .pp-meta { color: #888; font-size: 11px; margin-top: 4px; }
  .heatmap-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .heatmap-table th, .heatmap-table td { padding: 4px 6px; border: 1px solid #eee; text-align: center; }
  .heatmap-table th { background: #f0f0f0; position: sticky; top: 0; }
  .heatmap-table th.label { text-align: left; }
  .heatmap-table td.label { text-align: left; font-weight: 600; }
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
</div>

<div class="grid">
  <div class="card full">
    <h2>Topic × Esito (convert / no_convert)</h2>
    <canvas id="chartTopicEsito" height="100"></canvas>
    <div id="drillDown"><strong>Pain point per topic selezionato:</strong><div id="ppList"></div></div>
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

<script>
const DATA = __DATA_JSON__;
window.__DATA__ = DATA;

// === Utils ===
function applyFilters(rows, predicate) {
  return rows.filter(predicate);
}

function currentFilters() {
  return {
    esito: document.getElementById('filterEsito').value,
    fornitore: document.getElementById('filterFornitore').value,
    search: document.getElementById('filterSearch').value.trim().toLowerCase(),
  };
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

// === Chart 1: Topic × Esito (stacked bar) ===
let chartTopicEsito;
function renderChart1() {
  const f = currentFilters();
  const pivot = DATA.pivot_topic_x_esito;
  let labels = Object.keys(pivot);

  // search filter on label
  if (f.search) {
    labels = labels.filter(l => l.toLowerCase().includes(f.search) ||
      (DATA.drill_down_painpoints[l] || []).some(pp =>
        (pp.text || '').toLowerCase().includes(f.search)));
  }

  // sort by total desc
  labels.sort((a, b) => {
    const sa = (pivot[a].convert || 0) + (pivot[a].no_convert || 0);
    const sb = (pivot[b].convert || 0) + (pivot[b].no_convert || 0);
    return sb - sa;
  });
  labels = labels.slice(0, 40);

  const convertData = labels.map(l => f.esito === 'no_convert' ? 0 : (pivot[l].convert || 0));
  const noConvertData = labels.map(l => f.esito === 'convert' ? 0 : (pivot[l].no_convert || 0));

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
          showDrillDown(labels[idx]);
        }
      },
    },
  });
}

// === Drill-down ===
function showDrillDown(topicLabel) {
  const f = currentFilters();
  const items = (DATA.drill_down_painpoints[topicLabel] || []).filter(pp => {
    if (f.esito !== 'all' && pp.esito !== f.esito) return false;
    if (f.fornitore !== 'all' && pp.fornitore !== f.fornitore) return false;
    if (f.search && !(pp.text || '').toLowerCase().includes(f.search)) return false;
    return true;
  });

  const host = document.getElementById('drillDown');
  const list = document.getElementById('ppList');
  list.innerHTML = `<p style="margin: 8px 0 12px 0;"><strong>${topicLabel}</strong> — ${items.length} pain point</p>`;
  items.slice(0, 200).forEach(pp => {
    const div = document.createElement('div');
    div.className = `pp-item ${pp.esito}`;
    div.innerHTML = `${escapeHtml(pp.text)}<div class="pp-meta">${pp.fornitore} | ${pp.category} | ${pp.esito} | evidence: "${escapeHtml((pp.evidence_span||'').slice(0,120))}"</div>`;
    list.appendChild(div);
  });
  host.style.display = 'block';
}

function escapeHtml(s) {
  return (s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

// === Heatmap topic × fornitore ===
function renderHeatmap() {
  const f = currentFilters();
  const pivot = DATA.pivot_topic_x_fornitore;
  let topics = Object.keys(pivot);
  if (f.search) {
    topics = topics.filter(t => t.toLowerCase().includes(f.search));
  }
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
    html += `<tr><td class="label">${escapeHtml(t)}</td>`;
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
}

// === Chart: Failure reason donut ===
let chartFailure;
function renderFailure() {
  const f = currentFilters();
  const fr = DATA.pivot_failure_reason_x_fornitore;
  const reasons = Object.keys(fr);
  const totals = reasons.map(r => {
    let total = 0;
    Object.entries(fr[r]).forEach(([forn, c]) => {
      if (f.fornitore === 'all' || forn === f.fornitore) total += c;
    });
    return total;
  });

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
  const fr = DATA.pivot_failure_reason_x_fornitore;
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

// === Bind filters ===
['filterEsito', 'filterFornitore', 'filterSearch'].forEach(id => {
  document.getElementById(id).addEventListener('input', () => {
    renderChart1(); renderHeatmap(); renderFailure(); renderFailureFornitore();
  });
});

// === Initial render ===
renderChart1();
renderHeatmap();
renderFailure();
renderFailureFornitore();
</script>

</body>
</html>
