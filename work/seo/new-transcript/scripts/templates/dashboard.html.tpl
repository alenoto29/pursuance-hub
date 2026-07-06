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
    --muted: #65716b;
    --line: #d9e0dc;
    --panel: #ffffff;
    --panel-2: #f8faf8;
    --wash: #eef2ef;
    --convert: #256d3b;
    --no-convert: #b64242;
    --accent: #315f72;
    --accent-soft: #e8f1f4;
    --warn: #9a6b12;
    --focus: #d88728;
  }
  html { scroll-behavior: smooth; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         background:
           radial-gradient(circle at 12% -10%, rgba(49, 95, 114, .14), transparent 32rem),
           linear-gradient(180deg, #f8faf9 0%, var(--wash) 320px, #edf1ee 100%);
         color: var(--ink); padding: 22px; line-height: 1.4; }
  .app-shell { max-width: 1480px; margin: 0 auto; }
  .hero { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 24px; align-items: end; margin-bottom: 14px; }
  h1 { font-size: clamp(26px, 3vw, 40px); line-height: 1; margin-bottom: 10px; letter-spacing: 0; text-wrap: balance; }
  .meta { color: var(--muted); font-size: 13px; max-width: 78ch; }
  .jump-nav { display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; }
  .jump-nav a { color: #24342b; text-decoration: none; background: rgba(255,255,255,.76); border: 1px solid var(--line);
                border-radius: 5px; padding: 8px 10px; font-size: 12px; font-weight: 750; transition: border-color .18s ease, transform .18s ease, background .18s ease; }
  .jump-nav a:hover, .jump-nav a:focus { background: #fff; border-color: #8ea29a; transform: translateY(-1px); outline: none; }
  .filters { position: sticky; top: 10px; z-index: 10; background: rgba(255,255,255,.92); border: 1px solid var(--line); border-radius: 8px;
             padding: 12px; margin-bottom: 18px; display: grid; grid-template-columns: repeat(5, minmax(140px, 1fr)) auto;
             gap: 10px; align-items: end; box-shadow: 0 16px 40px rgba(26, 42, 32, .08); backdrop-filter: blur(12px); }
  .filters label { font-size: 12px; font-weight: 760; color: #314039; display: grid; gap: 5px; }
  .filters select, .filters input { width: 100%; padding: 8px 9px; border: 1px solid #c6d0ca; border-radius: 5px; font-size: 13px; background: #fff; color: var(--ink); }
  .filters select:focus, .filters input:focus, .btn:focus { outline: 2px solid rgba(216, 135, 40, .38); outline-offset: 2px; }
  .filters .check { display: flex; gap: 6px; align-items: center; }
  .filters .check input { width: auto; }
  .active-filters { grid-column: 1 / -1; display: flex; gap: 6px; flex-wrap: wrap; min-height: 0; }
  .filter-chip { display: inline-flex; align-items: center; gap: 5px; background: #edf3f0; color: #30443a; border: 1px solid #d4ddd8;
                 border-radius: 5px; padding: 4px 7px; font-size: 11px; font-weight: 720; }
  .stats { display: grid; grid-template-columns: repeat(5, minmax(120px, 1fr)); gap: 10px; margin-bottom: 20px; }
  .stat { background: rgba(255,255,255,.84); border: 1px solid var(--line); border-radius: 8px; padding: 13px; min-height: 76px; }
  .stat-label { color: var(--muted); font-size: 11px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase; }
  .stat-value { color: #111; font-size: 25px; line-height: 1.1; margin-top: 8px; font-weight: 780; font-variant-numeric: tabular-nums; }
  .stat-sub { color: var(--muted); font-size: 12px; margin-top: 4px; }
  .insights { display: grid; grid-template-columns: repeat(4, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px; }
  .insight { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 14px; min-height: 132px; }
  .insight h3 { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .03em; margin-bottom: 10px; }
  .insight-main { font-size: 18px; font-weight: 760; line-height: 1.2; margin-bottom: 7px; }
  .insight-detail { color: var(--muted); font-size: 12px; }
  .insight-list { display: grid; gap: 7px; font-size: 12px; }
  .insight-row { display: grid; grid-template-columns: 1fr auto; gap: 10px; border-top: 1px solid #edf0ed; padding-top: 7px; }
  .insight-row:first-child { border-top: 0; padding-top: 0; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px; }
  .card h2 { font-size: 16px; margin-bottom: 12px; text-wrap: balance; }
  .card.full { grid-column: 1 / -1; }
  .section-kicker { color: var(--muted); font-size: 12px; font-weight: 760; letter-spacing: .02em; text-transform: uppercase; margin-bottom: 6px; }
  .section-head { display: flex; justify-content: space-between; align-items: start; gap: 16px; margin-bottom: 12px; }
  .section-head p { color: var(--muted); font-size: 13px; max-width: 86ch; }
  .content-layout { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(360px, .8fr); gap: 14px; align-items: start; }
  .content-queue { display: grid; gap: 8px; max-height: 620px; overflow: auto; padding-right: 4px; }
  .page-row { width: 100%; text-align: left; border: 1px solid #dde5e0; background: #fff; border-radius: 7px; padding: 11px; cursor: pointer;
              display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 12px; transition: transform .16s ease, border-color .16s ease, background .16s ease; }
  .page-row:hover { transform: translateY(-1px); border-color: #9eafa6; background: #fbfdfb; }
  .page-row.active { border-color: var(--accent); box-shadow: inset 4px 0 0 var(--accent); }
  .page-title { font-weight: 790; font-size: 14px; overflow-wrap: anywhere; }
  .page-url { color: var(--muted); font-size: 11px; margin-top: 3px; overflow-wrap: anywhere; }
  .page-metrics { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
  .metric-pill { border-radius: 5px; background: #eef2ef; color: #384841; padding: 3px 6px; font-size: 11px; font-weight: 720; white-space: nowrap; }
  .metric-pill.warn { background: #f7ece7; color: #8d3c2e; }
  .metric-pill.info { background: var(--accent-soft); color: #274e5e; }
  .priority-score { font-variant-numeric: tabular-nums; font-weight: 800; color: var(--accent); text-align: right; }
  .detail-panel { background: #fbfdfc; border: 1px solid var(--line); border-radius: 8px; padding: 14px; position: sticky; top: 102px; }
  .detail-title { font-size: 18px; font-weight: 800; line-height: 1.15; margin-bottom: 5px; overflow-wrap: anywhere; }
  .detail-meta { color: var(--muted); font-size: 12px; margin-bottom: 12px; overflow-wrap: anywhere; }
  .recommendation-list { display: grid; gap: 9px; }
  .recommendation { background: #fff; border: 1px solid #e2e9e5; border-radius: 7px; padding: 10px; }
  .recommendation-head { display: flex; justify-content: space-between; gap: 10px; align-items: start; margin-bottom: 6px; }
  .recommendation-title { font-weight: 780; font-size: 13px; line-height: 1.25; }
  .recommendation-type { color: #4a5b52; background: #eef2ef; border-radius: 4px; padding: 2px 5px; font-size: 10px; font-weight: 780; text-transform: uppercase; white-space: nowrap; }
  .recommendation-evidence { color: var(--muted); font-size: 12px; margin-top: 5px; }
  .block-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-top: 12px; }
  .block-card { border: 1px solid #e2e9e5; border-radius: 7px; padding: 10px; background: #fff; }
  .block-card strong { display: block; font-size: 13px; margin-bottom: 4px; }
  .block-card span { color: var(--muted); font-size: 12px; }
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
  .btn:hover { border-color: #777; background: #f7f7f7; transform: translateY(-1px); }
  .btn:active { transform: translateY(0); }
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
  .drawer { position: fixed; top: 0; right: 0; width: min(1120px, 96vw); height: 100vh; background: #fff;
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
  .drawer-body { min-height: 0; display: grid; grid-template-columns: 330px minmax(0, 1fr); }
  .transcript-brief { border-right: 1px solid #e6e6e6; padding: 14px; overflow: auto; background: #fbfbfb; }
  .transcript-brief h3, .transcript-points h3 { font-size: 12px; margin-bottom: 8px; color: #555; text-transform: uppercase; letter-spacing: .03em; }
  .brief-stack { display: grid; gap: 10px; }
  .brief-card { background: #fff; border: 1px solid #e2e9e5; border-radius: 7px; padding: 10px; }
  .brief-label { color: #4b5c54; font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: .04em; margin-bottom: 5px; }
  .brief-text { font-size: 13px; line-height: 1.35; color: #17201a; }
  .brief-evidence { margin-top: 7px; color: #65716b; font-size: 11px; line-height: 1.35; }
  .brief-confidence { display: inline-flex; align-items: center; border: 1px solid #d5ded9; border-radius: 999px; padding: 2px 7px;
                      color: #4a5b52; background: #eef2ef; font-size: 10px; font-weight: 760; text-transform: uppercase; }
  .transcript-detail { min-height: 0; display: grid; grid-template-rows: auto minmax(0, 1fr); }
  .transcript-points { border-bottom: 1px solid #e6e6e6; padding: 12px; overflow: auto; background: #fbfbfb; max-height: 210px; }
  .point-chip { width: 100%; text-align: left; border: 1px solid #ddd; background: #fff; border-radius: 4px;
                padding: 8px; margin-bottom: 7px; font-size: 12px; cursor: pointer; }
  .point-chip.active { border-color: #2c7a3f; box-shadow: inset 3px 0 0 #2c7a3f; }
  .transcript-box { padding: 16px; overflow: auto; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
                    white-space: pre-wrap; font-size: 12px; line-height: 1.65; background: #fff; }
  mark.evidence-hit { background: #ffe66d; color: #111; padding: 1px 2px; border-radius: 2px; }
  mark.evidence-approx { background: #ffd1a6; color: #111; padding: 1px 2px; border-radius: 2px; }
  .empty-state { color: #777; padding: 16px; font-size: 13px; }
  @media (max-width: 860px) {
    body { padding: 12px; }
    .hero { grid-template-columns: 1fr; }
    .jump-nav { justify-content: flex-start; }
    .filters { position: static; grid-template-columns: 1fr; }
    .stats { grid-template-columns: repeat(2, minmax(120px, 1fr)); }
    .insights { grid-template-columns: 1fr; }
    .grid { grid-template-columns: 1fr; }
    .content-layout { grid-template-columns: 1fr; }
    .detail-panel { position: static; }
    .block-grid { grid-template-columns: 1fr; }
    .drawer-body { grid-template-columns: 1fr; }
    .transcript-brief { max-height: 260px; border-right: 0; border-bottom: 1px solid #e6e6e6; }
    .transcript-points { max-height: 220px; }
  }
</style>
</head>
<body>
<div class="app-shell">

<header class="hero">
  <div>
    <h1>Content gap console</h1>
    <div class="meta" id="metaBar">Loading...</div>
  </div>
  <nav class="jump-nav" aria-label="Dashboard sections">
    <a href="#contentGaps">Content gaps</a>
    <a href="#topicAnalysis">Topic analysis</a>
    <a href="#supplierHeatmap">Suppliers</a>
    <a href="#failureReasons">Failure reasons</a>
  </nav>
</header>

<div class="filters" id="filters">
  <label>Esito
    <select id="filterEsito">
      <option value="all">Tutti</option>
      <option value="convert">Convertiti</option>
      <option value="no_convert">Non convertiti</option>
    </select>
  </label>
  <label>Fornitore
    <select id="filterFornitore"><option value="all">Tutti</option></select>
  </label>
  <label>Segnale contenuto
    <select id="filterSignal">
      <option value="all">Tutti</option>
      <option value="info_missing">Info mancanti</option>
      <option value="question">Domande cliente</option>
      <option value="blocker">Blocchi conversione</option>
    </select>
  </label>
  <label>Ricerca
    <input type="text" id="filterSearch" placeholder="POD, voltura, email..." size="20">
  </label>
  <label>Ordina topic
    <select id="sortTopics">
      <option value="volume">Volume</option>
      <option value="no_convert_share">No convert %</option>
      <option value="convert_share">Convert %</option>
      <option value="lift_no_convert">Lift no convert</option>
    </select>
  </label>
  <button type="button" class="btn ghost" id="resetFilters">Reset</button>
  <label class="check">
    <input type="checkbox" id="hideOutlier" checked>
    Nascondi outlier
  </label>
  <div class="active-filters" id="activeFilters"></div>
</div>

<div class="stats">
  <div class="stat"><div class="stat-label">Transcript filtrati</div><div class="stat-value" id="statTranscripts">0</div><div class="stat-sub" id="statTranscriptsSub">0 convert / 0 no_convert</div></div>
  <div class="stat"><div class="stat-label">Segnali contenuto</div><div class="stat-value" id="statPainpoints">0</div><div class="stat-sub" id="statPainpointsSub">info, domande, blocker</div></div>
  <div class="stat"><div class="stat-label">Topic visibili</div><div class="stat-value" id="statTopics">0</div><div class="stat-sub">con almeno 1 pain point</div></div>
  <div class="stat"><div class="stat-label">Pagine coinvolte</div><div class="stat-value" id="statFornitori">0</div><div class="stat-sub">URL con segnali filtrati</div></div>
  <div class="stat"><div class="stat-label">Evidence forti</div><div class="stat-value" id="statReadable">0</div><div class="stat-sub">match su transcript cleaned</div></div>
</div>

<div class="insights">
  <div class="insight" id="insightNoConvert"></div>
  <div class="insight" id="insightConvert"></div>
  <div class="insight" id="insightSupplier"></div>
  <div class="insight" id="insightQuality"></div>
</div>

<div class="grid">
  <section class="card full" id="contentGaps">
    <div class="section-head">
      <div>
        <div class="section-kicker">Website improvements</div>
        <h2>Pages to update from real call needs</h2>
        <p>Priority combines no-convert volume, “Lack of Information” outcomes, missing information, explicit questions, and blockers extracted from transcripts.</p>
      </div>
    </div>
    <div class="content-layout">
      <div>
        <div class="content-queue" id="contentQueue"></div>
      </div>
      <aside class="detail-panel">
        <div id="contentDetail"></div>
        <div id="contentBlockSummary"></div>
      </aside>
    </div>
  </section>

  <div class="card full" id="topicAnalysis">
    <h2>Topic × Esito (convert / no_convert)</h2>
    <canvas id="chartTopicEsito" height="100"></canvas>
    <div id="drillDown"><strong>Pain point per topic selezionato:</strong><div id="ppList"></div></div>
  </div>

  <div class="card full">
    <h2>Topic explorer</h2>
    <div id="topicTableHost"></div>
  </div>

  <div class="card full" id="supplierHeatmap">
    <h2>Topic × Fornitore — heatmap</h2>
    <div id="heatmapHost" style="max-height: 500px; overflow: auto;"></div>
  </div>

  <div class="card" id="failureReasons">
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
    <div class="transcript-brief">
      <h3>Brief chiamata</h3>
      <div id="callBriefHost"></div>
    </div>
    <div class="transcript-detail">
      <div class="transcript-points">
        <h3>Pain point nella chiamata</h3>
        <div id="transcriptPointList"></div>
      </div>
      <div class="transcript-box" id="transcriptBox"></div>
    </div>
  </div>
</aside>

</div>
<script>
const DATA = __DATA_JSON__;
window.__DATA__ = DATA;
const ROWS = Object.values(DATA.row_index || {});
const ALL_PAINPOINTS = Object.entries(DATA.drill_down_painpoints || {}).flatMap(([topic, items]) =>
  (items || []).map((pp, index) => ({ ...pp, topic_label: topic, item_id: `${topic}::${pp.row_id}::${index}` }))
);
const CONTENT_OPPORTUNITIES = DATA.content_opportunities || [];
const ROW_CONTENT_INDEX = DATA.row_content_index || {};
const CALL_BRIEF_INDEX = DATA.call_brief_index || {};
let selectedTopicLabel = null;
let selectedContentPageUrl = null;
let activeTranscriptRowId = null;
let activePainpointKey = null;

// === Utils ===
function currentFilters() {
  return {
    esito: document.getElementById('filterEsito').value,
    fornitore: document.getElementById('filterFornitore').value,
    signal: document.getElementById('filterSignal').value,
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
    const rowContent = ROW_CONTENT_INDEX[pp.row_id] || {};
    const callBrief = CALL_BRIEF_INDEX[pp.row_id] || {};
    const haystack = [
      pp.topic_label, pp.text, pp.evidence_span, pp.category, pp.fornitore, pp.row_id,
      rowContent.main_topic, ...(rowContent.questions_asked || []), ...(rowContent.info_missing || []), ...(rowContent.blockers || []),
      callBrief.primary_call_reason, callBrief.conversation_stop_reason, callBrief.quick_summary,
    ]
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

function contentItemMatchesFilters(item, f) {
  if (f.esito !== 'all' && item.esito !== f.esito) return false;
  if (f.fornitore !== 'all' && item.fornitore !== f.fornitore) return false;
  if (f.signal !== 'all' && item.type !== f.signal) return false;
  if (f.search) {
    const haystack = [item.text, item.type, item.fornitore, item.url, item.row_id, item.sale_failure_reason]
      .filter(Boolean).join(' ').toLowerCase();
    if (!haystack.includes(f.search)) return false;
  }
  return true;
}

function contentPageRows() {
  const f = currentFilters();
  const pages = CONTENT_OPPORTUNITIES.map(page => {
    const visibleItems = (page.items || []).filter(item => contentItemMatchesFilters(item, f));
    const rowIds = new Set(visibleItems.map(item => item.row_id).filter(Boolean));
    const noConvertItems = visibleItems.filter(item => item.esito === 'no_convert').length;
    const infoItems = visibleItems.filter(item => item.type === 'info_missing').length;
    const questionItems = visibleItems.filter(item => item.type === 'question').length;
    const blockerItems = visibleItems.filter(item => item.type === 'blocker').length;
    return {
      ...page,
      visibleItems,
      visibleRowCount: rowIds.size,
      visibleNoConvertItems: noConvertItems,
      visibleInfoItems: infoItems,
      visibleQuestionItems: questionItems,
      visibleBlockerItems: blockerItems,
      visibleScore: (page.lack_information || 0) * 5 + noConvertItems * 2 + infoItems * 2 + questionItems + blockerItems,
    };
  }).filter(page => {
    if (f.fornitore !== 'all' && page.fornitore !== f.fornitore) return false;
    if (f.search || f.signal !== 'all' || f.esito !== 'all') return page.visibleItems.length > 0;
    return (page.content_item_count || 0) > 0;
  });
  pages.sort((a, b) => {
    return (b.visibleScore - a.visibleScore) ||
      ((b.content_item_count || 0) - (a.content_item_count || 0)) ||
      ((b.no_convert || 0) - (a.no_convert || 0)) ||
      ((b.transcripts || 0) - (a.transcripts || 0));
  });
  return pages;
}

function allVisibleContentItems() {
  return contentPageRows().flatMap(page => page.visibleItems.map(item => ({ ...item, page_url: page.url })));
}

function contentBlockLabel(text) {
  const s = (text || '').toLowerCase();
  if (/voltura|subentro|intestat|cambio nominativo|trasferimento/.test(s)) return 'Voltura, subentro, cambio intestatario';
  if (/pod|pdr|codice|contatore|matricola|fattura vecchia/.test(s)) return 'Codici POD/PDR e documenti';
  if (/iban|bollettino|pagamento|fattur|bollett|prezzo|costo|spes|tariff|quota|mensil|annual/.test(s)) return 'Costi, tariffe e pagamenti';
  if (/otp|firma|sms|email|mail|documentazione|link|digitale|contratto da firmare/.test(s)) return 'Firma digitale, email e documenti';
  if (/numero verde|contatt|telefono|assistenza|area clienti|indirizzo|recapito/.test(s)) return 'Contatti e assistenza';
  if (/maggior tutela|tutelato|vulnerabil|75|anzian/.test(s)) return 'Maggior tutela e clienti vulnerabili';
  if (/recension|affid|fid|fornitore|wikiwi|wekiwi|conoscere|competizione/.test(s)) return 'Fiducia nel fornitore';
  if (/tempo|tempistic|quando|attiv|durata|scaden/.test(s)) return 'Tempistiche e processo';
  return 'FAQ operative';
}

function summarizeContentItems(items, limit = 7) {
  const grouped = new Map();
  items.forEach(item => {
    const key = `${item.type}|${(item.text || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()}`;
    if (!key.trim()) return;
    const current = grouped.get(key) || {
      type: item.type,
      text: item.text,
      count: 0,
      noConvert: 0,
      rowIds: new Set(),
      sample: item,
    };
    current.count += 1;
    if (item.esito === 'no_convert') current.noConvert += 1;
    if (item.row_id) current.rowIds.add(item.row_id);
    grouped.set(key, current);
  });
  return Array.from(grouped.values())
    .sort((a, b) => (b.noConvert - a.noConvert) || (b.count - a.count) || (b.rowIds.size - a.rowIds.size))
    .slice(0, limit);
}

function contentSignalLabel(type) {
  if (type === 'info_missing') return 'Info';
  if (type === 'question') return 'Domanda';
  if (type === 'blocker') return 'Blocker';
  return type || 'Segnale';
}

function shortUrl(url) {
  try {
    const parsed = new URL(url);
    return `${parsed.hostname}${parsed.pathname}`.replace(/\/$/, '');
  } catch {
    return url || 'unknown';
  }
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
  `Topic: ${DATA.meta.total_topics} | Pain point: ${DATA.meta.total_painpoints} | ` +
  `Segnali contenuto: ${DATA.meta.total_content_items || 0} | Brief M3: ${DATA.meta.total_call_briefs || 0}`;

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
  const pages = contentPageRows();
  const contentItems = pages.flatMap(page => page.visibleItems);
  const convert = rows.filter(r => r.esito === 'convert').length;
  const noConvert = rows.filter(r => r.esito === 'no_convert').length;
  const infoItems = contentItems.filter(item => item.type === 'info_missing').length;
  const questionItems = contentItems.filter(item => item.type === 'question').length;
  const blockerItems = contentItems.filter(item => item.type === 'blocker').length;
  const q = DATA.quality || {};
  const evidence = q.evidence || {};
  const evidenceTotal = Object.values(evidence).reduce((a, b) => a + b, 0);
  const strongMatches = (evidence.exact || 0) + (evidence.case || 0) + (evidence.normalized || 0);
  const matchRate = evidenceTotal ? strongMatches / evidenceTotal : 0;
  document.getElementById('statTranscripts').textContent = rows.length;
  document.getElementById('statTranscriptsSub').textContent = `${convert} convert / ${noConvert} no_convert`;
  document.getElementById('statPainpoints').textContent = contentItems.length;
  document.getElementById('statPainpointsSub').textContent = `${infoItems} info · ${questionItems} domande · ${blockerItems} blocker`;
  document.getElementById('statTopics').textContent = uniqueCount(points.map(pp => pp.topic_label));
  document.getElementById('statFornitori').textContent = pages.length;
  document.getElementById('statReadable').textContent = pct(matchRate);
}

function renderInsights() {
  const pages = contentPageRows();
  const contentItems = allVisibleContentItems();
  const topPage = pages[0];
  const blocks = groupCount(contentItems.map(item => contentBlockLabel(item.text)));
  const [topBlock, topBlockCount] = topEntry(blocks);
  const topQuestions = summarizeContentItems(contentItems.filter(item => item.type === 'question'), 3);
  const topMissing = summarizeContentItems(contentItems.filter(item => item.type === 'info_missing'), 3);
  const q = DATA.quality || {};
  const evidence = q.evidence || {};
  const evidenceTotal = Object.values(evidence).reduce((a, b) => a + b, 0);
  const strongMatches = (evidence.exact || 0) + (evidence.case || 0) + (evidence.normalized || 0);
  const matchRate = evidenceTotal ? strongMatches / evidenceTotal : 0;

  document.getElementById('insightNoConvert').innerHTML = `
    <h3>Pagina prioritaria</h3>
    ${topPage ? `
      <div class="insight-main">${escapeHtml(topPage.fornitore || 'unknown')}</div>
      <div class="insight-detail">${escapeHtml(shortUrl(topPage.url))}</div>
      <div class="insight-detail">${topPage.visibleItems.length} segnali · ${topPage.no_convert || 0} no convert · score ${topPage.visibleScore}</div>
    ` : '<div class="empty-state">Nessuna pagina nel filtro.</div>'}
  `;
  document.getElementById('insightConvert').innerHTML = `
    <h3>Blocco da aggiungere</h3>
    <div class="insight-main">${escapeHtml(topBlock || 'n/d')}</div>
    <div class="insight-detail">${topBlockCount || 0} segnali nel filtro corrente</div>
  `;
  document.getElementById('insightSupplier').innerHTML = `
    <h3>Domande clienti</h3>
    <div class="insight-list">${renderContentInsightRows(topQuestions.length ? topQuestions : topMissing)}</div>
  `;
  document.getElementById('insightQuality').innerHTML = `
    <h3>Qualità estrazione</h3>
    <div class="insight-main">${pct(matchRate)} evidence forti</div>
    <div class="insight-detail">${q.analysis_count || 0}/${q.cleaned_count || 0} transcript analizzati · ${(evidence.not_found || 0)} evidence non trovate · ${(q.empty_painpoint_files || 0)} vuoti</div>
  `;
}

function renderContentInsightRows(rows) {
  if (!rows.length) return '<div class="empty-state">Nessun segnale nel filtro.</div>';
  return rows.map(row => `
    <div class="insight-row">
      <span>${escapeHtml(row.text)}<br><span class="insight-detail">${row.rowIds.size} chiamate · ${row.noConvert} no convert</span></span>
      <strong>${row.count}</strong>
    </div>
  `).join('');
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

function renderContentGaps() {
  const pages = contentPageRows();
  const queue = document.getElementById('contentQueue');
  if (!pages.length) {
    selectedContentPageUrl = null;
    queue.innerHTML = '<div class="empty-state">Nessuna opportunità contenuto nel filtro corrente.</div>';
    document.getElementById('contentDetail').innerHTML = '<div class="empty-state">Seleziona un filtro diverso.</div>';
    document.getElementById('contentBlockSummary').innerHTML = '';
    return;
  }

  if (!selectedContentPageUrl || !pages.some(page => page.url === selectedContentPageUrl)) {
    selectedContentPageUrl = pages[0].url;
  }

  queue.innerHTML = pages.slice(0, 90).map((page, index) => `
    <button type="button" class="page-row ${page.url === selectedContentPageUrl ? 'active' : ''}" data-url="${escapeHtml(page.url)}">
      <span>
        <span class="page-title">${index + 1}. ${escapeHtml(page.fornitore || 'unknown')}</span>
        <span class="page-url">${escapeHtml(shortUrl(page.url))}</span>
        <span class="page-metrics">
          <span class="metric-pill warn">${page.no_convert || 0} no convert</span>
          <span class="metric-pill info">${page.lack_information || 0} lack info</span>
          <span class="metric-pill">${page.visibleInfoItems} info</span>
          <span class="metric-pill">${page.visibleQuestionItems} domande</span>
          <span class="metric-pill">${page.visibleBlockerItems} blocker</span>
        </span>
      </span>
      <span class="priority-score">${page.visibleScore}</span>
    </button>
  `).join('');

  queue.querySelectorAll('.page-row').forEach(btn => {
    btn.addEventListener('click', () => {
      selectedContentPageUrl = btn.dataset.url;
      renderContentGaps();
    });
  });

  const selected = pages.find(page => page.url === selectedContentPageUrl) || pages[0];
  renderContentDetail(selected);
  renderContentBlockSummary(allVisibleContentItems());
}

function renderContentDetail(page) {
  const topItems = summarizeContentItems(page.visibleItems, 10);
  const detail = document.getElementById('contentDetail');
  detail.innerHTML = `
    <div class="detail-title">${escapeHtml(page.fornitore || 'unknown')}</div>
    <div class="detail-meta">${escapeHtml(shortUrl(page.url))}<br>${page.transcripts || 0} chiamate · ${page.no_convert || 0} no convert · ${page.lack_information || 0} “Lack of Information”</div>
    <div class="section-kicker">What to add or clarify</div>
    <div class="recommendation-list">
      ${topItems.length ? topItems.map(renderRecommendation).join('') : '<div class="empty-state">Nessun segnale contenuto per questa pagina.</div>'}
    </div>
  `;
  detail.querySelectorAll('.content-open').forEach(btn => {
    btn.addEventListener('click', () => {
      const point = pointForContentItem(btn.dataset.rowId);
      if (point) openTranscript(point);
    });
  });
}

function renderRecommendation(item) {
  const block = contentBlockLabel(item.text);
  const sample = item.sample || {};
  return `
    <div class="recommendation">
      <div class="recommendation-head">
        <div>
          <div class="recommendation-title">${escapeHtml(item.text)}</div>
          <div class="recommendation-evidence">${escapeHtml(block)} · ${item.rowIds.size} chiamate · ${item.noConvert} no convert</div>
        </div>
        <span class="recommendation-type">${escapeHtml(contentSignalLabel(item.type))}</span>
      </div>
      <button type="button" class="btn small content-open" data-row-id="${escapeHtml(sample.row_id || '')}">Leggi chiamata</button>
    </div>
  `;
}

function renderContentBlockSummary(items) {
  const grouped = {};
  items.forEach(item => {
    const label = contentBlockLabel(item.text);
    grouped[label] ||= { label, count: 0, rows: new Set(), noConvert: 0 };
    grouped[label].count += 1;
    if (item.row_id) grouped[label].rows.add(item.row_id);
    if (item.esito === 'no_convert') grouped[label].noConvert += 1;
  });
  const rows = Object.values(grouped)
    .sort((a, b) => (b.noConvert - a.noConvert) || (b.count - a.count))
    .slice(0, 8);
  document.getElementById('contentBlockSummary').innerHTML = `
    <div class="section-kicker" style="margin-top:14px;">Block backlog</div>
    <div class="block-grid">
      ${rows.map(row => `
        <div class="block-card">
          <strong>${escapeHtml(row.label)}</strong>
          <span>${row.count} segnali · ${row.rows.size} chiamate · ${row.noConvert} no convert</span>
        </div>
      `).join('')}
    </div>
  `;
}

function pointForContentItem(rowId) {
  return ALL_PAINPOINTS.find(pp => pp.row_id === rowId) || null;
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
  const rowContent = ROW_CONTENT_INDEX[point.row_id] || {};
  const callBrief = CALL_BRIEF_INDEX[point.row_id] || {};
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
    ${renderRowContentSignals(rowContent)}
  `;
  document.getElementById('callBriefHost').innerHTML = renderCallBrief(callBrief);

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

function renderCallBrief(brief) {
  if (!brief || !brief.primary_call_reason) {
    return '<div class="empty-state">Brief M3 non ancora disponibile per questa chiamata.</div>';
  }
  const confidence = brief.confidence ? `<span class="brief-confidence">${escapeHtml(brief.confidence)}</span>` : '';
  return `
    <div class="brief-stack">
      <div class="brief-card">
        <div class="brief-label">Motivo chiamata</div>
        <div class="brief-text">${escapeHtml(brief.primary_call_reason)}</div>
        ${brief.primary_call_reason_evidence ? `<div class="brief-evidence">${escapeHtml(brief.primary_call_reason_evidence)}</div>` : ''}
      </div>
      <div class="brief-card">
        <div class="brief-label">Ragione stop / no contratto</div>
        <div class="brief-text">${escapeHtml(brief.conversation_stop_reason || 'Non determinabile')}</div>
        ${brief.conversation_stop_reason_evidence ? `<div class="brief-evidence">${escapeHtml(brief.conversation_stop_reason_evidence)}</div>` : ''}
      </div>
      <div class="brief-card">
        <div class="brief-label">Sintesi rapida</div>
        <div class="brief-text">${escapeHtml(brief.quick_summary || 'Non disponibile')}</div>
        <div class="brief-evidence">${confidence}</div>
      </div>
    </div>
  `;
}

function renderRowContentSignals(rowContent) {
  const items = [
    ...(rowContent.info_missing || []).map(text => ({ label: 'Info mancante', text })),
    ...(rowContent.questions_asked || []).map(text => ({ label: 'Domanda', text })),
    ...(rowContent.blockers || []).map(text => ({ label: 'Blocker', text })),
  ].slice(0, 6);
  if (!items.length) return '';
  return `
    <div style="margin-top:10px; display:grid; gap:5px;">
      ${items.map(item => `<div><strong>${escapeHtml(item.label)}:</strong> ${escapeHtml(item.text)}</div>`).join('')}
    </div>
  `;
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

function renderActiveFilters() {
  const f = currentFilters();
  const chips = [];
  if (f.esito !== 'all') chips.push(`Esito: ${f.esito}`);
  if (f.fornitore !== 'all') chips.push(`Fornitore: ${f.fornitore}`);
  if (f.signal !== 'all') chips.push(`Segnale: ${contentSignalLabel(f.signal)}`);
  if (f.search) chips.push(`Ricerca: ${f.search}`);
  if (f.hideOutlier) chips.push('Outlier nascosti');
  document.getElementById('activeFilters').innerHTML = chips.map(chip => `<span class="filter-chip">${escapeHtml(chip)}</span>`).join('');
}

function renderAll() {
  renderActiveFilters();
  renderStats();
  renderInsights();
  renderContentGaps();
  renderChart1();
  renderTopicTable();
  renderHeatmap();
  renderFailure();
  renderFailureFornitore();
  if (selectedTopicLabel) showDrillDown(selectedTopicLabel);
}

// === Bind filters ===
['filterEsito', 'filterFornitore', 'filterSignal', 'filterSearch', 'sortTopics', 'hideOutlier'].forEach(id => {
  document.getElementById(id).addEventListener('input', () => {
    renderAll();
  });
});
document.getElementById('resetFilters').addEventListener('click', () => {
  document.getElementById('filterEsito').value = 'all';
  document.getElementById('filterFornitore').value = 'all';
  document.getElementById('filterSignal').value = 'all';
  document.getElementById('filterSearch').value = '';
  document.getElementById('sortTopics').value = 'volume';
  document.getElementById('hideOutlier').checked = true;
  selectedTopicLabel = null;
  selectedContentPageUrl = null;
  document.getElementById('drillDown').style.display = 'none';
  renderAll();
});
document.getElementById('closeDrawer').addEventListener('click', closeTranscript);
document.getElementById('transcriptBackdrop').addEventListener('click', closeTranscript);
document.addEventListener('keydown', evt => {
  if (evt.key === 'Escape') closeTranscript();
});

// === Initial render ===
renderAll();
</script>

</body>
</html>
