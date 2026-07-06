#!/usr/bin/env python3
"""
Audit pagine spec_offerte_ready vs ARERA snapshot 2026-05-04.

Per ogni pagina:
- Slug + supplier kw + name tokens + tipo (fissa/variabile/dual)
- Cerca ARERA 4.5: prima domestico+exact-name, fallback business
- Restituisce: status (FOUND/NOT FOUND), prezzi attuali ARERA, scadenza,
  flag IMMINENTE se scade 14.5-17.5
"""
import os, sys, re, csv, html as H
from datetime import date, datetime
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = "/Users/alessandro.noto/Desktop/pursuance-hub"
sys.path.insert(0, os.path.join(ROOT, "work/seo/skills/arera-comparator/scripts"))
from arera_comparator import parse_csv_placet, parse_xml_ml, detect_category

SNAP = os.path.join(ROOT, "work/seo/arera/2026-05-04")
TEMPLATE_DIR = os.path.join(ROOT, "work/seo/spec_offerte_ready/data/template")
REPORT = os.path.join(ROOT, "work/seo/skills/arera-comparator/output/report_27_vs_4mag.html")

WIN_START = date(2026, 5, 14)
WIN_END = date(2026, 5, 17)

# (slug, supplier_kw, name_tokens_required, name_tokens_excluded, tipo, target_market)
# tipo: "fissa", "variabile", "any"
PAGES = [
    ("a2a-click",                 "a2a",       ["click"],                          [],                  "fissa",     "domestico"),
    ("a2a-smart-casa",            "a2a",       ["smart", "casa"],                  ["business","+"],    "variabile", "domestico"),
    ("acea-energia-fix",          "acea",      ["energia", "fix"],                 [],                  "fissa",     "domestico"),
    ("acea-sprint-web",           "acea",      ["sprint", "web"],                  [],                  "variabile", "domestico"),
    ("edison-dynamic-luce-e-gas", "edison",    ["dynamic"],                        ["business"],        "variabile", "domestico"),
    ("edison-web-gas",            "edison",    ["web"],                            ["business"],        "fissa",     "domestico"),
    ("edison-world",              "edison",    ["world"],                          ["business"],        "variabile", "domestico"),
    ("enel fix web",              "enel",      ["fix", "web"],                     ["business","start"],"fissa",     "domestico"),
    ("enel-fix",                  "enel",      ["enel", "fix"],                    ["business","start","wow","web"],"fissa","domestico"),
    ("enel-fix-business-luce",    "enel",      ["fix", "business", "luce"],        ["start"],           "fissa",     "non"),
    ("enel-fix-business-start-luce","enel",    ["fix", "business", "start","luce"],[],                  "fissa",     "non"),
    ("enel-flash-gas",            "enel",      ["flash"],                          [],                  "fissa",     "domestico"),
    ("enel-flex",                 "enel",      ["enel", "flex"],                   ["box","control","impresa","business","wow"],"variabile","domestico"),
    ("enel-flex-box",             "enel",      ["flex", "box"],                    [],                  "variabile", "domestico"),
    ("enel-flex-control-gas",     "enel",      ["flex", "control"],                ["business"],        "variabile", "domestico"),
    ("enel-flex-control-luce",    "enel",      ["flex", "control"],                ["business"],        "variabile", "domestico"),
    ("enel-flex-impresa-pmi",     "enel",      ["flex", "impresa"],                [],                  "variabile", "non"),
    ("engie-punto-fisso",         "engie",     ["punto", "fisso"],                 [],                  "fissa",     "domestico"),
    ("next-energy-sunlight",      "",          ["sunlight"],                       [],                  "any",       "any"),
    ("octopus-fissa-12m",         "octopus",   ["fissa", "12"],                    [],                  "fissa",     "domestico"),
    ("octopus-flex",              "octopus",   ["flex"],                           [],                  "variabile", "domestico"),
]

def parse_dt(s):
    if not s: return None
    s = s.strip().split("_")[0]
    for fmt in ("%d/%m/%Y","%Y-%m-%d","%d-%m-%Y"):
        try: return datetime.strptime(s, fmt).date()
        except ValueError: pass
    return None

# --- Parse 4.5 ---
piva_map = {}
all_offers = []
expiry_by_codoff = {}

for fn in sorted(os.listdir(SNAP)):
    fp = os.path.join(SNAP, fn); cat = detect_category(fn)
    if not cat: continue
    if fn.endswith(".csv"):
        offers, pm = parse_csv_placet(fp, cat); piva_map.update(pm); all_offers.extend(offers)
        with open(fp, encoding="utf-8", errors="ignore") as f:
            for row in csv.DictReader(f):
                cod = (row.get("cod_offerta") or "").strip()
                df = parse_dt(row.get("data_fine"))
                if cod and df: expiry_by_codoff[cod] = df

for fn in sorted(os.listdir(SNAP)):
    fp = os.path.join(SNAP, fn); cat = detect_category(fn)
    if not cat or not fn.endswith(".xml"): continue
    all_offers.extend(parse_xml_ml(fp, cat, piva_map))
    tree = ET.parse(fp); root = tree.getroot()
    ns = root.tag.split("}")[0] + "}" if "{" in root.tag else ""
    tag = lambda n: f"{ns}{n}"
    for off in root.findall(tag("offerta")):
        ids_el = off.find(tag("IdentificativiOfferta"))
        cod = ((ids_el.findtext(tag("COD_OFFERTA"),"") if ids_el is not None else "") or "").strip()
        latest = None
        for v in off.findall(tag("ValiditaOfferta")):
            df = parse_dt(v.findtext(tag("DATA_FINE"), ""))
            if df and (latest is None or df > latest):
                latest = df
        if cod and latest: expiry_by_codoff[cod] = latest

print(f"Parsed {len(all_offers)} offerte 4.5", file=sys.stderr)

def main_price(o):
    p = o.get("prices") or {}
    cat = o.get("category", "")
    if cat.startswith("G_"):
        if o["price_type"] == "fissa":
            return p.get("PREZZO") or (sum(x for x in p.values() if x and x > 0) or None)
        return p.get("ALPHA") or p.get("PREZZO")
    for k in ("MONO","F1","BF1","ALPHA","PREZZO"):
        if p.get(k) is not None: return p[k]
    return None

def find_offers(supplier_kw, required, excluded, tipo, market, prefer_cat=None):
    """Return matched offers ranked best-first."""
    matches = []
    for o in all_offers:
        sup_lc = (o.get("supplier") or "").lower()
        if supplier_kw and supplier_kw not in sup_lc:
            continue
        name_lc = (o.get("name") or "").lower()
        if not all(t in name_lc for t in required):
            continue
        if any(t in name_lc for t in excluded):
            continue
        # tipo
        if tipo != "any" and o.get("price_type") != tipo:
            continue
        # market
        ct = (o.get("client_type") or "").lower()
        if market == "domestico" and "non" in ct:
            continue
        if market == "non" and "non" not in ct:
            continue
        if prefer_cat and o.get("category") != prefer_cat:
            continue
        # score: shorter name = better match
        extra = max(0, len(name_lc.split()) - len(required))
        matches.append((o, -extra, name_lc))
    matches.sort(key=lambda x: (-x[1], x[2]))
    return [m[0] for m in matches]

def page_has_luce(slug):
    """Check if the page has a luce section (look at codice_intro.html)."""
    fp = os.path.join(TEMPLATE_DIR, slug, "codice_intro.html")
    if not os.path.exists(fp): return None
    text = open(fp, encoding="utf-8").read().lower()
    has_luce = "stima-desc luce" in text or "kwh" in text
    has_gas  = "stima-desc gas" in text or "smc" in text
    return has_luce, has_gas

# --- Audit ---
results = []
for slug, sup_kw, req, excl, tipo, market in PAGES:
    has = page_has_luce(slug)
    has_luce, has_gas = has if has else (True, True)

    luce_o = None
    gas_o = None
    if has_luce:
        cands = find_offers(sup_kw, req, excl, tipo, market, prefer_cat=None)
        cands_e = [c for c in cands if c["category"].startswith("E_")]
        # fallback to "non" market if domestic empty
        if not cands_e and market == "domestico":
            cands_e = find_offers(sup_kw, req, excl, tipo, "any")
            cands_e = [c for c in cands_e if c["category"].startswith("E_")]
        if cands_e: luce_o = cands_e[0]
    if has_gas:
        cands = find_offers(sup_kw, req, excl, tipo, market, prefer_cat=None)
        cands_g = [c for c in cands if c["category"].startswith("G_")]
        if not cands_g and market == "domestico":
            cands_g = find_offers(sup_kw, req, excl, tipo, "any")
            cands_g = [c for c in cands_g if c["category"].startswith("G_")]
        if cands_g: gas_o = cands_g[0]

    def fmt(o, kind):
        if o is None:
            return {"status":"NOT_FOUND","name":None,"price":None,"ccv":None,"expiry":None,"imm":False,"cod":None}
        cod = o.get("id") or ""
        exp = expiry_by_codoff.get(cod)
        return {
            "status":"FOUND",
            "name": o.get("name"),
            "supplier": o.get("supplier"),
            "client": o.get("client_type"),
            "tipo": o.get("price_type"),
            "price": main_price(o),
            "ccv": o.get("ccv"),
            "cod": cod,
            "expiry": exp.isoformat() if exp else None,
            "imm": bool(exp and WIN_START <= exp <= WIN_END),
        }

    results.append({
        "slug": slug,
        "tipo": tipo,
        "market": market,
        "has_luce": has_luce,
        "has_gas": has_gas,
        "luce": fmt(luce_o, "luce"),
        "gas":  fmt(gas_o, "gas"),
    })

# --- Print summary ---
print("\n" + "=" * 110)
print("AUDIT spec_offerte_ready (21 pagine) vs ARERA 2026-05-04")
print("=" * 110)
NF = []; IM = []
for r in results:
    print(f"\n## {r['slug']}  [{r['tipo']}, {r['market']}]")
    for kind in ("luce","gas"):
        present_flag = r.get(f"has_{kind}")
        s = r[kind]
        if not present_flag and s["status"] == "NOT_FOUND":
            continue
        if s["status"] == "NOT_FOUND":
            print(f"   {kind.upper():4} ❌ NON TROVATA in 4.5 (rimossa o cambiato nome)")
            NF.append((r["slug"], kind))
            continue
        price_str = f"{s['price']:.6f}" if s["price"] is not None else "—"
        unit = "€/Smc" if kind=="gas" and s["tipo"]=="fissa" else ("alpha" if s["tipo"]=="variabile" else "€/kWh")
        ccv  = f"{s['ccv']:.0f}€/a" if s.get("ccv") is not None else "—"
        exp  = s["expiry"] or "?"
        imm = "  ⏰ SCADE 14-17.5" if s["imm"] else ""
        print(f"   {kind.upper():4} ✓ {s['name']} ({s['client']}) — {price_str} {unit} | CCV {ccv} | scad {exp}{imm}")
        if s["imm"]:
            IM.append((r["slug"], kind, exp, s['name']))

print("\n" + "=" * 110)
print(f"RIMOSSE / NON TROVATE: {len(NF)}")
for x in NF: print(f"  - {x[0]}  ({x[1]})")
print(f"\nSCADENZA IMMINENTE 14-17.5: {len(IM)}")
for x in IM: print(f"  - {x[0]}  ({x[1]}) → {x[2]}  | {x[3]}")

# --- Inject HTML section into report ---
def e(s): return H.escape(str(s)) if s is not None else ""

html = ['<h2 id="audit-pages">5. Audit pagine spec_offerte_ready vs 2026-05-04</h2>']
html.append('<div class="card"><table><tr>'
    '<th>Pagina</th><th>Tipo</th><th>L/G</th><th>Stato</th>'
    '<th>Nome ARERA</th><th>Cliente</th><th>Prezzo</th>'
    '<th>CCV €/a</th><th>Scadenza</th><th>Imminente?</th></tr>')
for r in results:
    for kind in ("luce","gas"):
        s = r[kind]
        if s["status"]=="NOT_FOUND" and not r.get(f"has_{kind}"): continue
        if s["status"]=="NOT_FOUND":
            row_cls = ' class="row-removed"'
            html.append(f'<tr{row_cls}><td>{e(r["slug"])}</td><td>{e(r["tipo"])}</td>'
                f'<td>{kind.upper()}</td><td>❌ NON TROVATA</td>'
                f'<td colspan="6">Rimossa o cambiato nome — verificare manualmente</td></tr>')
            continue
        row_cls = ' class="row-changed"' if s["imm"] else ""
        price_str = f"{s['price']:.6f}" if s["price"] is not None else "—"
        ccv = f"{s['ccv']:.0f}" if s.get("ccv") is not None else "—"
        imm = '<span class="zero-flag">⏰ 14-17.5</span>' if s["imm"] else ""
        html.append(f'<tr{row_cls}><td>{e(r["slug"])}</td><td>{e(r["tipo"])}</td>'
            f'<td>{kind.upper()}</td><td>✓ FOUND</td>'
            f'<td>{e(s["name"])}</td><td>{e(s["client"])}</td>'
            f'<td>{price_str}</td><td>{ccv}</td><td>{e(s["expiry"] or "—")}</td>'
            f'<td>{imm}</td></tr>')
html.append('</table></div>')

# Summary card
html.append('<div class="card">')
html.append(f'<h3>Riepilogo audit</h3>')
html.append(f'<p>Pagine totali: <strong>{len(results)}</strong></p>')
html.append(f'<p>Offerte non trovate in 4.5: <strong style="color:var(--red)">{len(NF)}</strong></p>')
if NF:
    html.append('<ul>' + "".join(f'<li>{e(s)} ({k})</li>' for s,k in NF) + '</ul>')
html.append(f'<p>Scadenza imminente 14-17.5: <strong style="color:var(--amber)">{len(IM)}</strong></p>')
if IM:
    html.append('<ul>' + "".join(f'<li>{e(s)} ({k}) → {e(d)} | {e(n)}</li>' for s,k,d,n in IM) + '</ul>')
html.append('</div>')

new_section = "\n".join(html)

# Inject
with open(REPORT, "r", encoding="utf-8") as f:
    content = f.read()
import re as RE
content = RE.sub(r'<h2 id="audit-pages">.*?(?=<div style="margin-top:40px)', "", content, flags=RE.DOTALL)
marker = '<div style="margin-top:40px;padding:20px 0;border-top:1px solid var(--border)'
content = content.replace(marker, new_section + "\n" + marker, 1)

# Add nav
nav_extra = '<a href="#audit-pages"><strong>Audit pagine</strong></a>'
if "audit-pages" not in (content[:content.find('</div>')] if "section-nav" in content else ""):
    # Insert before final </div> of nav
    content = content.replace('<a href="#expiring"><strong>Scadenze 14-17.5</strong></a>',
                              '<a href="#expiring"><strong>Scadenze 14-17.5</strong></a>' + nav_extra, 1)

with open(REPORT, "w", encoding="utf-8") as f:
    f.write(content)

print(f"\n✓ Iniettato audit nel report HTML.")
