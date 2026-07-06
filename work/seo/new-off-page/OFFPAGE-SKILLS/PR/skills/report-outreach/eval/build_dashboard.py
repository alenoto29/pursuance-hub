#!/usr/bin/env python3
"""build_dashboard.py — assemble the model-routing benchmark dashboard.

Scans runs/<scenario>/<report>/cost.json, merges eval/ratings.json (you fill
"<scenario>/<report>": 1-10), and writes a self-contained eval/dashboard.html
with per-run detail + per-scenario cost/quality aggregates and a scatter.

Usage: python3 build_dashboard.py   (run from eval/ or anywhere; paths are resolved)
"""
import csv as csvmod
import json
from pathlib import Path

EVAL = Path(__file__).resolve().parent
SKILL = EVAL.parent
RUNS = SKILL / "runs"
SPEC = json.loads((EVAL / "run_spec.json").read_text())


def load_csv(run_dir: Path) -> dict:
    """Read the run's output CSV (OUTPUT/*.csv) into {file, header, rows} for the popup."""
    out = run_dir / "OUTPUT"
    files = sorted(out.glob("*.csv")) if out.exists() else []
    if not files:
        return {"file": None, "header": [], "rows": []}
    with files[0].open(encoding="utf-8") as f:
        data = list(csvmod.reader(f))
    return {"file": files[0].name, "header": data[0] if data else [], "rows": data[1:]}


def load_runs() -> list:
    runs = []
    for cost_p in sorted(RUNS.glob("*/*/cost.json")):
        r = json.loads(cost_p.read_text())
        r["csv"] = load_csv(cost_p.parent)
        runs.append(r)
    return runs


def main() -> None:
    ratings_p = EVAL / "ratings.json"
    ratings = json.loads(ratings_p.read_text()) if ratings_p.exists() else {}
    runs = load_runs()
    for r in runs:
        key = f"{r['scenario']}/{r['report']}"
        r["rating"] = ratings.get(key)

    data = {
        "scenarios": SPEC["scenarios"],
        "runs": runs,
        "n_reports": len(SPEC["reports"]),
    }
    html = HTML_TEMPLATE.replace("/*DATA*/", json.dumps(data, ensure_ascii=False))
    (EVAL / "dashboard.html").write_text(html, encoding="utf-8")
    rated = sum(1 for r in runs if r.get("rating") is not None)
    print(f"dashboard.html written: {len(runs)} runs, {rated} rated. "
          f"Fill eval/ratings.json then rerun to refresh.")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>report-outreach · model-routing benchmark</title>
<style>
  :root{--bg:#0f1117;--card:#1a1d27;--line:#2a2e3c;--txt:#e6e8ee;--mut:#9aa0b4;--acc:#5a52ff;--ok:#00bc7d;--warn:#fd9a00;--err:#ff2056}
  *{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.5 -apple-system,Inter,system-ui,sans-serif}
  .wrap{max-width:1180px;margin:0 auto;padding:28px 18px}
  h1{font-size:20px;margin:0 0 4px} .sub{color:var(--mut);margin:0 0 22px;font-size:13px}
  h2{font-size:15px;margin:26px 0 10px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
  .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
  .card .s{font-size:22px;font-weight:700} .card .l{color:var(--mut);font-size:12px}
  .card .roles{font-size:11px;color:var(--mut);margin-top:6px;font-family:ui-monospace,monospace}
  .big{font-size:26px;font-weight:800} .pos{color:var(--ok)} .neg{color:var(--err)}
  table{width:100%;border-collapse:collapse;margin-top:8px;font-size:13px}
  th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line)} th{color:var(--mut);font-weight:600;font-size:11px;text-transform:uppercase}
  td.num{text-align:right;font-variant-numeric:tabular-nums} tr:hover td{background:#20242f}
  .pill{display:inline-block;padding:1px 7px;border-radius:20px;font-size:11px;font-weight:600}
  .pass{background:rgba(0,188,125,.15);color:var(--ok)} .fail{background:rgba(255,32,86,.15);color:var(--err)}
  .mdl{font-family:ui-monospace,monospace;font-size:11px;color:var(--mut)}
  .rate{font-weight:700} .norate{color:var(--warn)}
  .scatter{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-top:8px}
  svg text{fill:var(--mut);font-size:11px} .dot{r:7;opacity:.9}
  .legend{font-size:12px;color:var(--mut);margin-top:8px}
  code{background:#20242f;padding:1px 5px;border-radius:5px;font-size:12px}
  .view{cursor:pointer;color:var(--acc);font-weight:600;text-decoration:underline}
  tr.run{cursor:pointer}
  .ov{position:fixed;inset:0;background:rgba(0,0,0,.66);display:none;align-items:flex-start;justify-content:center;z-index:50;overflow:auto;padding:34px 16px}
  .ov.on{display:flex}
  .modal{background:var(--card);border:1px solid var(--line);border-radius:14px;max-width:1040px;width:100%;padding:18px 20px}
  .modal h3{margin:0 0 2px;font-size:16px} .modal .mf{color:var(--mut);font-size:12px;font-family:ui-monospace,monospace;margin:0 0 12px;word-break:break-all}
  .modal .x{float:right;cursor:pointer;color:var(--mut);font-size:20px;line-height:1;padding:0 4px}
  .modal table{font-size:12px} .modal td,.modal th{padding:5px 8px;white-space:nowrap;max-width:340px;overflow:hidden;text-overflow:ellipsis}
  .modal td:last-child{white-space:normal;max-width:380px}
  .src-dashboard{color:var(--ok)} .src-discovery{color:var(--warn)}
</style></head><body><div class="wrap">
<h1>report-outreach · model-routing benchmark</h1>
<p class="sub">Best cost↔quality model combo. 4 scenarios × 6 reports. Ratings 1–10 from <code>eval/ratings.json</code>. Emails/DR mocked → quality = relevance/coverage, not email accuracy.</p>
<div id="agg"></div>
<h2>Cost ↔ Quality</h2><div class="scatter"><svg id="sc" width="100%" height="300" viewBox="0 0 700 300"></svg><div class="legend">x = avg cost/run (USD) · y = avg rating (1–10) · top-left = best. Unrated scenarios omitted.</div></div>
<h2>Per-run detail</h2><p class="legend">Click any row (or “view CSV”) to see the full outreach list that run produced.</p><div id="tbl"></div>
<div class="ov" id="ov" onclick="if(event.target===this)closeCsv()"><div class="modal" id="modal"></div></div>
<script>
const D=/*DATA*/;
const SC=Object.keys(D.scenarios);
const fmt=n=>n==null?'—':'$'+n.toFixed(3);
function agg(){
  const box=document.getElementById('agg');const cards=[];
  for(const s of SC){
    const rs=D.runs.filter(r=>r.scenario===s);
    const rated=rs.filter(r=>r.rating!=null);
    const avgC=rs.length?rs.reduce((a,r)=>a+r.total_cost_usd,0)/rs.length:null;
    const avgR=rated.length?rated.reduce((a,r)=>a+r.rating,0)/rated.length:null;
    const ovs=rs.map(r=>r.overlap_at_25&&r.overlap_at_25.overlap).filter(v=>v!=null);
    const avgOv=ovs.length?ovs.reduce((a,v)=>a+v,0)/ovs.length:null;
    const m=D.scenarios[s];
    cards.push(`<div class="card"><div class="l">scenario ${s} · ${rs.length}/${D.n_reports} runs</div>
      <div class="s">${avgR!=null?avgR.toFixed(1)+'<span class="l">/10</span>':'<span class="norate">unrated</span>'}</div>
      <div class="l">avg cost ${fmt(avgC)} /run${avgR!=null?' · $/pt '+(avgC/avgR).toFixed(3):''}</div>
      <div class="roles">plan:${m.first} · disc:${m.discovery||m.fetch} · judge:${m.complete}</div>
      ${avgOv!=null?`<div class="l">avg overlap@25 ${(avgOv*100).toFixed(0)}%</div>`:''}</div>`);
  }
  box.innerHTML='<div class="cards">'+cards.join('')+'</div>';
}
function scatter(){
  const svg=document.getElementById('sc');const W=700,H=300,pad=46;
  const pts=SC.map(s=>{const rs=D.runs.filter(r=>r.scenario===s);const rated=rs.filter(r=>r.rating!=null);
    if(!rs.length||!rated.length)return null;
    return{s,c:rs.reduce((a,r)=>a+r.total_cost_usd,0)/rs.length,r:rated.reduce((a,r)=>a+r.rating,0)/rated.length};}).filter(Boolean);
  if(!pts.length){svg.innerHTML='<text x="46" y="150">No rated runs yet — fill ratings.json.</text>';return;}
  const cs=pts.map(p=>p.c),maxC=Math.max(...cs)*1.15||1,minC=0;
  const x=c=>pad+(c-minC)/(maxC-minC)*(W-pad-20), y=r=>H-pad-(r-0)/10*(H-pad-20);
  let g='';for(let i=0;i<=10;i+=2){const yy=y(i);g+=`<line x1="${pad}" y1="${yy}" x2="${W-20}" y2="${yy}" stroke="#2a2e3c"/><text x="8" y="${yy+4}">${i}</text>`;}
  g+=`<text x="${W/2}" y="${H-8}">avg cost / run (USD)</text>`;
  const col={A:'#5a52ff',B:'#00bc7d',C:'#fd9a00',D:'#ff2056'};
  for(const p of pts){g+=`<circle class="dot" cx="${x(p.c)}" cy="${y(p.r)}" fill="${col[p.s]||'#5a52ff'}"/><text x="${x(p.c)+10}" y="${y(p.r)+4}" style="fill:var(--txt);font-weight:700">${p.s} ($${p.c.toFixed(2)}, ${p.r.toFixed(1)})</text>`;}
  svg.innerHTML=g;
}
const runKey=r=>r.scenario+'/'+r.report;
const RUNMAP={};D.runs.forEach(r=>RUNMAP[runKey(r)]=r);
function tbl(){
  const rows=D.runs.slice().sort((a,b)=>(a.scenario+a.report).localeCompare(b.scenario+b.report)).map(r=>{
    const st=r.stages,mix=r.source_mix||{};
    const disc=st.discovery||st.fetch||{};        // tollerante: vecchio `fetch` o nuovo `discovery`
    const qa=`<span class="pill ${r.qa==='PASS'?'pass':'fail'}">${r.qa||'?'}</span>`;
    const n=(r.csv&&r.csv.rows)?r.csv.rows.length:0;
    const ov=r.overlap_at_25&&r.overlap_at_25.overlap;
    const ovCls=ov==null?'norate':(ov>=0.8?'pos':'neg');
    const ceil=r.total_cost_usd!=null&&r.total_cost_usd<=0.50;
    const totCls=r.cost_ceiling_ok===false||(!ceil&&r.total_cost_usd!=null)?'neg':'';
    return `<tr class="run" onclick="openCsv('${r.scenario}','${r.report}')"><td><b>${r.scenario}</b></td><td>${r.report}</td>
      <td class="mdl">${r.models.complete}</td>
      <td class="num">${fmt(st.plan&&st.plan.cost_usd)}</td><td class="num">${fmt(disc.cost_usd)}</td><td class="num">${fmt(st.complete&&st.complete.cost_usd)}</td>
      <td class="num ${totCls}"><b>${fmt(r.total_cost_usd)}</b></td>
      <td class="num ${ovCls}">${ov!=null?(ov*100).toFixed(0)+'%':'—'}</td>
      <td class="num">${r.csv_rows??'—'}</td><td class="num">${(mix.dashboard??'?')+'/'+(mix.discovery??'?')}</td>
      <td>${qa}</td>
      <td class="num ${r.rating!=null?'rate':'norate'}">${r.rating!=null?r.rating:'—'}</td>
      <td><span class="view">view CSV${n?' ('+n+')':''}</span></td></tr>`;
  }).join('');
  document.getElementById('tbl').innerHTML=`<table><thead><tr>
    <th>Sc</th><th>Report</th><th>judge</th><th>plan$</th><th>disc$</th><th>judge$</th><th>total$</th>
    <th>ovl@25</th><th>rows</th><th>dash/disc</th><th>QA</th><th>rating</th><th></th></tr></thead><tbody>${rows}</tbody></table>`;
}
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
function openCsv(sc,rep){
  const r=RUNMAP[sc+'/'+rep];if(!r)return;const c=r.csv||{header:[],rows:[]};
  const srcIdx=c.header.indexOf('source');
  const head='<tr>'+c.header.map(h=>`<th>${esc(h)}</th>`).join('')+'</tr>';
  const body=c.rows.length?c.rows.map(row=>'<tr>'+row.map((v,i)=>{
    const cls=(i===srcIdx)?(' class="src-'+esc(v)+'"'):'';return `<td${cls}>${esc(v)}</td>`;}).join('')+'</tr>').join('')
    :`<tr><td colspan="${c.header.length||1}" style="color:var(--mut)">no CSV rows (run failed QA or produced none)</td></tr>`;
  document.getElementById('modal').innerHTML=`<span class="x" onclick="closeCsv()">✕</span>
    <h3>${sc} · ${rep} <span class="pill ${r.qa==='PASS'?'pass':'fail'}">${r.qa||'?'}</span></h3>
    <p class="mf">${esc(c.file||'(no file)')} · ${c.rows.length} journalists · judge:${r.models.complete} · ${fmt(r.total_cost_usd)}${r.overlap_at_25&&r.overlap_at_25.overlap!=null?' · overlap@25 '+(r.overlap_at_25.overlap*100).toFixed(0)+'%':''}</p>
    <table><thead>${head}</thead><tbody>${body}</tbody></table>`;
  document.getElementById('ov').classList.add('on');
}
function closeCsv(){document.getElementById('ov').classList.remove('on');}
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeCsv();});
agg();scatter();tbl();
</script></div></body></html>"""


if __name__ == "__main__":
    main()
