"""Step 08: render output/nv_reader.html from per-call data.

Reader-first dashboard: master-detail browser so a colleague can read every
numero-verde call and understand WHAT the caller wanted and WHY it didn't convert.

Deterministic, no LLM. Self-contained single HTML file, all data inlined.
Sources per call:
  data/02c_nv_analysis/<id>.json   pain-point structured fields (NV filter)
  data/02_call_briefs/<id>.json    quick_summary + reason/stop (graceful omit)
  data/02d_supplier_request/<id>.json  what they wanted from the supplier (if any)
  data/01_cleaned/<id>.txt         raw transcript (no speaker labels)
  data/00_split.json               manifest (url -> NV filter, esito, fornitore)

07_nv_dashboard.py (charts/Sankey) is left untouched.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
ANALYSIS_DIR = PROJECT_ROOT / "data" / "02c_nv_analysis"
BRIEF_DIR = PROJECT_ROOT / "data" / "02_call_briefs"
SUPPLIER_REQ_DIR = PROJECT_ROOT / "data" / "02d_supplier_request"
CLEANED_DIR = PROJECT_ROOT / "data" / "01_cleaned"
MANIFEST = PROJECT_ROOT / "data" / "00_split.json"
OUT = PROJECT_ROOT / "output" / "nv_reader.html"


def build_calls() -> list[dict]:
    manifest = {r["row_id"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    calls = []
    for path in sorted(ANALYSIS_DIR.glob("*.json")):
        row = manifest.get(path.stem)
        url = (row.get("url") if row else "") or ""
        if "papernest.it" not in url or "numero-verde" not in url:
            continue
        if path.stat().st_size == 0:
            continue
        a = json.loads(path.read_text(encoding="utf-8"))

        cleaned_path = CLEANED_DIR / f"{path.stem}.txt"
        transcript = cleaned_path.read_text(encoding="utf-8") if cleaned_path.exists() else ""

        brief = {}
        bp = BRIEF_DIR / f"{path.stem}.json"
        if bp.exists() and bp.stat().st_size > 0:
            br = json.loads(bp.read_text(encoding="utf-8"))
            brief = {
                "quick_summary": br.get("quick_summary") or "",
                "primary_call_reason": br.get("primary_call_reason") or "",
                "primary_call_reason_evidence": br.get("primary_call_reason_evidence") or "",
                "stop_reason": br.get("conversation_stop_reason") or "",
                "stop_reason_evidence": br.get("conversation_stop_reason_evidence") or "",
            }

        sr = {}
        srp = SUPPLIER_REQ_DIR / f"{path.stem}.json"
        if srp.exists() and srp.stat().st_size > 0:
            srr = json.loads(srp.read_text(encoding="utf-8"))
            sr = {
                "sr_type": srr.get("request_type") or "",
                "sr_detail": srr.get("request_detail") or "",
                "sr_problem": srr.get("problem_mentioned") or "",
                "sr_evidence": srr.get("evidence") or "",
            }

        calls.append({
            "id": path.stem,
            "esito": row.get("esito"),
            "fornitore": row.get("fornitore", "unknown"),
            **{k: a.get(k) for k in (
                "caller_expectation", "thought_calling_supplier", "breakdown_stage",
                "breakdown_evidence", "conversion_blocker", "blocker_evidence",
                "salvageable", "confidence")},
            **brief,
            **sr,
            "transcript": transcript,
        })
    return calls


def blocker_order(calls: list[dict]) -> list[str]:
    c = Counter(x["conversion_blocker"] for x in calls
                if x["esito"] == "no_convert" and x.get("conversion_blocker"))
    return [k for k, _ in c.most_common()]


LABELS = {
    "exp": {
        "contact_supplier_direct": "Voleva parlare col fornitore",
        "support_existing_contract": "Supporto sul suo contratto",
        "new_contract": "Voleva un contratto nuovo",
        "info_only": "Solo informazioni",
        "other": "Altro motivo",
    },
    "stage": {
        "greeting": "Saluto iniziale", "identification": "Identificazione",
        "need_discovery": "Capire il bisogno", "offer_pitch": "Presentazione offerta",
        "objection": "Obiezione", "data_collection": "Raccolta dati",
        "closing": "Chiusura", "abrupt_end": "Chiamata troncata",
    },
    "blk": {
        "wrong_intent": "Intento sbagliato (non voleva comprare)",
        "operator_handling": "Gestione operatore",
        "technical_call_quality": "Qualità della linea / audio",
        "already_has_contract": "Aveva già sistemato",
        "language_comprehension": "Lingua / comprensione",
        "price": "Prezzo", "trust": "Diffidenza", "none": "Nessun blocco",
        "other": "Altro blocco",
    },
    "sr": {
        "billing_issue": "Bolletta strana / errata",
        "activation_with_supplier": "Attivare con quel fornitore",
        "contract_closure": "Disdetta / chiusura",
        "voltura_subentro": "Voltura / subentro",
        "technical_meter_fault": "Guasto / contatore / allaccio",
        "payment_dunning": "Pagamenti / solleciti",
        "complaint_unwanted": "Reclamo / mai richiesto",
        "info_request": "Informazioni",
        "other": "Altra richiesta",
    },
    "salv": {"yes": "Sì, recuperabile", "maybe": "Forse recuperabile", "no": "Non recuperabile"},
    "conf": {"high": "Affidabilità alta", "medium": "Affidabilità media", "low": "Affidabilità bassa"},
    "esito": {"no_convert": "Non convertito", "convert": "Convertito"},
}


HTML = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Numero verde · lettore chiamate</title>
<style>
  :root{
    --bg:#f4f6f9; --panel:#fff; --ink:#1c2630; --mut:#67768a; --line:#e2e8f0;
    --accent:#274a6d; --bad:#c0392b; --warn:#b9770e; --ok:#1e7f4f;
    --hl:#fff3bf;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%}
  body{font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
       color:var(--ink);background:var(--bg)}
  header{padding:14px 20px;background:var(--panel);border-bottom:1px solid var(--line)}
  header h1{margin:0;font-size:18px}
  header p{margin:3px 0 0;color:var(--mut);font-size:13px}

  .stats{display:flex;gap:18px;flex-wrap:wrap;align-items:center;
         padding:10px 20px;background:var(--panel);border-bottom:1px solid var(--line);font-size:13px}
  .stats .big{font-size:20px;font-weight:700;margin-right:4px}
  .bars{display:flex;gap:14px;flex-wrap:wrap;flex:1}
  .bar{min-width:150px}
  .bar .lab{display:flex;justify-content:space-between;color:var(--mut);font-size:12px;margin-bottom:2px}
  .bar .track{height:7px;background:var(--line);border-radius:4px;overflow:hidden}
  .bar .fill{height:100%;background:var(--accent);border-radius:4px}

  .filters{display:flex;gap:10px;flex-wrap:wrap;align-items:center;
           padding:10px 20px;background:var(--panel);border-bottom:1px solid var(--line)}
  .filters select,.filters input{font:13px inherit;padding:6px 9px;border:1px solid var(--line);
           border-radius:7px;background:#fff;color:var(--ink)}
  .filters input[type=search]{min-width:230px;flex:1;max-width:360px}
  .toggle{display:inline-flex;border:1px solid var(--line);border-radius:7px;overflow:hidden}
  .toggle button{border:0;background:#fff;padding:6px 12px;font:13px inherit;cursor:pointer;color:var(--mut)}
  .toggle button.on{background:var(--accent);color:#fff}
  .filters .clear{margin-left:auto;border:0;background:none;color:var(--mut);cursor:pointer;font-size:12px;text-decoration:underline}

  main{display:grid;grid-template-columns:minmax(300px,380px) 1fr;height:calc(100vh - 0px)}
  .listwrap{border-right:1px solid var(--line);overflow:auto;background:var(--panel)}
  .count{padding:8px 16px;color:var(--mut);font-size:12px;border-bottom:1px solid var(--line);
         position:sticky;top:0;background:var(--panel);z-index:1}
  .item{padding:11px 16px;border-bottom:1px solid var(--line);cursor:pointer}
  .item:hover{background:#f7fafc}
  .item.sel{background:#eef4fb;box-shadow:inset 3px 0 0 var(--accent)}
  .item .top{display:flex;justify-content:space-between;gap:8px;align-items:center;margin-bottom:3px}
  .item .forn{font-weight:600;font-size:13px}
  .item .sum{color:var(--mut);font-size:12.5px;display:-webkit-box;-webkit-line-clamp:2;
             -webkit-box-orient:vertical;overflow:hidden}

  .reader{overflow:auto;padding:0}
  .empty{padding:60px 30px;color:var(--mut);text-align:center}
  .rd{max-width:820px;margin:0 auto;padding:22px 28px 80px}
  .rd .hd{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:4px}
  .rd .hid{color:var(--mut);font-size:12px;font-family:ui-monospace,Menlo,monospace;margin-left:auto}
  .rd h2{margin:2px 0 0;font-size:21px}
  .sect{margin-top:22px}
  .sect h3{margin:0 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut)}
  .summary{font-size:16px;line-height:1.6;background:#f0f5fb;border-left:3px solid var(--accent);
           padding:14px 16px;border-radius:0 8px 8px 0}
  .kv{margin:6px 0}
  .kv b{font-weight:600}
  .quote{margin:8px 0;padding:8px 12px;background:#fafbfc;border-left:3px solid var(--line);
         border-radius:0 6px 6px 0;font-style:italic;color:#37434f;font-size:14px}
  .quotes .quote{border-left-color:var(--warn)}

  .badge{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;
         background:#eef1f5;color:#3a4756;white-space:nowrap}
  .badge.esito-no_convert{background:#fdecea;color:var(--bad)}
  .badge.esito-convert{background:#e7f5ee;color:var(--ok)}
  .badge.blk{background:#fbeee0;color:var(--warn)}
  .badge.salv-yes{background:#e7f5ee;color:var(--ok)}
  .badge.salv-maybe{background:#fbeee0;color:var(--warn)}
  .badge.salv-no{background:#f0f1f3;color:var(--mut)}
  .badge.ghost{background:transparent;border:1px solid var(--line);color:var(--mut)}

  details.tx{margin-top:24px;border:1px solid var(--line);border-radius:8px;background:#fff}
  details.tx>summary{cursor:pointer;padding:12px 14px;font-weight:600;font-size:13px;list-style:none}
  details.tx>summary::-webkit-details-marker{display:none}
  details.tx>summary::before{content:"▸ ";color:var(--mut)}
  details.tx[open]>summary::before{content:"▾ "}
  .txbody{padding:0 16px 16px;white-space:pre-wrap;font-size:13.5px;line-height:1.7;color:#39454f;
          border-top:1px solid var(--line);padding-top:12px}
  mark{background:var(--hl);padding:0 1px;border-radius:2px}

  .back{display:none}
  @media(max-width:820px){
    main{grid-template-columns:1fr}
    .reader{display:none}
    body.detail .listwrap{display:none}
    body.detail .reader{display:block}
    .back{display:inline-block;margin:14px 0 0 28px;border:0;background:none;color:var(--accent);
          cursor:pointer;font-size:14px}
  }
</style>
</head>
<body>
<header>
  <h1>Numero verde · lettore chiamate</h1>
  <p>Ogni voce è una chiamata reale arrivata da una pagina <b>papernest.it/numero-verde/</b>.
     Clicca per leggere cosa voleva la persona e perché la chiamata non è andata a buon fine.</p>
</header>

<div class="stats" id="stats"></div>

<div class="filters">
  <span class="toggle" id="esito-tog">
    <button data-esito="no_convert" class="on">Non convertite</button>
    <button data-esito="convert">Convertite</button>
    <button data-esito="all">Tutte</button>
  </span>
  <select id="f-blk"><option value="">Tutti i blocchi</option></select>
  <select id="f-exp"><option value="">Tutti i motivi</option></select>
  <select id="f-forn"><option value="">Tutti i fornitori</option></select>
  <select id="f-salv"><option value="">Recuperabilità: tutte</option></select>
  <input id="f-text" type="search" placeholder="cerca nel sommario / citazioni / transcript…">
  <button class="clear" id="clear">azzera filtri</button>
</div>

<main>
  <div class="listwrap">
    <div class="count" id="count"></div>
    <div id="list"></div>
  </div>
  <div class="reader" id="reader">
    <button class="back" id="back">← lista</button>
    <div class="empty" id="empty">Seleziona una chiamata dalla lista per leggerla.</div>
    <div class="rd" id="rd" style="display:none"></div>
  </div>
</main>

<script>
const CALLS = __DATA__;
const LBL = __LABELS__;
const BLK_ORDER = __BLK_ORDER__;

const lab = (dim, k) => (LBL[dim] && LBL[dim][k]) || k || "—";
const esc = s => (s||"").replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));

// search blob per call (incl. raw enum tokens so jargon search still works)
CALLS.forEach(c => {
  c._blob = [c.id, c.fornitore, c.quick_summary, c.primary_call_reason, c.stop_reason,
    c.breakdown_evidence, c.blocker_evidence, c.sr_detail, c.sr_problem, c.sr_evidence,
    c.transcript, c.caller_expectation, c.breakdown_stage, c.conversion_blocker, c.salvageable]
    .join(" ").toLowerCase();
});

const blkRank = b => { const i = BLK_ORDER.indexOf(b); return i < 0 ? 999 : i; };
CALLS.sort((a,b) =>
  (a.esito === "no_convert" ? 0 : 1) - (b.esito === "no_convert" ? 0 : 1)
  || blkRank(a.conversion_blocker) - blkRank(b.conversion_blocker)
  || a.id.localeCompare(b.id));

// populate dropdowns
function fill(sel, dim, keys){
  const el = document.getElementById(sel);
  keys.forEach(k => { const o = document.createElement("option");
    o.value = k; o.textContent = dim ? lab(dim,k) : k; el.appendChild(o); });
}
fill("f-blk","blk", BLK_ORDER);
fill("f-exp","exp", Object.keys(LBL.exp));
fill("f-forn","", [...new Set(CALLS.map(c=>c.fornitore))].sort());
fill("f-salv","salv", ["yes","maybe","no"]);

const F = {esito:"no_convert", blk:"", exp:"", forn:"", salv:"", q:""};

function matches(c){
  if (F.esito !== "all" && c.esito !== F.esito) return false;
  if (F.blk && c.conversion_blocker !== F.blk) return false;
  if (F.exp && c.caller_expectation !== F.exp) return false;
  if (F.forn && c.fornitore !== F.forn) return false;
  if (F.salv && c.salvageable !== F.salv) return false;
  if (F.q && !c._blob.includes(F.q)) return false;
  return true;
}

function oneLine(c){
  return c.quick_summary || c.primary_call_reason || c.breakdown_evidence || c.blocker_evidence || "(nessun sommario)";
}

function renderStats(rows){
  const tot = rows.length;
  const cnt = {};
  rows.forEach(c => { if(c.conversion_blocker) cnt[c.conversion_blocker]=(cnt[c.conversion_blocker]||0)+1; });
  const top = Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,3);
  const max = top.length ? top[0][1] : 1;
  document.getElementById("stats").innerHTML =
    `<div><span class="big">${tot}</span> chiamate in lista</div>` +
    `<div class="bars">` + top.map(([k,n]) =>
      `<div class="bar"><div class="lab"><span>${esc(lab("blk",k))}</span><span>${n} · ${tot?Math.round(100*n/tot):0}%</span></div>`+
      `<div class="track"><div class="fill" style="width:${Math.round(100*n/max)}%"></div></div></div>`).join("") +
    `</div>`;
}

let selId = null;
function renderList(){
  const rows = CALLS.filter(matches);
  renderStats(rows);
  document.getElementById("count").textContent =
    `${rows.length} chiamate${F.q?` per "${F.q}"`:""}`;
  document.getElementById("list").innerHTML = rows.map(c => `
    <div class="item ${c.id===selId?"sel":""}" data-id="${c.id}">
      <div class="top">
        <span class="forn">${esc(c.fornitore)}</span>
        <span class="badge blk">${esc(lab("blk", c.conversion_blocker))}</span>
      </div>
      <div class="sum">${esc(oneLine(c))}</div>
    </div>`).join("") || `<div class="empty">Nessuna chiamata con questi filtri.</div>`;
}

function highlight(text, quotes){
  let html = esc(text);
  (quotes||[]).filter(Boolean).forEach(q => {
    const frag = esc(q.trim()).slice(0,80);
    if (frag.length < 12) return;
    const i = html.toLowerCase().indexOf(frag.toLowerCase());
    if (i >= 0) html = html.slice(0,i) + "<mark>" + html.slice(i, i+frag.length) + "</mark>" + html.slice(i+frag.length);
  });
  return html;
}

function quoteBlock(q){ return q ? `<div class="quote">«${esc(q)}»</div>` : ""; }

function renderReader(c){
  const quotes = [c.breakdown_evidence, c.blocker_evidence, c.sr_evidence,
                  c.primary_call_reason_evidence, c.stop_reason_evidence];
  let h = `
  <div class="hd">
    <span class="forn" style="font-weight:700;font-size:15px">${esc(c.fornitore)}</span>
    <span class="badge esito-${c.esito}">${esc(lab("esito", c.esito))}</span>
    <span class="badge blk">${esc(lab("blk", c.conversion_blocker))}</span>
    <span class="badge salv-${c.salvageable}">${esc(lab("salv", c.salvageable))}</span>
    <span class="badge ghost">${esc(lab("conf", c.confidence))}</span>
    <span class="hid">${esc(c.id)}</span>
  </div>`;

  if (c.quick_summary)
    h += `<div class="sect"><h3>Sommario</h3><div class="summary">${esc(c.quick_summary)}</div></div>`;
  else
    h += `<div class="sect"><div class="summary" style="background:#f6f7f8;border-color:var(--line);color:var(--mut)">Sommario non disponibile per questa chiamata — sotto trovi citazioni e transcript.</div></div>`;

  h += `<div class="sect"><h3>Cosa voleva</h3>`;
  h += `<div class="kv"><b>Motivo:</b> ${esc(lab("exp", c.caller_expectation))}</div>`;
  h += `<div class="kv"><b>Credeva di chiamare il fornitore:</b> ${c.thought_calling_supplier ? "Sì" : "No"}</div>`;
  if (c.primary_call_reason) h += `<div class="kv">${esc(c.primary_call_reason)}</div>`;
  h += quoteBlock(c.primary_call_reason_evidence) + `</div>`;

  h += `<div class="sect"><h3>Perché si è fermata</h3>`;
  h += `<div class="kv"><b>Punto di rottura:</b> ${esc(lab("stage", c.breakdown_stage))}</div>`;
  if (c.stop_reason) h += `<div class="kv">${esc(c.stop_reason)}</div>`;
  h += quoteBlock(c.stop_reason_evidence);
  if (c.breakdown_evidence) h += quoteBlock(c.breakdown_evidence);
  h += `<div class="kv"><b>Blocco alla conversione:</b> ${esc(lab("blk", c.conversion_blocker))}</div>`;
  h += quoteBlock(c.blocker_evidence) + `</div>`;

  if (c.sr_type){
    h += `<div class="sect"><h3>Richiesta verso il fornitore</h3>`;
    h += `<div class="kv"><b>Tipo:</b> ${esc(lab("sr", c.sr_type))}</div>`;
    if (c.sr_detail) h += `<div class="kv">${esc(c.sr_detail)}</div>`;
    if (c.sr_problem) h += `<div class="kv"><b>Problema:</b> ${esc(c.sr_problem)}</div>`;
    h += quoteBlock(c.sr_evidence) + `</div>`;
  }

  const realQuotes = quotes.filter(Boolean);
  if (realQuotes.length){
    h += `<div class="sect quotes"><h3>Citazioni chiave</h3>` +
         realQuotes.map(q=>`<div class="quote">«${esc(q)}»</div>`).join("") + `</div>`;
  }

  h += `<details class="tx"><summary>Transcript completo della chiamata</summary>` +
       `<div class="txbody">${highlight(c.transcript || "(transcript non disponibile)", quotes)}</div></details>`;

  const rd = document.getElementById("rd");
  rd.innerHTML = h; rd.style.display = "block";
  document.getElementById("empty").style.display = "none";
  document.body.classList.add("detail");
  document.getElementById("reader").scrollTop = 0;
}

// events
document.getElementById("list").addEventListener("click", e=>{
  const it = e.target.closest(".item"); if(!it) return;
  selId = it.dataset.id;
  document.querySelectorAll(".item.sel").forEach(x=>x.classList.remove("sel"));
  it.classList.add("sel");
  renderReader(CALLS.find(c=>c.id===selId));
});
document.getElementById("back").onclick = ()=>document.body.classList.remove("detail");
document.getElementById("esito-tog").addEventListener("click", e=>{
  if(!e.target.dataset.esito) return;
  F.esito = e.target.dataset.esito;
  document.querySelectorAll("#esito-tog button").forEach(b=>b.classList.toggle("on", b===e.target));
  renderList();
});
document.getElementById("f-blk").onchange = e=>{F.blk=e.target.value;renderList();};
document.getElementById("f-exp").onchange = e=>{F.exp=e.target.value;renderList();};
document.getElementById("f-forn").onchange = e=>{F.forn=e.target.value;renderList();};
document.getElementById("f-salv").onchange = e=>{F.salv=e.target.value;renderList();};
document.getElementById("f-text").addEventListener("input", e=>{F.q=e.target.value.toLowerCase().trim();renderList();});
document.getElementById("clear").onclick = ()=>{
  F.blk=F.exp=F.forn=F.salv=F.q=""; F.esito="no_convert";
  ["f-blk","f-exp","f-forn","f-salv","f-text"].forEach(i=>document.getElementById(i).value="");
  document.querySelectorAll("#esito-tog button").forEach(b=>b.classList.toggle("on", b.dataset.esito==="no_convert"));
  renderList();
};

renderList();
</script>
</body>
</html>
"""


def main() -> None:
    calls = build_calls()
    order = blocker_order(calls)
    html = (HTML
            .replace("__DATA__", json.dumps(calls, ensure_ascii=False))
            .replace("__LABELS__", json.dumps(LABELS, ensure_ascii=False))
            .replace("__BLK_ORDER__", json.dumps(order, ensure_ascii=False)))
    OUT.write_text(html, encoding="utf-8")
    nc = sum(1 for c in calls if c["esito"] == "no_convert")
    cv = sum(1 for c in calls if c["esito"] == "convert")
    wb = sum(1 for c in calls if c.get("quick_summary"))
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)} — {len(calls)} calls "
          f"({nc} no_convert / {cv} convert) · {wb} con sommario · {OUT.stat().st_size//1024} KB")


if __name__ == "__main__":
    main()
