#!/usr/bin/env python3
"""Parse PO_Offerte_D_MLIBERO XML + enrich with prices from E_MLIBERO + G_MLIBERO.

Builds interactive sortable HTML showing dual offers with:
- Spread/F1 (luce variable component €/kWh)
- CCV luce (€/anno fixed component)
- Spread gas (variable component €/Smc)
- CCV gas (€/anno fixed component)
"""
import xml.etree.ElementTree as ET
import json
from pathlib import Path

BASE = Path(__file__).parent
XML_D = BASE / "PO_Offerte_D_MLIBERO_20260504.xml"
XML_E = BASE / "PO_Offerte_E_MLIBERO_20260504.xml"
XML_G = BASE / "PO_Offerte_G_MLIBERO_20260504.xml"
OUT = BASE / "PO_Offerte_D_MLIBERO_20260504.html"

NS = "{http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01}"

TIPO_OFFERTA = {"01": "Fisso", "02": "Variabile", "03": "PLACET fisso", "04": "PLACET variabile"}
TIPO_CLIENTE = {"01": "Domestico", "02": "Altri usi", "03": "Condominio"}
DOMESTICO = {"01": "Residente", "02": "Non residente", "03": "Tutti"}
UM = {"01": "€/anno", "02": "€/mese", "03": "€/kWh", "04": "€/Smc", "05": "%", "06": "€"}
PIVA_TO_BRAND = {
    "03386091205": "Accendi Luce e Gas (Coop)",
}

def t(el, tag):
    if el is None: return ""
    f = el.find(f"{NS}{tag}")
    return (f.text or "").strip() if f is not None and f.text else ""

def parse_dual():
    """Parse D file → list of dual offers."""
    tree = ET.parse(XML_D)
    offers = []
    for o in tree.getroot().findall(f"{NS}offerta"):
        ident = o.find(f"{NS}IdentificativiOfferta")
        det = o.find(f"{NS}DettaglioOfferta")
        ref = o.find(f"{NS}RiferimentiPrezzoEnergia")
        val = o.find(f"{NS}ValiditaOfferta")
        dual = o.find(f"{NS}OffertaDual")
        contatti = det.find(f"{NS}Contatti") if det is not None else None
        piva = t(ident, "PIVA_UTENTE")
        offers.append({
            "piva": piva,
            "brand": PIVA_TO_BRAND.get(piva, f"PIVA {piva}"),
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
            "ee": t(dual, "OFFERTE_CONGIUNTE_EE"),
            "gas": t(dual, "OFFERTE_CONGIUNTE_GAS"),
            "telefono": t(contatti, "TELEFONO"),
            "url_offerta": t(contatti, "URL_OFFERTA"),
            "descrizione": t(det, "DESCRIZIONE"),
            "garanzie": t(det, "GARANZIE"),
        })
    return offers

def extract_prices(offerta_el, variable_um):
    """Extract prices unit-based (more robust than MACROAREA-based):
    - ccv: any ComponenteImpresa with UNITA_MISURA=01 (€/anno fixed)
    - f1/f2/f3/mono: any ComponenteImpresa with UNITA_MISURA = variable_um (03=€/kWh, 04=€/Smc)
    """
    out = {"ccv": None, "f1": None, "f2": None, "f3": None, "mono": None,
           "ccv_name": None, "var_name": None, "macroarea_var": None}
    for ci in offerta_el.findall(f"{NS}ComponenteImpresa"):
        macro = t(ci, "MACROAREA")
        nome = t(ci, "NOME")
        for ip in ci.findall(f"{NS}IntervalloPrezzi"):
            prezzo = t(ip, "PREZZO")
            um = t(ip, "UNITA_MISURA")
            fascia = t(ip, "FASCIA_COMPONENTE")
            try:
                p = float(prezzo)
            except (TypeError, ValueError):
                continue
            if um == "01":
                out["ccv"] = p
                out["ccv_name"] = nome
            elif um == variable_um:
                out["var_name"] = nome
                out["macroarea_var"] = macro
                if fascia == "01": out["f1"] = p
                elif fascia == "02": out["f2"] = p
                elif fascia == "03": out["f3"] = p
                elif not fascia: out["mono"] = p
    return out

def build_price_index(xml_path, target_codes, variable_um):
    """Stream-parse to extract prices for codes in target_codes only."""
    print(f"Indexing {xml_path.name} ({len(target_codes)} target codes)...")
    idx = {}
    ctx = ET.iterparse(xml_path, events=("end",))
    for event, elem in ctx:
        if elem.tag == f"{NS}offerta":
            cod = ""
            ident = elem.find(f"{NS}IdentificativiOfferta")
            if ident is not None:
                cod = t(ident, "COD_OFFERTA")
            if cod in target_codes:
                idx[cod] = extract_prices(elem, variable_um)
            elem.clear()
    print(f"  found {len(idx)}/{len(target_codes)} offerings")
    return idx

def build_html(offers):
    data_json = json.dumps(offers, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<title>Offerte Dual MLIBERO — 2026-05-04 ({len(offers)} offerte)</title>
<style>
  :root {{ --bg:#fafafa; --fg:#111; --muted:#666; --border:#ddd; --accent:#0066cc; --row-hover:#f0f7ff; --fisso:#e3f2fd; --variabile:#fff3e0; --placet:#f3e5f5; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; background:var(--bg); color:var(--fg); margin:0; padding:20px; font-size:13px; }}
  h1 {{ margin:0 0 6px; font-size:22px; }}
  .meta {{ color:var(--muted); margin-bottom:14px; font-size:12px; }}
  .toolbar {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; }}
  .toolbar input, .toolbar select {{ padding:7px 10px; border:1px solid var(--border); border-radius:6px; font-size:13px; background:white; }}
  .toolbar input[type=search] {{ flex:1; min-width:240px; }}
  .stats {{ background:white; border:1px solid var(--border); border-radius:6px; padding:10px 14px; margin-bottom:14px; display:flex; gap:22px; flex-wrap:wrap; }}
  .stat strong {{ font-size:18px; display:block; color:var(--accent); }}
  table {{ width:100%; border-collapse:collapse; background:white; border:1px solid var(--border); border-radius:6px; overflow:hidden; font-size:12px; }}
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
  td.luce {{ background:#fafdff; }}
  td.gas {{ background:#fffbf0; }}
  td.stima {{ background:#f0fff4; }}
  td.stima-tot {{ background:#d4edda; font-weight:700; color:#155724; font-size:13px; }}
  th.luce {{ background:#e3f2fd; color:#0d47a1; }}
  th.gas {{ background:#fff3e0; color:#bf360c; }}
  th.stima {{ background:#d4edda; color:#155724; }}
  th.stima-tot {{ background:#28a745; color:white; }}
  a {{ color:var(--accent); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
  .desc-toggle {{ font-size:11px; color:var(--accent); cursor:pointer; margin-top:4px; }}
  .desc {{ display:none; margin-top:6px; padding:8px; background:#f9f9f9; border-left:3px solid var(--accent); font-size:11px; line-height:1.5; }}
  tr.expanded .desc {{ display:block; }}
  .null {{ color:#bbb; }}
</style>
</head>
<body>
<h1>Offerte Dual Mercato Libero — snapshot 2026-05-04</h1>
<div class="meta">
  Fonte: <code>PO_Offerte_D_MLIBERO_20260504.xml</code> + prezzi da <code>E_MLIBERO</code> + <code>G_MLIBERO</code>.
  <strong>{len(offers)} offerte dual</strong>. ⚠ Stima = solo materia energia (€/kWh × consumo + CCV). Esclusi oneri sistema, dispacciamento, accise, IVA. Per Variabili: F1 = spread CVARE/CVARG su PUN/PSV. Per Fissi: F1 = prezzo bloccato.
</div>

<div class="config" id="config" style="background:#fffae6;border:1px solid #ffd54f;border-radius:6px;padding:12px 14px;margin-bottom:14px;display:flex;gap:18px;flex-wrap:wrap;align-items:center;">
  <strong>📐 Parametri stima</strong>
  <label>Consumo luce: <input type="number" id="kwh" value="2200" step="100" style="width:80px"> kWh/anno</label>
  <label>Consumo gas: <input type="number" id="smc" value="700" step="50" style="width:80px"> Smc/anno</label>
  <label>PUN: <input type="number" id="pun" value="0.115" step="0.001" style="width:80px"> €/kWh</label>
  <label>PSV: <input type="number" id="psv" value="0.32" step="0.001" style="width:80px"> €/Smc</label>
  <span style="color:#666;font-size:11px">(modifica → ricalcolo automatico)</span>
</div>

<div class="stats" id="stats"></div>

<div class="toolbar">
  <input type="search" id="search" placeholder="Cerca nome, brand, codice...">
  <select id="filter-tipo">
    <option value="">Tutti i tipi</option>
    <option>Fisso</option><option>Variabile</option><option>PLACET fisso</option><option>PLACET variabile</option>
  </select>
  <select id="filter-durata"><option value="">Tutte le durate</option></select>
  <button onclick="sortBy('stima_mensile')">💰 Sort by stima mensile</button>
  <button onclick="sortBy('luce_f1')">⚡ Sort by Luce F1</button>
  <button onclick="sortBy('gas_mono')">🔥 Sort by Gas €/Smc</button>
</div>

<table id="tbl">
<thead><tr>
  <th data-key="brand">Brand</th>
  <th data-key="nome">Nome offerta</th>
  <th data-key="tipo_offerta">Tipo</th>
  <th data-key="durata" class="num">Mesi</th>
  <th data-key="luce_f1" class="luce num">Luce F1<br>(€/kWh)</th>
  <th data-key="luce_f2" class="luce num">Luce F2<br>(€/kWh)</th>
  <th data-key="luce_f3" class="luce num">Luce F3<br>(€/kWh)</th>
  <th data-key="luce_mono" class="luce num">Luce Mono<br>(€/kWh)</th>
  <th data-key="luce_ccv" class="luce num">CCV luce<br>(€/anno)</th>
  <th data-key="gas_mono" class="gas num">Gas<br>(€/Smc)</th>
  <th data-key="gas_ccv" class="gas num">CCV gas<br>(€/anno)</th>
  <th data-key="stima_luce" class="stima num" style="background:#d4edda;color:#155724">Stima luce<br>(€/anno)</th>
  <th data-key="stima_gas" class="stima num" style="background:#d4edda;color:#155724">Stima gas<br>(€/anno)</th>
  <th data-key="stima_annuale" class="stima num" style="background:#d4edda;color:#155724">TOT anno<br>(€)</th>
  <th data-key="stima_mensile" class="stima-tot num" style="background:#28a745;color:white">TOT mese<br>(€)</th>
  <th data-key="data_fine">Validità fine</th>
  <th>Link</th>
</tr></thead>
<tbody></tbody>
</table>

<script>
const DATA = {data_json};
let sortKey = "stima_mensile", sortDir = 1, filtered = [...DATA];

function recompute() {{
  const kwh = parseFloat(document.getElementById("kwh").value) || 0;
  const smc = parseFloat(document.getElementById("smc").value) || 0;
  const pun = parseFloat(document.getElementById("pun").value) || 0;
  const psv = parseFloat(document.getElementById("psv").value) || 0;
  DATA.forEach(o => {{
    const isVarLuce = o.tipo_offerta_code === "02" || o.tipo_offerta_code === "04";
    const isVarGas  = isVarLuce;
    const luceUnit = (o.luce_f1 != null) ? o.luce_f1 : o.luce_mono;
    const gasUnit  = (o.gas_mono != null) ? o.gas_mono : o.gas_f1;
    let stimaLuce = null, stimaGas = null;
    if (luceUnit != null) {{
      const effLuce = isVarLuce ? (pun + luceUnit) : luceUnit;
      stimaLuce = effLuce * kwh + (o.luce_ccv || 0);
    }}
    if (gasUnit != null) {{
      const effGas = isVarGas ? (psv + gasUnit) : gasUnit;
      stimaGas = effGas * smc + (o.gas_ccv || 0);
    }}
    o.stima_luce = stimaLuce;
    o.stima_gas = stimaGas;
    o.stima_annuale = (stimaLuce!=null && stimaGas!=null) ? stimaLuce+stimaGas : (stimaLuce ?? stimaGas);
    o.stima_mensile = (o.stima_annuale != null) ? o.stima_annuale/12 : null;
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
  const tbody = document.querySelector("#tbl tbody");
  tbody.innerHTML = filtered.map(o => `
    <tr>
      <td>${{escapeHtml(o.brand)}}</td>
      <td class="nome">
        ${{escapeHtml(o.nome)}}
        <div class="desc-toggle" onclick="toggleDesc(this)">▸ dettagli</div>
        <div class="desc">
          <strong>Cliente:</strong> ${{o.tipo_cliente}}${{o.domestico?' · '+o.domestico:''}}<br>
          <strong>Cod dual:</strong> <code>${{o.cod}}</code><br>
          <strong>Cod EE:</strong> <code>${{o.ee||'—'}}</code><br>
          <strong>Cod GAS:</strong> <code>${{o.gas||'—'}}</code><br>
          <strong>Idx prezzo:</strong> ${{o.idx_prezzo||'—'}}<br>
          <strong>Tel:</strong> ${{o.telefono}}<br>
          <strong>Validità:</strong> ${{o.data_inizio}} → ${{o.data_fine}}<br><br>
          <strong>Descrizione:</strong> ${{escapeHtml(o.descrizione)}}<br><br>
          <strong>Garanzie:</strong> ${{escapeHtml(o.garanzie)}}
        </div>
      </td>
      <td>${{tipoBadge(o.tipo_offerta)}}</td>
      <td class="num">${{o.durata||''}}</td>
      <td class="luce num">${{fmt(o.luce_f1)}}</td>
      <td class="luce num">${{fmt(o.luce_f2)}}</td>
      <td class="luce num">${{fmt(o.luce_f3)}}</td>
      <td class="luce num">${{fmt(o.luce_mono)}}</td>
      <td class="luce num">${{fmt(o.luce_ccv,2)}}</td>
      <td class="gas num">${{fmt(o.gas_mono)}}</td>
      <td class="gas num">${{fmt(o.gas_ccv,2)}}</td>
      <td class="stima num">${{fmt(o.stima_luce,2)}}</td>
      <td class="stima num">${{fmt(o.stima_gas,2)}}</td>
      <td class="stima num">${{fmt(o.stima_annuale,2)}}</td>
      <td class="stima-tot num">${{fmt(o.stima_mensile,2)}}</td>
      <td>${{o.data_fine}}</td>
      <td>${{o.url_offerta?`<a href="${{o.url_offerta}}" target="_blank" rel="noopener">↗</a>`:''}}</td>
    </tr>
  `).join("");
  document.querySelectorAll("th[data-key]").forEach(th => {{
    th.classList.remove("sorted-asc","sorted-desc");
    if (th.dataset.key === sortKey) th.classList.add(sortDir>0?"sorted-asc":"sorted-desc");
  }});
  renderStats();
}}

function renderStats() {{
  const byTipo = {{}};
  filtered.forEach(o => byTipo[o.tipo_offerta]=(byTipo[o.tipo_offerta]||0)+1);
  const stime = filtered.map(o=>o.stima_mensile).filter(v=>v!=null);
  const minStima = stime.length?Math.min(...stime).toFixed(2):"—";
  const avgStima = stime.length?(stime.reduce((a,b)=>a+b,0)/stime.length).toFixed(2):"—";
  const maxStima = stime.length?Math.max(...stime).toFixed(2):"—";
  document.getElementById("stats").innerHTML = `
    <div><strong>${{filtered.length}}</strong>offerte</div>
    ${{Object.entries(byTipo).map(([k,v])=>`<div><strong>${{v}}</strong>${{k}}</div>`).join("")}}
    <div><strong>€${{minStima}}</strong>min mese</div>
    <div><strong>€${{avgStima}}</strong>media mese</div>
    <div><strong>€${{maxStima}}</strong>max mese</div>
  `;
}}

function applyFilters() {{
  const q = document.getElementById("search").value.toLowerCase();
  const ft = document.getElementById("filter-tipo").value;
  const fd = document.getElementById("filter-durata").value;
  filtered = DATA.filter(o => {{
    if (ft && o.tipo_offerta !== ft) return false;
    if (fd && String(o.durata) !== fd) return false;
    if (!q) return true;
    return [o.brand,o.nome,o.cod,o.descrizione].some(v => String(v).toLowerCase().includes(q));
  }});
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
document.getElementById("filter-durata").addEventListener("change", applyFilters);
["kwh","smc","pun","psv"].forEach(id => {{
  document.getElementById(id).addEventListener("input", () => {{ recompute(); applyFilters(); }});
}});

const durSel = document.getElementById("filter-durata");
[...new Set(DATA.map(o=>o.durata))].sort((a,b)=>a-b).forEach(d => {{
  if (!d) return;
  const opt = document.createElement("option"); opt.value=d; opt.textContent=`${{d}} mesi`; durSel.appendChild(opt);
}});

recompute();
applySort();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    print("Parsing D...")
    offers = parse_dual()
    ee_codes = {o["ee"] for o in offers if o["ee"]}
    gas_codes = {o["gas"] for o in offers if o["gas"]}

    ee_idx = build_price_index(XML_E, ee_codes, variable_um="03")  # €/kWh
    gas_idx = build_price_index(XML_G, gas_codes, variable_um="04")  # €/Smc

    for o in offers:
        ee = ee_idx.get(o["ee"], {})
        g = gas_idx.get(o["gas"], {})
        o["luce_f1"] = ee.get("f1")
        o["luce_f2"] = ee.get("f2")
        o["luce_f3"] = ee.get("f3")
        o["luce_mono"] = ee.get("mono")
        o["luce_ccv"] = ee.get("ccv")
        o["gas_mono"] = g.get("mono") if g.get("mono") is not None else g.get("f1")
        o["gas_ccv"] = g.get("ccv")
        o["luce_ccv_name"] = ee.get("ccv_name")
        o["luce_var_name"] = ee.get("var_name")
        o["gas_ccv_name"] = g.get("ccv_name")
        o["gas_var_name"] = g.get("var_name")

    OUT.write_text(build_html(offers), encoding="utf-8")
    matched_ee = sum(1 for o in offers if o["luce_f1"] is not None or o["luce_mono"] is not None)
    matched_gas = sum(1 for o in offers if o["gas_mono"] is not None)
    print(f"OK · {len(offers)} offerte · luce match: {matched_ee} · gas match: {matched_gas}")
    print(f"→ {OUT}")
