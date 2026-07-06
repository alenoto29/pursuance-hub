"""Step 07: render output/nv_dashboard.html from data/06_nv_pivot.json.

Deterministic, no LLM. Self-contained HTML (Chart.js + sankey plugin via CDN, data inlined).
Embeds every analyzed call (analysis fields + cleaned transcript) in the explorer section.
Sankey links and node chips are clickable and drill down into the call explorer.
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
PIVOT = PROJECT_ROOT / "data" / "06_nv_pivot.json"
ANALYSIS_DIR = PROJECT_ROOT / "data" / "02c_nv_analysis"
SUPPLIER_REQ_DIR = PROJECT_ROOT / "data" / "02d_supplier_request"
CLEANED_DIR = PROJECT_ROOT / "data" / "01_cleaned"
MANIFEST = PROJECT_ROOT / "data" / "00_split.json"
OUT = PROJECT_ROOT / "output" / "nv_dashboard.html"


def build_calls() -> list[dict]:
    manifest = {r["row_id"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    calls = []
    for path in sorted(ANALYSIS_DIR.glob("*.json")):
        row = manifest.get(path.stem)
        if not row or "papernest.it" not in (row.get("url") or "") or "numero-verde" not in (row.get("url") or ""):
            continue
        if path.stat().st_size == 0:
            continue
        analysis = json.loads(path.read_text(encoding="utf-8"))
        cleaned_path = CLEANED_DIR / f"{path.stem}.txt"
        transcript = cleaned_path.read_text(encoding="utf-8") if cleaned_path.exists() else ""
        sr = {}
        sr_path = SUPPLIER_REQ_DIR / f"{path.stem}.json"
        if sr_path.exists() and sr_path.stat().st_size > 0:
            sr_raw = json.loads(sr_path.read_text(encoding="utf-8"))
            sr = {
                "sr_type": sr_raw.get("request_type"),
                "sr_detail": sr_raw.get("request_detail"),
                "sr_problem": sr_raw.get("problem_mentioned") or "",
                "sr_evidence": sr_raw.get("evidence"),
            }
        calls.append({
            **sr,
            "id": path.stem,
            "esito": row.get("esito"),
            "fornitore": row.get("fornitore", "unknown"),
            **{k: analysis.get(k) for k in (
                "caller_expectation", "thought_calling_supplier", "breakdown_stage",
                "breakdown_evidence", "conversion_blocker", "blocker_evidence",
                "salvageable", "confidence")},
            "transcript": transcript,
        })
    return calls

HTML = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Numero Verde papernest.it — perché non converte</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,800&family=Archivo:wght@400;500;600;700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-chart-sankey@0.12.1/dist/chartjs-chart-sankey.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>
<style>
  :root {
    --paper: #f4f0e8;
    --card: #fdfcf9;
    --ink: #1b2730;
    --ink-soft: #5b6c7a;
    --line: #e2dccd;
    --rust: #c2492f;
    --rust-soft: #f7e3dd;
    --pine: #2c6e4f;
    --pine-soft: #e2efe7;
    --amber: #d9a514;
    --amber-soft: #faf0d2;
    --blue: #36618e;
    --blue-soft: #e3ebf3;
    --serif: "Fraunces", Georgia, serif;
    --sans: "Archivo", -apple-system, sans-serif;
  }
  * { box-sizing: border-box; }
  body { font-family: var(--sans); margin: 0; background: var(--paper); color: var(--ink);
         background-image: radial-gradient(rgba(27,39,48,.035) 1px, transparent 1px);
         background-size: 22px 22px; }

  /* ===== header ===== */
  header { background: var(--ink); color: #f4f0e8; padding: 46px 36px 40px; position: relative; overflow: hidden; }
  header::after { content: ""; position: absolute; right: -80px; top: -120px; width: 380px; height: 380px;
                  border-radius: 50%; border: 60px solid rgba(244,240,232,.06); }
  .kicker { font-size: 12px; letter-spacing: .22em; text-transform: uppercase; color: #d9a514;
            font-weight: 600; margin-bottom: 14px; }
  header h1 { font-family: var(--serif); font-weight: 800; font-size: clamp(28px, 4vw, 46px);
              line-height: 1.08; margin: 0 0 14px; max-width: 880px; }
  header h1 em { font-style: italic; color: #e8a18d; }
  header .cov { font-size: 13.5px; color: rgba(244,240,232,.65); max-width: 700px; line-height: 1.5; }

  .wrap { max-width: 1240px; margin: 0 auto; padding: 0 36px 80px; }

  /* ===== KPI ===== */
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-top: -26px;
          position: relative; z-index: 2; }
  @media (max-width: 1000px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
  .kpi { background: var(--card); border: 1px solid var(--line); border-radius: 14px;
         padding: 20px 22px 18px; box-shadow: 0 10px 24px -14px rgba(27,39,48,.28);
         animation: rise .55s ease both; }
  .kpi:nth-child(2) { animation-delay: .07s; } .kpi:nth-child(3) { animation-delay: .14s; }
  .kpi:nth-child(4) { animation-delay: .21s; }
  @keyframes rise { from { opacity: 0; transform: translateY(14px); } }
  .kpi .num { font-family: var(--serif); font-weight: 800; font-size: 42px; line-height: 1; }
  .kpi.bad .num { color: var(--rust); } .kpi.warn .num { color: var(--amber); }
  .kpi.ok .num { color: var(--pine); }
  .kpi .lab { font-weight: 700; font-size: 13.5px; margin: 8px 0 4px; }
  .kpi .why { font-size: 12.5px; color: var(--ink-soft); line-height: 1.45; }

  /* ===== sections ===== */
  .sec { margin-top: 52px; }
  .sec-head { display: flex; align-items: baseline; gap: 14px; margin-bottom: 6px; }
  .sec-n { font-family: var(--serif); font-style: italic; font-size: 18px; color: var(--rust); }
  .sec h2 { font-family: var(--serif); font-weight: 600; font-size: 26px; margin: 0; }
  .sec .sub { font-size: 13.5px; color: var(--ink-soft); margin: 2px 0 18px; max-width: 760px; line-height: 1.5; }

  .card { background: var(--card); border: 1px solid var(--line); border-radius: 16px;
          padding: 24px 26px; box-shadow: 0 6px 18px -12px rgba(27,39,48,.18); }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
  @media (max-width: 980px) { .grid2 { grid-template-columns: 1fr; } }
  .card h3 { font-family: var(--serif); font-weight: 600; font-size: 18px; margin: 0 0 2px; }
  .card .hint { font-size: 12.5px; color: var(--ink-soft); margin: 0 0 16px; }

  .legend-flow { display: flex; gap: 22px; flex-wrap: wrap; font-size: 12.5px; color: var(--ink-soft);
                 margin-bottom: 14px; font-weight: 600; }
  .legend-flow span::before { content: ""; display: inline-block; width: 10px; height: 10px;
                 border-radius: 3px; margin-right: 7px; }
  .lg-exp::before { background: var(--blue); } .lg-stage::before { background: var(--amber); }
  .lg-blk::before { background: var(--rust); }
  .clickme { font-size: 12px; color: var(--rust); font-weight: 700; }

  /* node chips under sankey */
  .nodes { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; margin-top: 20px; }
  @media (max-width: 980px) { .nodes { grid-template-columns: 1fr; } }
  .nodecol h4 { font-size: 11.5px; letter-spacing: .14em; text-transform: uppercase;
                color: var(--ink-soft); margin: 0 0 8px; }
  .chip { display: flex; justify-content: space-between; align-items: center; gap: 10px; width: 100%;
          border: 1px solid var(--line); background: #fff; border-radius: 10px; padding: 8px 12px;
          margin-bottom: 6px; font-size: 13px; font-weight: 600; cursor: pointer; font-family: var(--sans);
          transition: transform .12s ease, border-color .12s ease; text-align: left; }
  .chip:hover { transform: translateX(3px); }
  .chip .n { font-family: var(--serif); font-weight: 800; font-size: 15px; }
  .chip.c-exp:hover { border-color: var(--blue); } .chip.c-exp .n { color: var(--blue); }
  .chip.c-stage:hover { border-color: var(--amber); } .chip.c-stage .n { color: #a87f0a; }
  .chip.c-blk:hover { border-color: var(--rust); } .chip.c-blk .n { color: var(--rust); }

  /* ===== explorer ===== */
  .presets { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
  .preset { border: 1.5px solid var(--ink); background: transparent; border-radius: 22px;
            padding: 7px 16px; font-size: 13px; font-weight: 600; cursor: pointer;
            font-family: var(--sans); color: var(--ink); transition: all .12s ease; }
  .preset:hover { background: var(--ink); color: var(--paper); }
  .preset.on { background: var(--rust); border-color: var(--rust); color: #fff; }
  .filters { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; }
  .filters select, .filters input { padding: 8px 12px; border: 1px solid var(--line); border-radius: 9px;
            font-size: 13px; background: #fff; font-family: var(--sans); color: var(--ink); }
  .filters input { flex: 1; min-width: 200px; }
  .countrow { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
  #count { font-size: 13px; color: var(--ink-soft); }
  #count b { font-family: var(--serif); font-size: 16px; color: var(--ink); }
  #clear { border: none; background: none; color: var(--rust); font-weight: 700; font-size: 12.5px;
           cursor: pointer; font-family: var(--sans); display: none; }
  .call { border: 1px solid var(--line); border-radius: 12px; margin-bottom: 8px; background: #fff;
          overflow: hidden; }
  .call-head { display: flex; gap: 7px; align-items: center; padding: 11px 14px; cursor: pointer;
               flex-wrap: wrap; }
  .call-head:hover { background: var(--paper); }
  .cid { font-family: ui-monospace, SFMono-Regular, monospace; font-size: 11.5px; color: var(--ink-soft);
         min-width: 104px; }
  .badge { font-size: 11px; padding: 4px 10px; border-radius: 12px; font-weight: 700; white-space: nowrap; }
  .b-noconv { background: var(--rust-soft); color: var(--rust); }
  .b-conv { background: var(--pine-soft); color: var(--pine); }
  .b-exp { background: var(--blue-soft); color: var(--blue); }
  .b-stage { background: var(--amber-soft); color: #8a6d00; }
  .b-blk { background: #f1ece2; color: #7a6a3d; }
  .b-blk.hot { background: var(--rust-soft); color: var(--rust); }
  .b-tcs { background: var(--ink); color: var(--paper); }
  .b-sal-yes { background: var(--pine-soft); color: var(--pine); }
  .b-sal-maybe { background: var(--amber-soft); color: #8a6d00; }
  .b-sal-no { background: #ece9e1; color: var(--ink-soft); }
  .b-forn { background: #ece9e1; color: var(--ink-soft); }
  .call-body { display: none; border-top: 1px solid var(--line); padding: 16px; background: var(--card); }
  .call.open .call-body { display: block; }
  .ev { font-size: 13px; margin: 0 0 10px; padding: 9px 14px; border-left: 3px solid var(--rust);
        background: var(--rust-soft); border-radius: 0 8px 8px 0; line-height: 1.5; }
  .ev b { color: var(--rust); font-weight: 700; font-size: 10.5px; display: block; margin-bottom: 3px;
          letter-spacing: .08em; }
  .tx { white-space: pre-wrap; font-size: 13px; line-height: 1.6; max-height: 420px; overflow: auto;
        background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }
  mark { background: #ffd76e; border-radius: 3px; padding: 0 2px; }
  #more { width: 100%; padding: 12px; border: 1.5px dashed var(--line); background: transparent;
          border-radius: 12px; cursor: pointer; font-size: 13px; font-weight: 600; color: var(--blue);
          font-family: var(--sans); }
  #more:hover { border-color: var(--blue); }
  footer { margin-top: 60px; font-size: 12px; color: var(--ink-soft); border-top: 1px solid var(--line);
           padding-top: 16px; }
</style>
</head>
<body>
<header>
  <div class="kicker">Papernest · Analisi call center · pagine /numero-verde/</div>
  <h1>Chi chiama il numero verde cercava <em>il fornitore</em>, non un'offerta.</h1>
  <p class="cov" id="covline"></p>
</header>

<div class="wrap">
  <div class="kpis" id="kpis"></div>

  <div class="sec">
    <div class="sec-head"><span class="sec-n">01</span><h2>Il percorso della rottura</h2></div>
    <p class="sub">Da sinistra a destra: cosa voleva il chiamante → la fase in cui la chiamata muore →
       il blocco che ha impedito il contratto. Lo spessore = numero di chiamate (solo no_convert).</p>
    <div class="card">
      <div class="legend-flow">
        <span class="lg-exp">Aspettativa del chiamante</span>
        <span class="lg-stage">Fase di rottura</span>
        <span class="lg-blk">Blocco di conversione</span>
        <span class="clickme">→ clicca un flusso o una voce qui sotto per vedere le chiamate</span>
      </div>
      <canvas id="sankey" height="150"></canvas>
      <div class="nodes" id="nodes"></div>
    </div>
  </div>

  <div class="sec">
    <div class="sec-head"><span class="sec-n">02</span><h2>Convert vs no_convert</h2></div>
    <p class="sub">Stesse domande, due gruppi: chi ha firmato (verde) e chi no (rosso). Le differenze
       raccontano il perché.</p>
    <div class="grid2">
      <div class="card">
        <h3>Cosa voleva chi chiama?</h3>
        <p class="hint">% sul rispettivo gruppo — clicca una barra per vedere le chiamate</p>
        <div style="height:300px"><canvas id="chartExpectation"></canvas></div>
      </div>
      <div class="card">
        <h3>Cosa ha bloccato la vendita?</h3>
        <p class="hint">% sul rispettivo gruppo — clicca una barra per vedere le chiamate</p>
        <div style="height:300px"><canvas id="chartBlocker"></canvas></div>
      </div>
    </div>
  </div>

  <div class="sec">
    <div class="sec-head"><span class="sec-n">03</span><h2>Cosa chiedono, fornitore per fornitore</h2></div>
    <p class="sub">Ogni barra è una pagina /numero-verde/: la composizione mostra il motivo reale della
       chiamata (solo chiamate perse). Più blu scuro = più gente che cercava il fornitore, non un'offerta.</p>
    <div class="card">
      <p class="hint">Ordinate per volume — clicca un segmento per leggere quelle chiamate</p>
      <div style="height:420px"><canvas id="chartFornArg"></canvas></div>
    </div>
  </div>

  <div class="sec" id="sec-deepdive" style="display:none">
    <div class="sec-head"><span class="sec-n">04</span><h2>Deep-dive: cosa volevano dal fornitore</h2></div>
    <p class="sub">Solo le chiamate "voleva il fornitore": seconda passata di analisi che chiede
       <em>cosa cercavano davvero</em> (bolletta strana, disdetta, guasto…) e quale problema raccontano.</p>
    <div class="card">
      <p class="hint">Richieste per pagina fornitore — clicca un segmento per leggere quelle chiamate</p>
      <div style="height:430px"><canvas id="chartSupplierReq"></canvas></div>
      <div class="nodes" id="sr-chips" style="grid-template-columns:repeat(3,1fr)"></div>
    </div>
  </div>

  <div class="sec">
    <div class="sec-head"><span class="sec-n">05</span><h2>Dove e quanto si può recuperare</h2></div>
    <div class="grid2">
      <div class="card">
        <h3>Blocchi per pagina fornitore (top 10)</h3>
        <p class="hint">Solo no_convert — clicca per filtrare per fornitore</p>
        <div style="height:340px"><canvas id="chartFornitore"></canvas></div>
      </div>
      <div class="card">
        <h3>La chiamata era recuperabile?</h3>
        <p class="hint">Giudizio del modello: con gestione/script/redirect diversi era convertibile?</p>
        <div style="height:340px"><canvas id="chartSalvageable"></canvas></div>
      </div>
    </div>
  </div>

  <div class="sec" id="explorer">
    <div class="sec-head"><span class="sec-n">06</span><h2>Le chiamate, una per una</h2></div>
    <p class="sub">Ogni riga è una chiamata reale: click per aprire le citazioni chiave e il transcript
       completo (citazioni evidenziate in giallo).</p>
    <div class="card">
      <div class="presets" id="presets"></div>
      <div class="filters">
        <select id="f-esito"><option value="">esito: tutti</option></select>
        <select id="f-exp"><option value="">aspettativa: tutte</option></select>
        <select id="f-stage"><option value="">fase: tutte</option></select>
        <select id="f-blk"><option value="">blocco: tutti</option></select>
        <select id="f-sr" style="display:none"><option value="">richiesta al fornitore: tutte</option></select>
        <select id="f-sal"><option value="">recuperabile: tutti</option></select>
        <select id="f-forn"><option value="">fornitore: tutti</option></select>
        <input id="f-text" type="search" placeholder="cerca nel transcript / nelle citazioni…">
      </div>
      <div class="countrow">
        <div id="count"></div>
        <button id="clear">✕ azzera filtri</button>
      </div>
      <div id="calls"></div>
      <button id="more" style="display:none">Mostra altre 50</button>
    </div>
  </div>

  <footer id="foot"></footer>
</div>

<script>
const DATA = __PIVOT_JSON__;
const CALLS = __CALLS_JSON__;

const LABELS = {
  "exp:contact_supplier_direct": "Voleva il fornitore",
  "exp:support_existing_contract": "Supporto sul suo contratto",
  "exp:info_only": "Solo informazioni",
  "exp:new_contract": "Voleva un contratto",
  "exp:other": "Altro motivo",
  "stage:greeting": "Saluto", "stage:identification": "Identificazione",
  "stage:need_discovery": "Capire il bisogno", "stage:offer_pitch": "Presentazione offerta",
  "stage:objection": "Obiezione", "stage:data_collection": "Raccolta dati",
  "stage:closing": "Chiusura", "stage:abrupt_end": "Riattacca di colpo",
  "blk:wrong_intent": "Non voleva comprare", "blk:trust": "Diffidenza",
  "blk:price": "Prezzo", "blk:already_has_contract": "Già sistemato",
  "blk:language_comprehension": "Lingua / comprensione", "blk:operator_handling": "Gestione operatore",
  "blk:technical_call_quality": "Qualità della linea", "blk:none": "Nessun blocco", "blk:other": "Altro blocco",
  "sr:billing_issue": "Bolletta strana / errata",
  "sr:activation_with_supplier": "Attivare con quel fornitore",
  "sr:contract_closure": "Disdetta / chiusura",
  "sr:voltura_subentro": "Voltura / subentro",
  "sr:technical_meter_fault": "Guasto / contatore / allaccio",
  "sr:payment_dunning": "Pagamenti / solleciti",
  "sr:complaint_unwanted": "Reclamo / mai richiesto",
  "sr:info_request": "Informazioni",
  "sr:other": "Altra richiesta",
};
const pretty = k => LABELS[k] || k;

Chart.defaults.font.family = "'Archivo', sans-serif";
Chart.defaults.font.size = 13;
Chart.defaults.color = "#1b2730";

const C = { rust: "#c2492f", pine: "#2c6e4f", amber: "#d9a514", blue: "#36618e",
            ink: "#1b2730", soft: "#5b6c7a" };

/* ===== header + KPI ===== */
const cov = DATA.coverage;
const tcs = DATA.thought_calling_supplier;
const rc = DATA.rates_comparison;
const salNC = DATA.counts.salvageable.no_convert;
const recoverable = (salNC.yes || 0) + (salNC.maybe || 0);

document.getElementById("covline").textContent =
  `Analisi automatica (MiniMax M3, schema vincolato) su ${cov.done_no_convert} chiamate senza contratto` +
  ` (${cov.coverage_no_convert_pct}% del totale) + ${cov.done_convert} convertite come gruppo di controllo.` +
  ` Ogni numero è verificabile: click ovunque per arrivare alle chiamate originali.`;

const KPIS = [
  { cls: "bad", num: rc.conversion_blocker.wrong_intent.no_convert_pct + "%",
    lab: "non voleva comprare nulla",
    why: "Cercava assistenza o pratiche del fornitore. Nei convertiti è solo il " +
         rc.conversion_blocker.wrong_intent.convert_pct + "%." },
  { cls: "bad", num: tcs.no_convert.pct + "%",
    lab: "credeva di chiamare il fornitore",
    why: "Non sapeva di parlare con papernest: l'equivoco nasce sulla pagina, prima della chiamata." },
  { cls: "warn", num: rc.breakdown_stage.abrupt_end.no_convert_pct + "%",
    lab: "riattacca di colpo",
    why: "Capito l'equivoco, chiude. Tra i convertiti succede solo nel " +
         rc.breakdown_stage.abrupt_end.convert_pct + "% dei casi." },
  { cls: "ok", num: recoverable,
    lab: "chiamate recuperabili",
    why: "Giudicate convertibili (sì o forse) con script, gestione o redirect migliori." },
];
document.getElementById("kpis").innerHTML = KPIS.map(k =>
  `<div class="kpi ${k.cls}"><div class="num">${k.num}</div><div class="lab">${k.lab}</div>
   <div class="why">${k.why}</div></div>`).join("");

/* ===== explorer plumbing (defined early: charts drill into it) ===== */
const sel = id => document.getElementById(id);
const esc = s => (s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
let activePreset = null;

function resetFilters() {
  ["f-esito","f-exp","f-stage","f-blk","f-sal","f-forn","f-sr"].forEach(id => sel(id).value = "");
  sel("f-text").value = "";
  activePreset = null;
  document.querySelectorAll(".preset").forEach(b => b.classList.remove("on"));
}

const DIM_TO_SELECT = { exp: "f-exp", stage: "f-stage", blk: "f-blk" };
const DIM_TO_FIELD = { exp: "caller_expectation", stage: "breakdown_stage", blk: "conversion_blocker" };

function drill(pairs, keepEsito = "no_convert") {
  resetFilters();
  if (keepEsito) sel("f-esito").value = keepEsito;
  pairs.forEach(([dim, value]) => { if (DIM_TO_SELECT[dim]) sel(DIM_TO_SELECT[dim]).value = value; });
  render();
  document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
}

/* ===== sankey ===== */
const nodeColor = key => key.startsWith("exp:") ? C.blue : key.startsWith("stage:") ? C.amber : C.rust;

new Chart(document.getElementById("sankey"), {
  type: "sankey",
  data: { datasets: [{
    data: DATA.sankey.links,
    labels: LABELS,
    colorFrom: ctx => nodeColor(ctx.dataset.data[ctx.dataIndex].from),
    colorTo: ctx => nodeColor(ctx.dataset.data[ctx.dataIndex].to),
    colorMode: "gradient",
    alpha: .62,
    size: "max",
    font: { size: 13, weight: 600, family: "'Archivo', sans-serif" },
    borderWidth: 0,
  }]},
  options: {
    maintainAspectRatio: true,
    plugins: { legend: { display: false }, tooltip: { callbacks: {
      label: ctx => {
        const l = ctx.dataset.data[ctx.dataIndex];
        return pretty(l.from) + " → " + pretty(l.to) + ": " + l.flow + " chiamate (click per vederle)";
      }}}},
    onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
    onClick: (e, els, chart) => {
      if (!els.length) return;
      const link = chart.data.datasets[0].data[els[0].index];
      const pairs = [link.from, link.to].map(k => {
        const [dim, ...rest] = k.split(":");
        return [dim, rest.join(":")];
      });
      drill(pairs);
    },
  },
});

/* node chips with counts */
const NODE_COLS = [
  { title: "Aspettativa", dim: "exp", counts: DATA.counts.caller_expectation.no_convert, cls: "c-exp" },
  { title: "Fase di rottura", dim: "stage", counts: DATA.counts.breakdown_stage.no_convert, cls: "c-stage" },
  { title: "Blocco", dim: "blk", counts: DATA.counts.conversion_blocker.no_convert, cls: "c-blk" },
];
document.getElementById("nodes").innerHTML = NODE_COLS.map(col => {
  const rows = Object.entries(col.counts).sort((a, b) => b[1] - a[1]);
  return `<div class="nodecol"><h4>${col.title} · no_convert</h4>` + rows.map(([k, n]) =>
    `<button class="chip ${col.cls}" data-dim="${col.dim}" data-v="${k}">
       <span>${pretty(col.dim + ":" + k)}</span><span class="n">${n}</span></button>`).join("") + "</div>";
}).join("");
document.querySelectorAll(".chip").forEach(b =>
  b.addEventListener("click", () => drill([[b.dataset.dim, b.dataset.v]])));

/* ===== comparison bars ===== */
function comparisonBar(canvasId, field, dim) {
  const rows = DATA.rates_comparison[field];
  const keys = Object.keys(rows).sort((a, b) => rows[b].no_convert_pct - rows[a].no_convert_pct);
  new Chart(document.getElementById(canvasId), {
    type: "bar",
    data: {
      labels: keys.map(k => pretty(dim + ":" + k)),
      datasets: [
        { label: "senza contratto", data: keys.map(k => rows[k].no_convert_pct),
          backgroundColor: C.rust, borderRadius: 4, maxBarThickness: 22 },
        { label: "convertiti", data: keys.map(k => rows[k].convert_pct),
          backgroundColor: C.pine, borderRadius: 4, maxBarThickness: 22 },
      ],
    },
    options: {
      indexAxis: "y", maintainAspectRatio: false,
      scales: {
        x: { max: 100, ticks: { callback: v => v + "%" }, grid: { color: "#eee8da" } },
        y: { grid: { display: false }, ticks: { font: { size: 13, weight: 600 } } },
      },
      plugins: { legend: { position: "bottom", labels: { boxWidth: 14, boxHeight: 14 } },
                 tooltip: { callbacks: { label: c => c.dataset.label + ": " + c.parsed.x + "%" } } },
      onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
      onClick: (e, els) => {
        if (!els.length) return;
        const k = keys[els[0].index];
        const esito = els[0].datasetIndex === 1 ? "convert" : "no_convert";
        drill([[dim, k]], esito);
      },
    },
  });
}
comparisonBar("chartExpectation", "caller_expectation", "exp");
comparisonBar("chartBlocker", "conversion_blocker", "blk");

/* ===== fornitore × argomento (100% stacked, computed from CALLS) ===== */
const EXP_ORDER = ["contact_supplier_direct", "support_existing_contract", "new_contract", "info_only", "other"];
const EXP_COLORS = { contact_supplier_direct: "#274a6d", support_existing_contract: "#36618e",
                     new_contract: C.pine, info_only: C.amber, other: "#d8d2c4" };
const fornArg = {};
CALLS.filter(c => c.esito === "no_convert").forEach(c => {
  fornArg[c.fornitore] = fornArg[c.fornitore] || { total: 0 };
  fornArg[c.fornitore][c.caller_expectation] = (fornArg[c.fornitore][c.caller_expectation] || 0) + 1;
  fornArg[c.fornitore].total += 1;
});
const faKeys = Object.keys(fornArg).sort((a, b) => fornArg[b].total - fornArg[a].total).slice(0, 10);
new Chart(document.getElementById("chartFornArg"), {
  type: "bar",
  plugins: [ChartDataLabels],
  data: {
    labels: faKeys.map(f => f + "  (" + fornArg[f].total + ")"),
    datasets: EXP_ORDER.map(exp => ({
      label: pretty("exp:" + exp),
      data: faKeys.map(f => Math.round(((fornArg[f][exp] || 0) / fornArg[f].total) * 1000) / 10),
      backgroundColor: EXP_COLORS[exp], borderRadius: 2, maxBarThickness: 26,
    })),
  },
  options: {
    indexAxis: "y", maintainAspectRatio: false,
    scales: {
      x: { stacked: true, max: 100, ticks: { callback: v => v + "%" }, grid: { color: "#eee8da" } },
      y: { stacked: true, grid: { display: false }, ticks: { font: { size: 12.5, weight: 600 } } },
    },
    plugins: {
      legend: { position: "bottom", labels: { boxWidth: 13, boxHeight: 13 } },
      tooltip: { callbacks: { label: ctx => {
        const f = faKeys[ctx.dataIndex], exp = EXP_ORDER[ctx.datasetIndex];
        return pretty("exp:" + exp) + ": " + (fornArg[f][exp] || 0) + " chiamate (" + ctx.parsed.x + "%)";
      }}},
      datalabels: {
        display: ctx => ctx.dataset.data[ctx.dataIndex] >= 7,
        formatter: v => Math.round(v) + "%",
        color: ctx => ["info_only", "other"].includes(EXP_ORDER[ctx.datasetIndex]) ? "#1b2730" : "#fff",
        font: { family: "'Archivo', sans-serif", size: 11, weight: 700 },
      },
    },
    onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
    onClick: (e, els) => {
      if (!els.length) return;
      resetFilters();
      sel("f-esito").value = "no_convert";
      sel("f-forn").value = faKeys[els[0].index];
      sel("f-exp").value = EXP_ORDER[els[0].datasetIndex];
      render();
      document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
    },
  },
});

/* ===== deep-dive: cosa volevano dal fornitore (from 02d, computed from CALLS) ===== */
const SR_ORDER = ["billing_issue", "complaint_unwanted", "technical_meter_fault", "contract_closure",
                  "voltura_subentro", "payment_dunning", "activation_with_supplier", "info_request", "other"];
const SR_COLORS = { billing_issue: C.rust, complaint_unwanted: "#8d3a52", technical_meter_fault: C.amber,
                    contract_closure: "#274a6d", voltura_subentro: C.blue, payment_dunning: "#b97a3d",
                    activation_with_supplier: C.pine, info_request: "#3f8f8a", other: "#d8d2c4" };
const srCalls = CALLS.filter(c => c.sr_type);
if (srCalls.length) {
  document.getElementById("sec-deepdive").style.display = "";
  sel("f-sr").style.display = "";

  const srForn = {};
  srCalls.forEach(c => {
    srForn[c.fornitore] = srForn[c.fornitore] || { total: 0 };
    srForn[c.fornitore][c.sr_type] = (srForn[c.fornitore][c.sr_type] || 0) + 1;
    srForn[c.fornitore].total += 1;
  });
  const srKeys = Object.keys(srForn).sort((a, b) => srForn[b].total - srForn[a].total).slice(0, 10);
  new Chart(document.getElementById("chartSupplierReq"), {
    type: "bar",
    plugins: [ChartDataLabels],
    data: {
      labels: srKeys.map(f => f + "  (" + srForn[f].total + ")"),
      datasets: SR_ORDER.map(t => ({
        label: pretty("sr:" + t),
        data: srKeys.map(f => srForn[f][t] || 0),
        backgroundColor: SR_COLORS[t], borderRadius: 2, maxBarThickness: 26,
      })),
    },
    options: {
      indexAxis: "y", maintainAspectRatio: false,
      scales: { x: { stacked: true, grid: { color: "#eee8da" } },
                y: { stacked: true, grid: { display: false }, ticks: { font: { size: 12.5, weight: 600 } } } },
      plugins: {
        legend: { position: "bottom", labels: { boxWidth: 13, boxHeight: 13, font: { size: 11.5 } } },
        tooltip: { callbacks: { label: ctx => {
          const f = srKeys[ctx.dataIndex], t = SR_ORDER[ctx.datasetIndex], n = srForn[f][t] || 0;
          return pretty("sr:" + t) + ": " + n + " chiamate (" +
                 Math.round(n / srForn[f].total * 100) + "%)";
        }}},
        datalabels: {
          display: ctx => {
            const f = srKeys[ctx.dataIndex];
            return (ctx.dataset.data[ctx.dataIndex] / srForn[f].total) >= .08;
          },
          formatter: (v, ctx) => Math.round(v / srForn[srKeys[ctx.dataIndex]].total * 100) + "%",
          color: ctx => ["technical_meter_fault", "other", "info_request"].includes(SR_ORDER[ctx.datasetIndex])
                        ? "#1b2730" : "#fff",
          font: { family: "'Archivo', sans-serif", size: 11, weight: 700 },
        },
      },
      onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
      onClick: (e, els) => {
        if (!els.length) return;
        resetFilters();
        sel("f-forn").value = srKeys[els[0].index];
        sel("f-sr").value = SR_ORDER[els[0].datasetIndex];
        render();
        document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
      },
    },
  });

  const srTotals = {};
  srCalls.forEach(c => srTotals[c.sr_type] = (srTotals[c.sr_type] || 0) + 1);
  document.getElementById("sr-chips").innerHTML =
    '<div class="nodecol" style="grid-column:1/-1"><h4>Richieste totali · tutte le pagine</h4>' +
    '<div style="display:flex;flex-wrap:wrap;gap:6px">' +
    Object.entries(srTotals).sort((a, b) => b[1] - a[1]).map(([t, n]) =>
      `<button class="chip c-blk" style="width:auto;margin:0" data-sr="${t}">
         <span>${pretty("sr:" + t)}</span><span class="n">${n}</span></button>`).join("") +
    "</div></div>";
  document.querySelectorAll("#sr-chips .chip").forEach(b =>
    b.addEventListener("click", () => {
      resetFilters();
      sel("f-sr").value = b.dataset.sr;
      render();
      document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
    }));

  fillSelect("f-sr", srCalls.map(c => c.sr_type), "sr");
}

/* ===== fornitore + salvageable ===== */
const matrix = DATA.blocker_by_fornitore;
const fornitori = Object.keys(matrix);
const blockers = [...new Set(fornitori.flatMap(f => Object.keys(matrix[f])))];
const palette = [C.rust, C.amber, C.blue, "#8d5a97", "#3f8f8a", C.soft, C.ink, "#b97a3d", "#7d9a4f"];
new Chart(document.getElementById("chartFornitore"), {
  type: "bar",
  data: {
    labels: fornitori,
    datasets: blockers.map((b, i) => ({
      label: pretty("blk:" + b),
      data: fornitori.map(f => matrix[f][b] || 0),
      backgroundColor: palette[i % palette.length],
      borderRadius: 2, maxBarThickness: 40,
    })),
  },
  options: {
    maintainAspectRatio: false,
    scales: { x: { stacked: true, grid: { display: false }, ticks: { font: { size: 11.5 } } },
              y: { stacked: true, grid: { color: "#eee8da" } } },
    plugins: { legend: { position: "bottom", labels: { boxWidth: 12, boxHeight: 12, font: { size: 11.5 } } } },
    onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
    onClick: (e, els) => {
      if (!els.length) return;
      resetFilters();
      sel("f-esito").value = "no_convert";
      sel("f-forn").value = fornitori[els[0].index];
      render();
      document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
    },
  },
});

new Chart(document.getElementById("chartSalvageable"), {
  type: "doughnut",
  data: {
    labels: ["sì, recuperabile", "forse", "no"],
    datasets: [{ data: [salNC.yes || 0, salNC.maybe || 0, salNC.no || 0],
                 backgroundColor: [C.pine, C.amber, "#d8d2c4"], borderColor: "#fdfcf9", borderWidth: 3 }],
  },
  options: {
    maintainAspectRatio: false, cutout: "58%",
    plugins: { legend: { position: "bottom", labels: { boxWidth: 14, boxHeight: 14 } } },
    onHover: (e, els) => { e.native.target.style.cursor = els.length ? "pointer" : "default"; },
    onClick: (e, els) => {
      if (!els.length) return;
      resetFilters();
      sel("f-esito").value = "no_convert";
      sel("f-sal").value = ["yes", "maybe", "no"][els[0].index];
      render();
      document.getElementById("explorer").scrollIntoView({ behavior: "smooth" });
    },
  },
});

/* ===== call explorer ===== */
const PRESETS = [
  { name: "Non voleva comprare", f: c => c.esito === "no_convert" && c.conversion_blocker === "wrong_intent" },
  { name: "Credeva fosse il fornitore", f: c => c.esito === "no_convert" && c.thought_calling_supplier === true },
  { name: "Recuperabili", f: c => c.esito === "no_convert" && (c.salvageable === "yes" || c.salvageable === "maybe") },
  { name: "Gestione operatore", f: c => c.esito === "no_convert" && c.conversion_blocker === "operator_handling" },
  { name: "Riattacca di colpo", f: c => c.esito === "no_convert" && c.breakdown_stage === "abrupt_end" },
];

function fillSelect(id, values, dim) {
  const el = sel(id);
  [...new Set(values)].sort().forEach(v => {
    const o = document.createElement("option");
    o.value = v;
    o.textContent = dim ? pretty(dim + ":" + v) : v;
    el.appendChild(o);
  });
}
fillSelect("f-esito", CALLS.map(c => c.esito));
fillSelect("f-exp", CALLS.map(c => c.caller_expectation), "exp");
fillSelect("f-stage", CALLS.map(c => c.breakdown_stage), "stage");
fillSelect("f-blk", CALLS.map(c => c.conversion_blocker), "blk");
fillSelect("f-sal", CALLS.map(c => c.salvageable));
fillSelect("f-forn", CALLS.map(c => c.fornitore));

document.getElementById("presets").innerHTML = PRESETS.map(
  (p, i) => `<button class="preset" data-i="${i}">${p.name}</button>`
).join("");
document.querySelectorAll(".preset").forEach(btn => btn.addEventListener("click", () => {
  const i = +btn.dataset.i;
  const wasOn = activePreset === i;
  resetFilters();
  activePreset = wasOn ? null : i;
  document.querySelectorAll(".preset").forEach(b => b.classList.toggle("on", +b.dataset.i === activePreset));
  render();
}));

function anyFilterActive() {
  return activePreset !== null || sel("f-text").value.trim() !== "" ||
    ["f-esito","f-exp","f-stage","f-blk","f-sal","f-forn","f-sr"].some(id => sel(id).value !== "");
}

function filtered() {
  const fe = sel("f-esito").value, fx = sel("f-exp").value, fs = sel("f-stage").value,
        fb = sel("f-blk").value, fl = sel("f-sal").value, ff = sel("f-forn").value,
        fr = sel("f-sr").value,
        q = sel("f-text").value.trim().toLowerCase();
  return CALLS.filter(c => {
    if (activePreset !== null && !PRESETS[activePreset].f(c)) return false;
    if (fe && c.esito !== fe) return false;
    if (fx && c.caller_expectation !== fx) return false;
    if (fs && c.breakdown_stage !== fs) return false;
    if (fb && c.conversion_blocker !== fb) return false;
    if (fl && c.salvageable !== fl) return false;
    if (ff && c.fornitore !== ff) return false;
    if (fr && c.sr_type !== fr) return false;
    if (q && !(c.transcript.toLowerCase().includes(q) ||
               (c.breakdown_evidence || "").toLowerCase().includes(q) ||
               (c.blocker_evidence || "").toLowerCase().includes(q) ||
               (c.sr_detail || "").toLowerCase().includes(q) ||
               (c.sr_problem || "").toLowerCase().includes(q) ||
               c.id.toLowerCase().includes(q))) return false;
    return true;
  });
}

function highlight(transcript, quotes) {
  let html = esc(transcript);
  quotes.filter(q => q && q.length > 12 && q !== "Non emerge una citazione chiara").forEach(q => {
    const eq = esc(q);
    if (html.includes(eq)) html = html.split(eq).join(`<mark>${eq}</mark>`);
  });
  return html;
}

const PAGE = 50;
let shown = PAGE;
let current = [];

function callRow(c) {
  const hot = c.conversion_blocker === "wrong_intent" || c.conversion_blocker === "operator_handling";
  return `<div class="call" data-id="${c.id}">
    <div class="call-head">
      <span class="cid">${c.id}</span>
      <span class="badge ${c.esito === "convert" ? "b-conv" : "b-noconv"}">${c.esito === "convert" ? "convertita" : "persa"}</span>
      <span class="badge b-exp">${pretty("exp:" + c.caller_expectation)}</span>
      ${c.thought_calling_supplier ? '<span class="badge b-tcs">credeva fornitore</span>' : ""}
      <span class="badge b-stage">${pretty("stage:" + c.breakdown_stage)}</span>
      <span class="badge b-blk${hot ? " hot" : ""}">${pretty("blk:" + c.conversion_blocker)}</span>
      <span class="badge b-sal-${c.salvageable}">recuperabile: ${c.salvageable === "yes" ? "sì" : c.salvageable === "maybe" ? "forse" : "no"}</span>
      <span class="badge b-forn">${c.fornitore}</span>
    </div>
    <div class="call-body"></div>
  </div>`;
}

function openCall(div, c) {
  const body = div.querySelector(".call-body");
  if (!body.innerHTML) {
    let sr = "";
    if (c.sr_type) {
      sr = `<div class="ev" style="border-left-color:#36618e;background:#e3ebf3">
              <b style="color:#36618e">COSA VOLEVA DAL FORNITORE — ${pretty("sr:" + c.sr_type)}</b>
              ${esc(c.sr_detail)}${c.sr_problem ? "<br><b style='color:#36618e;margin-top:6px'>PROBLEMA RACCONTATO</b>" + esc(c.sr_problem) : ""}</div>`;
    }
    body.innerHTML = sr +
      `<div class="ev"><b>DOVE SI ROMPE — ${pretty("stage:" + c.breakdown_stage)}</b>${esc(c.breakdown_evidence)}</div>` +
      `<div class="ev"><b>PERCHÉ — ${pretty("blk:" + c.conversion_blocker)}</b>${esc(c.blocker_evidence)}</div>` +
      `<div class="tx">${highlight(c.transcript, [c.breakdown_evidence, c.blocker_evidence, c.sr_evidence])}</div>`;
  }
  div.classList.toggle("open");
}

function render(reset = true) {
  if (reset) shown = PAGE;
  current = filtered();
  document.getElementById("count").innerHTML =
    `<b>${current.length}</b> chiamate` + (current.length !== CALLS.length ? ` su ${CALLS.length}` : "");
  document.getElementById("clear").style.display = anyFilterActive() ? "inline" : "none";
  const slice = current.slice(0, shown);
  document.getElementById("calls").innerHTML = slice.map(callRow).join("");
  document.querySelectorAll("#calls .call").forEach((div, i) =>
    div.querySelector(".call-head").addEventListener("click", () => openCall(div, slice[i])));
  document.getElementById("more").style.display = current.length > shown ? "block" : "none";
}

["f-esito","f-exp","f-stage","f-blk","f-sal","f-forn","f-sr"].forEach(id =>
  sel(id).addEventListener("change", () => render()));
sel("f-text").addEventListener("input", () => render());
document.getElementById("clear").addEventListener("click", () => { resetFilters(); render(); });
document.getElementById("more").addEventListener("click", () => { shown += PAGE; render(false); });

render();

document.getElementById("foot").textContent =
  `Pipeline new-transcript step 02c→07 · estrazione MiniMax M3 (schema enum-locked, temperature 0) · ` +
  `gate coverage no_convert ${cov.coverage_no_convert_pct}% (soglia 95%) · ` +
  `le citazioni sono estratti testuali dei transcript; audio a volte sporco.`;
</script>
</body>
</html>
"""


def main():
    pivot = json.loads(PIVOT.read_text(encoding="utf-8"))
    calls = build_calls()
    html = HTML.replace("__PIVOT_JSON__", json.dumps(pivot, ensure_ascii=False))
    html = html.replace("__CALLS_JSON__", json.dumps(calls, ensure_ascii=False).replace("</", "<\\/"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"[nv-dashboard] wrote {OUT} ({len(calls)} calls embedded)")


if __name__ == "__main__":
    main()
