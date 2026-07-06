#!/usr/bin/env python3
"""Build interactive HTML for single-commodity MLIBERO offers (luce or gas).

Usage: python3 build_single_html.py [E|G]

E = luce mercato libero → stima usa (PUN + F1) × 2200 kWh + CCV
G = gas mercato libero  → stima usa (PSV + €/Smc) × 700 Smc + CCV
"""
import xml.etree.ElementTree as ET
import json
import sys
import re
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).parent
NS = "{http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01}"

TIPO_OFFERTA = {"01": "Fisso", "02": "Variabile", "03": "PLACET fisso", "04": "PLACET variabile"}
TIPO_CLIENTE = {"01": "Domestico", "02": "Altri usi", "03": "Condominio"}
DOMESTICO = {"01": "Residente", "02": "Non residente", "03": "Tutti"}

CONFIG = {
    "E": {
        "xml": "PO_Offerte_E_MLIBERO_20260504.xml",
        "out": "PO_Offerte_E_MLIBERO_20260504.html",
        "title": "Offerte LUCE Mercato Libero — snapshot 2026-05-04",
        "label": "luce",
        "unit_var": "03",   # €/kWh
        "consumo_default": 2200,
        "consumo_label": "kWh/anno",
        "indice_default": 0.115,
        "indice_label": "PUN",
        "indice_um": "€/kWh",
        "unit_price": "€/kWh",
    },
    "G": {
        "xml": "PO_Offerte_G_MLIBERO_20260504.xml",
        "out": "PO_Offerte_G_MLIBERO_20260504.html",
        "title": "Offerte GAS Mercato Libero — snapshot 2026-05-04",
        "label": "gas",
        "unit_var": "04",   # €/Smc
        "consumo_default": 700,
        "consumo_label": "Smc/anno",
        "indice_default": 0.32,
        "indice_label": "PSV",
        "indice_um": "€/Smc",
        "unit_price": "€/Smc",
    },
}

def t(el, tag):
    if el is None: return ""
    f = el.find(f"{NS}{tag}")
    return (f.text or "").strip() if f is not None and f.text else ""

def brand_from_url(url):
    if not url: return ""
    if not url.startswith("http"): url = "http://" + url
    try:
        host = urlparse(url).hostname or ""
        host = re.sub(r"^www\.", "", host)
        return host.split(".")[0] if host else ""
    except Exception:
        return ""

def extract_prices(el, unit_var):
    out = {"ccv": None, "f1": None, "f2": None, "f3": None, "mono": None}
    for ci in el.findall(f"{NS}ComponenteImpresa"):
        for ip in ci.findall(f"{NS}IntervalloPrezzi"):
            try:
                p = float(t(ip, "PREZZO"))
            except (TypeError, ValueError):
                continue
            um = t(ip, "UNITA_MISURA")
            fascia = t(ip, "FASCIA_COMPONENTE")
            if um == "01":
                out["ccv"] = p
            elif um == unit_var:
                if fascia == "01": out["f1"] = p
                elif fascia == "02": out["f2"] = p
                elif fascia == "03": out["f3"] = p
                elif not fascia: out["mono"] = p
    return out

def parse(xml_path, unit_var):
    print(f"Streaming {xml_path.name}...")
    offers = []
    ctx = ET.iterparse(xml_path, events=("end",))
    for ev, el in ctx:
        if el.tag != f"{NS}offerta":
            continue
        ident = el.find(f"{NS}IdentificativiOfferta")
        det = el.find(f"{NS}DettaglioOfferta")
        ref = el.find(f"{NS}RiferimentiPrezzoEnergia")
        val = el.find(f"{NS}ValiditaOfferta")
        contatti = det.find(f"{NS}Contatti") if det is not None else None
        url_sito = t(contatti, "URL_SITO_VENDITORE")
        piva = t(ident, "PIVA_UTENTE")
        prices = extract_prices(el, unit_var)
        offers.append({
            "piva": piva,
            "brand": brand_from_url(url_sito) or piva,
            "cod": t(ident, "COD_OFFERTA"),
            "nome": t(det, "NOME_OFFERTA"),
            "tipo_offerta_code": t(det, "TIPO_OFFERTA"),
            "tipo_offerta": TIPO_OFFERTA.get(t(det, "TIPO_OFFERTA"), t(det, "TIPO_OFFERTA")),
            "tipo_cliente": TIPO_CLIENTE.get(t(det, "TIPO_CLIENTE"), ""),
            "domestico": DOMESTICO.get(t(det, "DOMESTICO_RESIDENTE"), ""),
            "durata": int(t(det, "DURATA") or 0),
            "idx_prezzo": t(ref, "IDX_PREZZO_ENERGIA"),
            "data_inizio": t(val, "DATA_INIZIO"),
            "data_fine": t(val, "DATA_FINE"),
            "telefono": t(contatti, "TELEFONO"),
            "url_offerta": t(contatti, "URL_OFFERTA"),
            "url_sito": url_sito,
            "descrizione": t(det, "DESCRIZIONE"),
            "f1": prices["f1"],
            "f2": prices["f2"],
            "f3": prices["f3"],
            "mono": prices["mono"],
            "ccv": prices["ccv"],
        })
        el.clear()
    print(f"  parsed {len(offers)} offerte")
    return offers

def build_html(offers, cfg):
    data_json = json.dumps(offers, ensure_ascii=False)
    label = cfg["label"]
    indice_label = cfg["indice_label"]
    indice_um = cfg["indice_um"]
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<title>{cfg['title']} ({len(offers)} offerte)</title>
<style>
  :root {{ --bg:#fafafa; --fg:#111; --muted:#666; --border:#ddd; --accent:#0066cc; --row-hover:#f0f7ff; --fisso:#e3f2fd; --variabile:#fff3e0; --placet:#f3e5f5; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; background:var(--bg); color:var(--fg); margin:0; padding:20px; font-size:13px; }}
  h1 {{ margin:0 0 6px; font-size:22px; }}
  .meta {{ color:var(--muted); margin-bottom:14px; font-size:12px; }}
  .config {{ background:#fffae6; border:1px solid #ffd54f; border-radius:6px; padding:12px 14px; margin-bottom:14px; display:flex; gap:18px; flex-wrap:wrap; align-items:center; }}
  .config label {{ font-size:12px; }}
  .config input {{ padding:5px 8px; border:1px solid var(--border); border-radius:4px; font-size:12px; }}
  .toolbar {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; }}
  .toolbar input, .toolbar select, .toolbar button {{ padding:7px 10px; border:1px solid var(--border); border-radius:6px; font-size:13px; background:white; cursor:pointer; }}
  .toolbar input[type=search] {{ flex:1; min-width:240px; cursor:text; }}
  .stats {{ background:white; border:1px solid var(--border); border-radius:6px; padding:10px 14px; margin-bottom:14px; display:flex; gap:22px; flex-wrap:wrap; }}
  .stats div strong {{ font-size:18px; display:block; color:var(--accent); }}
  .table-wrap {{ overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; background:white; border:1px solid var(--border); border-radius:6px; font-size:12px; }}
  th, td {{ padding:8px 10px; text-align:left; border-bottom:1px solid var(--border); vertical-align:top; }}
  th {{ background:#f5f5f5; cursor:pointer; user-select:none; position:sticky; top:0; font-weight:600; white-space:nowrap; font-size:11px; }}
  th:hover {{ background:#e8e8e8; }}
  th.sorted-asc::after {{ content:" \\25B2"; color:var(--accent); }}
  th.sorted-desc::after {{ content:" \\25BC"; color:var(--accent); }}
  tr:hover td {{ background:var(--row-hover); }}
  .badge {{ display:inline-block; padding:2px 7px; border-radius:10px; font-size:11px; font-weight:600; }}
  .badge.fisso {{ background:var(--fisso); color:#0d47a1; }}
  .badge.variabile {{ background:var(--variabile); color:#bf360c; }}
  .badge.placet {{ background:var(--placet); color:#4a148c; }}
  td.nome {{ font-weight:600; max-width:300px; }}
  td.cod {{ font-family:monospace; font-size:10px; color:var(--muted); }}
  td.num {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
  td.stima-tot {{ background:#d4edda; font-weight:700; color:#155724; font-size:13px; }}
  th[data-key=stima_mensile] {{ background:#28a745; color:white; }}
  a {{ color:var(--accent); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
  .desc-toggle {{ font-size:11px; color:var(--accent); cursor:pointer; margin-top:4px; }}
  .desc {{ display:none; margin-top:6px; padding:8px; background:#f9f9f9; border-left:3px solid var(--accent); font-size:11px; line-height:1.5; }}
  tr.expanded .desc {{ display:block; }}
  .null {{ color:#bbb; }}
  .pagination {{ display:flex; gap:8px; align-items:center; padding:14px 0; flex-wrap:wrap; }}
  .pagination button {{ padding:6px 12px; border:1px solid var(--border); border-radius:4px; background:white; cursor:pointer; font-size:12px; }}
  .pagination button:disabled {{ opacity:0.4; cursor:not-allowed; }}
</style>
</head>
<body>
<h1>{cfg['title']}</h1>
<div class="meta">
  Fonte: <code>{cfg['xml']}</code> · <strong>{len(offers)} offerte</strong>. ⚠ Stima = solo materia energia (€ unit × consumo + CCV). Esclusi oneri sistema, dispacciamento, accise, IVA. Per Variabili: F1/Mono = spread CVAR{label[0].upper()} su {indice_label}. Per Fissi: F1/Mono = prezzo bloccato.
</div>

<div class="config">
  <strong>📐 Parametri stima</strong>
  <label>Consumo: <input type="number" id="consumo" value="{cfg['consumo_default']}" step="50" style="width:90px"> {cfg['consumo_label']}</label>
  <label>{indice_label}: <input type="number" id="indice" value="{cfg['indice_default']}" step="0.001" style="width:90px"> {indice_um}</label>
  <span style="color:#666;font-size:11px">(modifica → ricalcolo automatico)</span>
</div>

<div class="stats" id="stats"></div>

<div class="toolbar">
  <input type="search" id="search" placeholder="Cerca nome, brand, codice...">
  <select id="filter-tipo">
    <option value="">Tutti i tipi</option>
    <option>Fisso</option><option>Variabile</option><option>PLACET fisso</option><option>PLACET variabile</option>
  </select>
  <select id="filter-cliente">
    <option value="">Tutti clienti</option>
    <option>Domestico</option><option>Altri usi</option><option>Condominio</option>
  </select>
  <select id="filter-durata"><option value="">Tutte durate</option></select>
  <button onclick="sortBy('stima_mensile')">💰 Sort by stima mensile</button>
  <button onclick="sortBy('f1')">Sort by F1/Mono</button>
</div>

<div class="table-wrap">
<table id="tbl">
<thead><tr>
  <th data-key="brand">Brand</th>
  <th data-key="nome">Nome offerta</th>
  <th data-key="tipo_offerta">Tipo</th>
  <th data-key="durata" class="num">Mesi</th>
  <th data-key="tipo_cliente">Cliente</th>
  <th data-key="f1" class="num">F1<br>({cfg['unit_price']})</th>
  <th data-key="f2" class="num">F2<br>({cfg['unit_price']})</th>
  <th data-key="f3" class="num">F3<br>({cfg['unit_price']})</th>
  <th data-key="mono" class="num">Mono<br>({cfg['unit_price']})</th>
  <th data-key="ccv" class="num">CCV<br>(€/anno)</th>
  <th data-key="stima_annuale" class="num">Stima<br>(€/anno)</th>
  <th data-key="stima_mensile" class="num">TOT mese<br>(€)</th>
  <th data-key="data_fine">Validità fine</th>
  <th>Link</th>
</tr></thead>
<tbody></tbody>
</table>
</div>

<div class="pagination">
  <button id="prev">← Prev</button>
  <span id="pageinfo"></span>
  <button id="next">Next →</button>
  <label>Per page: <select id="pagesize"><option>50</option><option selected>100</option><option>250</option><option>500</option><option>9999</option></select></label>
</div>

<script>
const DATA = {data_json};
let sortKey = "stima_mensile", sortDir = 1, filtered = [...DATA], page = 1, pageSize = 100;

function recompute() {{
  const consumo = parseFloat(document.getElementById("consumo").value) || 0;
  const indice = parseFloat(document.getElementById("indice").value) || 0;
  DATA.forEach(o => {{
    const isVar = o.tipo_offerta_code === "02" || o.tipo_offerta_code === "04";
    const unit = (o.f1 != null) ? o.f1 : o.mono;
    if (unit == null) {{ o.stima_annuale = null; o.stima_mensile = null; return; }}
    const eff = isVar ? (indice + unit) : unit;
    o.stima_annuale = eff * consumo + (o.ccv || 0);
    o.stima_mensile = o.stima_annuale / 12;
  }});
}}

function tipoBadge(t) {{
  const cls = t.startsWith("PLACET") ? "placet" : (t === "Fisso" ? "fisso" : "variabile");
  return `<span class="badge ${{cls}}">${{t}}</span>`;
}}
function fmt(n, d=4) {{
  if (n === null || n === undefined) return '<span class="null">—</span>';
  return Number(n).toFixed(d);
}}
function escapeHtml(s) {{
  return String(s||"").replace(/[&<>"']/g, m => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[m]));
}}
function toggleDesc(el) {{
  const tr = el.closest("tr");
  tr.classList.toggle("expanded");
  el.textContent = tr.classList.contains("expanded") ? "▾ dettagli" : "▸ dettagli";
}}
function sortBy(k) {{
  if (sortKey === k) sortDir = -sortDir; else {{ sortKey = k; sortDir = 1; }}
  applySort();
}}

function render() {{
  const start = (page-1)*pageSize, slice = filtered.slice(start, start+pageSize);
  const tbody = document.querySelector("#tbl tbody");
  tbody.innerHTML = slice.map(o => `
    <tr>
      <td>${{escapeHtml(o.brand)}}</td>
      <td class="nome">
        ${{escapeHtml(o.nome)}}
        <div class="desc-toggle" onclick="toggleDesc(this)">▸ dettagli</div>
        <div class="desc">
          <strong>PIVA:</strong> ${{o.piva}}<br>
          <strong>Cod offerta:</strong> <code>${{o.cod}}</code><br>
          <strong>Idx prezzo:</strong> ${{o.idx_prezzo||'—'}}<br>
          <strong>Tel:</strong> ${{o.telefono}}<br>
          <strong>Validità:</strong> ${{o.data_inizio}} → ${{o.data_fine}}<br><br>
          <strong>Descrizione:</strong> ${{escapeHtml(o.descrizione)}}
        </div>
      </td>
      <td>${{tipoBadge(o.tipo_offerta)}}</td>
      <td class="num">${{o.durata||''}}</td>
      <td>${{o.tipo_cliente}}${{o.domestico?'<br><small>'+o.domestico+'</small>':''}}</td>
      <td class="num">${{fmt(o.f1)}}</td>
      <td class="num">${{fmt(o.f2)}}</td>
      <td class="num">${{fmt(o.f3)}}</td>
      <td class="num">${{fmt(o.mono)}}</td>
      <td class="num">${{fmt(o.ccv,2)}}</td>
      <td class="num">${{fmt(o.stima_annuale,2)}}</td>
      <td class="num stima-tot">${{fmt(o.stima_mensile,2)}}</td>
      <td>${{o.data_fine}}</td>
      <td>${{o.url_offerta?`<a href="${{o.url_offerta}}" target="_blank" rel="noopener">↗</a>`:''}}</td>
    </tr>
  `).join("");
  document.querySelectorAll("th[data-key]").forEach(th => {{
    th.classList.remove("sorted-asc","sorted-desc");
    if (th.dataset.key === sortKey) th.classList.add(sortDir>0?"sorted-asc":"sorted-desc");
  }});
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  document.getElementById("pageinfo").textContent = `Pagina ${{page}}/${{totalPages}} · ${{filtered.length}} risultati`;
  document.getElementById("prev").disabled = page <= 1;
  document.getElementById("next").disabled = page >= totalPages;
  renderStats();
}}

function renderStats() {{
  const byTipo = {{}};
  filtered.forEach(o => byTipo[o.tipo_offerta]=(byTipo[o.tipo_offerta]||0)+1);
  const stime = filtered.map(o=>o.stima_mensile).filter(v=>v!=null);
  const minS = stime.length?Math.min(...stime).toFixed(2):"—";
  const avgS = stime.length?(stime.reduce((a,b)=>a+b,0)/stime.length).toFixed(2):"—";
  const maxS = stime.length?Math.max(...stime).toFixed(2):"—";
  document.getElementById("stats").innerHTML = `
    <div><strong>${{filtered.length}}</strong>offerte</div>
    ${{Object.entries(byTipo).map(([k,v])=>`<div><strong>${{v}}</strong>${{k}}</div>`).join("")}}
    <div><strong>€${{minS}}</strong>min mese</div>
    <div><strong>€${{avgS}}</strong>media mese</div>
    <div><strong>€${{maxS}}</strong>max mese</div>
  `;
}}

function applyFilters() {{
  const q = document.getElementById("search").value.toLowerCase();
  const ft = document.getElementById("filter-tipo").value;
  const fc = document.getElementById("filter-cliente").value;
  const fd = document.getElementById("filter-durata").value;
  filtered = DATA.filter(o => {{
    if (ft && o.tipo_offerta !== ft) return false;
    if (fc && o.tipo_cliente !== fc) return false;
    if (fd && String(o.durata) !== fd) return false;
    if (!q) return true;
    return [o.brand,o.nome,o.cod,o.piva].some(v => String(v).toLowerCase().includes(q));
  }});
  page = 1;
  applySort();
}}

function applySort() {{
  filtered.sort((a,b) => {{
    let av=a[sortKey], bv=b[sortKey];
    if (av==null && bv==null) return 0;
    if (av==null) return 1;
    if (bv==null) return -1;
    if (typeof av === "number") return (av-bv)*sortDir;
    return String(av).localeCompare(String(bv))*sortDir;
  }});
  render();
}}

document.querySelectorAll("th[data-key]").forEach(th => {{
  th.addEventListener("click", () => sortBy(th.dataset.key));
}});
document.getElementById("search").addEventListener("input", applyFilters);
document.getElementById("filter-tipo").addEventListener("change", applyFilters);
document.getElementById("filter-cliente").addEventListener("change", applyFilters);
document.getElementById("filter-durata").addEventListener("change", applyFilters);
["consumo","indice"].forEach(id => {{
  document.getElementById(id).addEventListener("input", () => {{ recompute(); applySort(); }});
}});
document.getElementById("prev").addEventListener("click", () => {{ if (page>1) {{ page--; render(); }} }});
document.getElementById("next").addEventListener("click", () => {{ page++; render(); }});
document.getElementById("pagesize").addEventListener("change", e => {{ pageSize = parseInt(e.target.value); page = 1; render(); }});

const durSel = document.getElementById("filter-durata");
[...new Set(DATA.map(o=>o.durata))].filter(d=>d).sort((a,b)=>a-b).forEach(d => {{
  const opt = document.createElement("option"); opt.value=d; opt.textContent=`${{d}} mesi`; durSel.appendChild(opt);
}});

recompute();
applySort();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "E"
    if kind not in CONFIG:
        print(f"Usage: {sys.argv[0]} [E|G]"); sys.exit(1)
    cfg = CONFIG[kind]
    offers = parse(BASE / cfg["xml"], cfg["unit_var"])
    out = BASE / cfg["out"]
    out.write_text(build_html(offers, cfg), encoding="utf-8")
    matched = sum(1 for o in offers if o["f1"] is not None or o["mono"] is not None)
    print(f"OK · {len(offers)} offerte · prezzi: {matched} · → {out}")
