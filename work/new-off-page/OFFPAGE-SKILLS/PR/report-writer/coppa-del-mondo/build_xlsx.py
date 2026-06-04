"""Genera FoglioDiCalcolo_MondialiA2026_Papernest.xlsx
Angolo A — "Quanto costa guardare i Mondiali 2026 in bolletta".
Legge numbers.json (prodotto da compute_run.py, aritmetica deterministica).
Branding papernest. Numeri SOLO da numbers.json — questo file rende, non calcola.
"""
import json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter, column_index_from_string as cidx

HERE = Path(__file__).resolve().parent
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
OUT = HERE / "FoglioDiCalcolo_MondialiA2026_Papernest.xlsx"

# ── palette papernest ─────────────────────────────────────────────────────────
BLU_DARK, BLU_MED, BLU_XLIT = "1B3A6B", "2B5BA8", "EBF3FF"
ORG_DARK, ORG_MED, ORG_XLIT = "BF360C", "E64A19", "FFF3E0"
GRN_DARK, GRN_LIGHT = "1B5E20", "E8F5E9"
YLW, GRY, WHT = "FFFDE7", "F5F5F5", "FFFFFF"


def F(bold=False, color="222222", size=9, italic=False):
    return Font(bold=bold, color=color, size=size, italic=italic, name="Calibri")
def Fi(c): return PatternFill("solid", fgColor=c)
def A(h="left", v="center", wrap=False): return Alignment(horizontal=h, vertical=v, wrap_text=wrap)
def _s(c="BBBBBB"): return Side(style="thin", color=c)
def B(c="BBBBBB"): return Border(left=_s(c), right=_s(c), top=_s(c), bottom=_s(c))


def put(ws, row, col, val, f=None, fi=None, a=None, b=None, fmt=None):
    if isinstance(col, int): col = get_column_letter(col)
    c = ws[f"{col}{row}"]
    c.value = val
    c.font = f or F()
    if fi: c.fill = fi
    c.alignment = a or A()
    c.border = b or B()
    if fmt: c.number_format = fmt
    return c


def merge(ws, r1, c1, r2, c2, val, f=None, fi=None, a=None):
    if isinstance(c1, str): c1 = cidx(c1)
    if isinstance(c2, str): c2 = cidx(c2)
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    c = ws.cell(r1, c1); c.value = val
    c.font = f or F(); c.alignment = a or A()
    if fi: c.fill = fi
    return c


def banner(ws, row, c1, c2, text, fill=BLU_DARK, size=11):
    merge(ws, row, c1, row, c2, text, f=F(bold=True, color="FFFFFF", size=size),
          fi=Fi(fill), a=A("center", "center"))
    ws.row_dimensions[row].height = 22


def attribution(ws, col_to):
    merge(ws, 1, "B", 1, col_to,
          "In caso di riproduzione dei dati, citare la fonte: https://www.papernest.it",
          f=F(italic=True, size=8, color="666666"), a=A("left"))


def headers(ws, row, cols, fill=BLU_MED):
    for col, txt in cols:
        put(ws, row, col, txt, f=F(bold=True, color="FFFFFF", size=9),
            fi=Fi(fill), a=A("center", "center", True))
    ws.row_dimensions[row].height = 26


wb = openpyxl.Workbook()

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Parametri
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.active; ws.title = "Parametri"
ws.sheet_view.showGridLines = False
for c, w in {"A": 2, "B": 34, "C": 14, "D": 14, "E": 10, "F": 58}.items():
    ws.column_dimensions[c].width = w
attribution(ws, "F")
banner(ws, 3, "B", "F", "MONDIALI 2026 — Quanto costa guardarli in bolletta · Angolo A · Parametri del modello", BLU_DARK)

K = N["constants"]
banner(ws, 5, "B", "F", "Anchor REALI (sourced)", BLU_MED, 10)
headers(ws, 6, [("B", "Costante"), ("C", "Valore"), ("E", "Unità"), ("F", "Fonte")])
anchors = [
    ("Prezzo elettricità flat (tutela)", K["tariff_flat_eur_kwh"], "€/kWh", "ARERA / Acquirente Unico 2026", "0.0000"),
    ("PUN F1 giorno (8-19)", K["pun_f1_f2_f3_eur_mwh"][0], "€/MWh", "GME maggio 2026 — fascia PIÙ economica (fotovoltaico)", "0.00"),
    ("PUN F2 sera (19-23+sab)", K["pun_f1_f2_f3_eur_mwh"][1], "€/MWh", "GME maggio 2026 — fascia PIÙ cara", "0.00"),
    ("PUN F3 notte (23-7+festivi)", K["pun_f1_f2_f3_eur_mwh"][2], "€/MWh", "GME maggio 2026 — intermedia", "0.00"),
    ("PUN media (ore-pesata)", K["pun_avg_hours_weighted_eur_mwh"], "€/MWh", "calcolo: (F1·h1+F2·h2+F3·h3)/Σh", "0.00"),
    ("Famiglie italiane", K["households_it_m"], "milioni", "ISTAT 2023-24", "0.0"),
    ("Famiglie con TV", K["families_tv_m"], "milioni", "ISTAT ICT 2023 (96%)", "0.00"),
    ("Diffusione condizionatore", K["ac_diffusion"], "quota", "ISTAT — Dotazioni energetiche famiglie 2024 (56%)", "0.00"),
    ("Mondiali 2026 — partite totali", K["wc_matches"], "n", "FIFA — 48 squadre, USA/CAN/MEX", "0"),
    ("Partite kickoff 22:00-06:00 CEST", K["wc_night_matches_f3"], "n", "FIFA + aggregatori orari CEST", "0"),
]
r = 7
for name, val, unit, src, fmt in anchors:
    bg = BLU_XLIT if r % 2 else GRY
    put(ws, r, "B", name, f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", val, f=F(bold=True, size=10), fi=Fi(YLW), a=A("center"), fmt=fmt)
    put(ws, r, "E", unit, f=F(italic=True, size=8, color="666666"), fi=Fi(bg), a=A("center"))
    put(ws, r, "F", src, f=F(italic=True, size=8, color="444444"), fi=Fi(bg))
    ws.row_dimensions[r].height = 15
    r += 1

r += 1
banner(ws, r, "B", "F", "Assunzioni di scenario (trasparenti — NON sourced)", ORG_MED, 10); r += 1
headers(ws, r, [("B", "Parametro"), ("C", "Valore"), ("E", "Unità"), ("F", "Nota")]); r += 1
assu = [
    ("Durata visione / partita", K["match_h"], "h", "gara 1,83h + ~25 min pre/post (grill-locked)"),
    ("Scenario occasionale", K["viewer_scenarios"]["occasionale"], "partite", "spettatore casuale (Italia assente)"),
    ("Scenario tipo (headline)", K["viewer_scenarios"]["tipo"], "partite", "apertura + big girone + knockout + finale"),
    ("Scenario appassionato", K["viewer_scenarios"]["appassionato"], "partite", "tetto realistico (no 104: gironi simultanei)"),
    ("TV 43\" classe A", 38, "W", "ENEA etichetta EU, range 35-42W"),
    ("TV 55\" classe C", 82, "W", "ENEA etichetta EU, range 75-90W"),
    ("TV 65\" classe F + soundbar", 195, "W", "ENEA 65\" classe F + soundbar 30W"),
    ("AC inverter A+++ (medio elettrico)", 0.50, "kW", "resa ~2,5kW / SEER 8,5, part-load"),
    ("AC split tipico (medio elettrico)", 0.80, "kW", "resa ~2,6kW / SEER ~4-5 (parco IT)"),
    ("AC fisso vecchio (medio elettrico)", 1.10, "kW", "resa ~2,5kW / EER 2,6, pieno carico"),
]
for name, val, unit, note in assu:
    bg = ORG_XLIT if r % 2 else GRY
    put(ws, r, "B", name, f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", val, f=F(bold=True, size=10), fi=Fi(WHT), a=A("center"))
    put(ws, r, "E", unit, f=F(italic=True, size=8, color="666666"), fi=Fi(bg), a=A("center"))
    put(ws, r, "F", note, f=F(italic=True, size=8, color="444444"), fi=Fi(bg))
    ws.row_dimensions[r].height = 15
    r += 1

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — #1·#2 Costo TV
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("1·2 Costo TV")
ws.sheet_view.showGridLines = False
for c, w in {"A": 2, "B": 38, "C": 8, "D": 13, "E": 12, "F": 12, "G": 12}.items():
    ws.column_dimensions[c].width = w
attribution(ws, "G")
banner(ws, 3, "B", "G", "#1 — Costo TV per partita (2,25h di visione)", BLU_DARK)
headers(ws, 4, [("B", "Profilo TV"), ("C", "W"), ("D", "kWh/partita"),
                ("E", "€ flat"), ("F", "€ fascia F2 (sera)"), ("G", "€ fascia F3 (notte)")])
r = 5
for t in N["a1_tv_per_match"]:
    bg = BLU_XLIT if r % 2 else WHT
    put(ws, r, "B", t["name"], f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", t["w"], f=F(size=9), fi=Fi(bg), a=A("center"))
    put(ws, r, "D", t["kwh_match"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="0.000")
    put(ws, r, "E", t["eur_flat"], f=F(bold=True, size=10, color=BLU_DARK), fi=Fi(YLW), a=A("right"), fmt="€0.000")
    put(ws, r, "F", t["eur_f2"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.000")
    put(ws, r, "G", t["eur_f3"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.000")
    ws.row_dimensions[r].height = 15
    r += 1

r += 1
banner(ws, r, "B", "G", "#2 — Costo per l'intero torneo, per famiglia (€ flat)", BLU_DARK); r += 1
headers(ws, r, [("B", "Profilo TV"), ("C", ""), ("D", "Occasionale (5)"),
                ("E", "Tipo (10)"), ("F", "Appassionato (25)"), ("G", "")]); r += 1
a2 = N["a2_tv_per_tournament"]
for tid, d in a2["per_profile"].items():
    bg = BLU_XLIT if r % 2 else WHT
    put(ws, r, "B", d["name"], f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", "", fi=Fi(bg))
    put(ws, r, "D", d["scenarios"]["occasionale"]["eur_flat"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "E", d["scenarios"]["tipo"]["eur_flat"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "F", d["scenarios"]["appassionato"]["eur_flat"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "G", "", fi=Fi(bg))
    ws.row_dimensions[r].height = 15
    r += 1
# headline mix row
put(ws, r, "B", f"HEADLINE — mix parco TV ({a2['mix_assumption']})", f=F(bold=True, size=9, color=ORG_DARK), fi=Fi(ORG_XLIT))
put(ws, r, "C", "", fi=Fi(ORG_XLIT))
put(ws, r, "D", a2["headline"]["occasionale"]["eur_flat"], f=F(bold=True, size=10, color=ORG_DARK), fi=Fi(ORG_XLIT), a=A("right"), fmt="€0.00")
put(ws, r, "E", a2["headline"]["tipo"]["eur_flat"], f=F(bold=True, size=11, color=ORG_DARK), fi=Fi(YLW), a=A("right"), fmt="€0.00")
put(ws, r, "F", a2["headline"]["appassionato"]["eur_flat"], f=F(bold=True, size=10, color=ORG_DARK), fi=Fi(ORG_XLIT), a=A("right"), fmt="€0.00")
put(ws, r, "G", "", fi=Fi(ORG_XLIT))
ws.row_dimensions[r].height = 17; r += 2
merge(ws, r, "B", r, "G",
      "La sola TV pesa pochi centesimi: il numero-portafoglio è troppo piccolo per essere il titolo → il vero costo è il condizionatore (foglio «4 Costo comfort AC»).",
      f=F(italic=True, size=8, color="333333"), a=A("left", "center", True))
ws.row_dimensions[r].height = 28

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — #3 Fasce orarie
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("3 Fasce orarie")
ws.sheet_view.showGridLines = False
for c, w in {"A": 2, "B": 30, "C": 16, "D": 12, "E": 16, "F": 14, "G": 14}.items():
    ws.column_dimensions[c].width = w
attribution(ws, "G")
banner(ws, 3, "B", "G", "#3 — Mappa delle fasce orarie: dove cadono le 104 partite", BLU_DARK)
a3 = N["a3_fasce"]
headers(ws, 4, [("B", "Fascia"), ("C", "PUN €/MWh"), ("D", "Ore/mese"),
                ("E", "Retail €/kWh"), ("F", "Partite"), ("G", "% partite")])
fasce = [
    ("F1 — giorno 8-19 (feriali)", "F1", ORG_XLIT, ORG_DARK),
    ("F2 — sera 19-23 + sabato", "F2", "FFEBEE", "B71C1C"),
    ("F3 — notte 23-7 + festivi", "F3", BLU_XLIT, BLU_DARK),
]
md = a3["match_distribution"]
mc = {"F1": md["F1_giorno"], "F2": md["F2_sera"], "F3": md["F3_notte"]}
mp = {"F1": md["F1_pct"], "F2": md["F2_pct"], "F3": md["F3_pct"]}
r = 5
for label, key, bg, fg in fasce:
    put(ws, r, "B", label, f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", a3["wholesale_eur_mwh"][key], f=F(bold=True, size=9, color=fg), fi=Fi(bg), a=A("center"), fmt="0.00")
    put(ws, r, "D", a3["hours"][key], f=F(size=9), fi=Fi(bg), a=A("center"))
    put(ws, r, "E", a3["retail_eur_kwh"][key], f=F(size=9), fi=Fi(bg), a=A("center"), fmt="0.0000")
    put(ws, r, "F", mc[key], f=F(bold=True, size=11, color=fg), fi=Fi(YLW if key != "F1" else bg), a=A("center"))
    put(ws, r, "G", mp[key] / 100, f=F(bold=True, size=10, color=fg), fi=Fi(bg), a=A("center"), fmt="0.0%")
    ws.row_dimensions[r].height = 16
    r += 1

r += 1
merge(ws, r, "B", r, "G",
      f"FINDING: 0 partite nella fascia F1 (giorno) — la più economica del 2026 grazie al fotovoltaico. "
      f"Il fuso USA spinge il {mp['F2']+mp['F3']:.0f}% delle partite nelle fasce care: {mc['F2']} in F2 (sera, la più cara) "
      f"e {mc['F3']} in F3 (notte). Guardi i Mondiali quando l'energia costa di più.",
      f=F(bold=True, size=9, color=ORG_DARK), fi=Fi(ORG_XLIT), a=A("left", "center", True))
ws.row_dimensions[r].height = 42; r += 2

banner(ws, r, "B", "G", "Costo della stessa partita (TV 55\") secondo la fascia", BLU_MED, 10); r += 1
headers(ws, r, [("B", "Fascia di visione"), ("C", "€/partita"), ("D", ""), ("E", ""), ("F", ""), ("G", "")]); r += 1
epm = a3["eur_per_match_tipo"]
for key, label in [("F1", "F1 — pomeriggio feriale"), ("F2", "F2 — prima serata"), ("F3", "F3 — notte / festivo")]:
    bg = BLU_XLIT if r % 2 else WHT
    put(ws, r, "B", label, f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", epm[key], f=F(bold=True, size=10, color=BLU_DARK), fi=Fi(bg), a=A("right"), fmt="€0.000")
    for cc in ("D", "E", "F", "G"): put(ws, r, cc, "", fi=Fi(bg))
    ws.row_dimensions[r].height = 15
    r += 1
put(ws, r, "B", f"Spread F2 sera vs F3 notte (wholesale): +{a3['f2_vs_f3_pct_wholesale']}%",
    f=F(italic=True, size=8, color="333333"), fi=Fi(YLW))
for cc in ("C", "D", "E", "F", "G"): put(ws, r, cc, "", fi=Fi(YLW))

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — #4 Costo comfort AC (HEADLINE)
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("4 Costo comfort AC")
ws.sheet_view.showGridLines = False
for c, w in {"A": 2, "B": 34, "C": 8, "D": 12, "E": 11, "F": 11, "G": 12, "H": 13}.items():
    ws.column_dimensions[c].width = w
attribution(ws, "H")
banner(ws, 3, "B", "H", "#4 — Il costo del comfort: TV vs TV+AC (torneo, scenario tipo 10 partite)", ORG_DARK)
a4 = N["a4_comfort_ac"]
tvref = a4["tv_ref"]
merge(ws, 4, "B", 4, "H",
      f"Riferimento TV: {tvref['name']} — {tvref['w']}W → {tvref['kwh_match']} kWh/partita (€{tvref['eur_match_flat']:.3f}). "
      f"L'AC è additivo solo se acceso (co-consumo descrittivo, nessun claim causale).",
      f=F(italic=True, size=8, color="444444"), a=A("left", "center", True))
ws.row_dimensions[4].height = 26
headers(ws, 5, [("B", "Profilo AC"), ("C", "kW"), ("D", "AC kWh/partita"),
                ("E", "AC ÷ TV"), ("F", "TV € torneo"), ("G", "AC € torneo"), ("H", "Totale € (AC %)")])
r = 6
for aid, d in a4["per_ac_profile"].items():
    tt = d["tournament_tipo"]
    bg = ORG_XLIT if r % 2 else WHT
    put(ws, r, "B", d["name"], f=F(size=9), fi=Fi(bg))
    put(ws, r, "C", d["kw"], f=F(size=9), fi=Fi(bg), a=A("center"))
    put(ws, r, "D", d["kwh_match_ac"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="0.000")
    put(ws, r, "E", f"×{d['ac_vs_tv_ratio']}", f=F(bold=True, size=10, color=ORG_DARK), fi=Fi(YLW), a=A("center"))
    put(ws, r, "F", tt["tv_eur"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "G", tt["ac_eur"], f=F(size=9, color=ORG_DARK), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "H", f"€{tt['tot_eur']:.2f}  ({tt['ac_share_pct']:.0f}%)", f=F(bold=True, size=9, color=ORG_DARK), fi=Fi(bg), a=A("right"))
    ws.row_dimensions[r].height = 15
    r += 1

r += 1
banner(ws, r, "B", "H", "Scala nazionale (AC tipico, solo il 56% con AC lo accende)", ORG_DARK); r += 1
headers(ws, r, [("B", "Famiglie che guardano"), ("C", ""), ("D", "GWh totali"),
                ("E", "TV €M"), ("F", "AC €M"), ("G", "Totale €M"), ("H", "AC %")]); r += 1
for hh, d in a4["national"].items():
    bg = YLW if d["hh_m"] == 8.0 else (ORG_XLIT if r % 2 else WHT)
    bold = d["hh_m"] == 8.0
    put(ws, r, "B", f"{d['hh_m']:.0f} milioni" + ("  ← centrale" if bold else ""), f=F(bold=bold, size=9), fi=Fi(bg))
    put(ws, r, "C", "", fi=Fi(bg))
    put(ws, r, "D", d["tot_gwh"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="0.0")
    put(ws, r, "E", d["tv_eur_m"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="0.0")
    put(ws, r, "F", d["ac_eur_m"], f=F(size=9, color=ORG_DARK), fi=Fi(bg), a=A("right"), fmt="0.0")
    put(ws, r, "G", d["tot_eur_m"], f=F(bold=True, size=11 if bold else 10, color=ORG_DARK), fi=Fi(bg), a=A("right"), fmt="€0.0")
    put(ws, r, "H", d["ac_share_pct"] / 100, f=F(bold=True, size=9, color=ORG_DARK), fi=Fi(bg), a=A("center"), fmt="0%")
    ws.row_dimensions[r].height = 16
    r += 1
r += 1
c8 = a4["national"]["8000000"]
merge(ws, r, "B", r, "H",
      f"HEADLINE: guardare i Mondiali 2026 costa ~€{c8['tot_eur_m']:.0f} milioni agli italiani in energia "
      f"({c8['tot_gwh']:.0f} GWh) — e l'{c8['ac_share_pct']:.0f}% non è la TV, è il condizionatore. "
      f"D'estate paghi un climatizzatore, non uno schermo.",
      f=F(bold=True, size=10, color="FFFFFF"), fi=Fi(ORG_DARK), a=A("left", "center", True))
ws.row_dimensions[r].height = 40

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 5 — #10 Cross-country
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("10 Cross-country")
ws.sheet_view.showGridLines = False
for c, w in {"A": 2, "B": 16, "C": 14, "D": 16, "E": 16, "F": 20}.items():
    ws.column_dimensions[c].width = w
attribution(ws, "F")
banner(ws, 3, "B", "F", "#10 — Quanto costa guardare i Mondiali: Italia vs Europa", BLU_DARK)
a10 = N["a10_cross_country"]
merge(ws, 4, "B", 4, "F",
      f"Stesso torneo (scenario tipo, TV+AC = {a10['tournament_kwh_tv_ac']} kWh) a prezzi famiglia Eurostat H2 2024.",
      f=F(italic=True, size=8, color="444444"), a=A("left"))
ws.row_dimensions[4].height = 16
headers(ws, 5, [("B", "Paese"), ("C", "€/kWh"), ("D", "€ torneo (solo TV)"),
                ("E", "€ torneo (TV+AC)"), ("F", "Premium Italia vs paese")])
r = 6
order = ["Spagna", "Francia", "Italia", "Germania"]
for c in order:
    d = a10["per_country"][c]
    is_it = c == "Italia"
    bg = YLW if is_it else (BLU_XLIT if r % 2 else WHT)
    put(ws, r, "B", c, f=F(bold=is_it, size=9, color=BLU_DARK if is_it else "222222"), fi=Fi(bg))
    put(ws, r, "C", d["price_eur_kwh"], f=F(size=9), fi=Fi(bg), a=A("center"), fmt="0.000")
    put(ws, r, "D", d["eur_tv_only"], f=F(size=9), fi=Fi(bg), a=A("right"), fmt="€0.00")
    put(ws, r, "E", d["eur_tv_ac"], f=F(bold=is_it, size=10, color=BLU_DARK if is_it else "222222"), fi=Fi(bg), a=A("right"), fmt="€0.00")
    if is_it:
        put(ws, r, "F", "— (riferimento)", f=F(italic=True, size=8, color="666666"), fi=Fi(bg), a=A("center"))
    else:
        v = d["vs_italia_pct"]
        txt = f"Italia +{v:.0f}%" if v >= 0 else f"Italia {v:.0f}%"
        put(ws, r, "F", txt, f=F(bold=True, size=9, color="B71C1C" if v >= 0 else GRN_DARK), fi=Fi(bg), a=A("center"))
    ws.row_dimensions[r].height = 16
    r += 1
r += 1
merge(ws, r, "B", r, "F",
      f"FINDING: l'italiano paga il {a10['it_vs_es_pct']:.0f}% in più dello spagnolo per guardare gli stessi Mondiali — "
      f"e la Spagna è qualificata, l'Italia no. Paghi di più per guardarne di meno.",
      f=F(bold=True, size=9, color=BLU_DARK), fi=Fi(BLU_XLIT), a=A("left", "center", True))
ws.row_dimensions[r].height = 36

# ── source footer su ogni sheet ───────────────────────────────────────────────
for sh in wb.worksheets:
    last = sh.max_row + 2
    merge(sh, last, "B", last, "F" if sh.title != "1·2 Costo TV" else "G",
          "Fonti: ARERA (prezzo luce) · GME (PUN fasce maggio 2026) · ISTAT (famiglie, TV, diffusione AC) · "
          "ENEA/etichetta EU (wattage TV, SEER) · Eurostat nrg_pc_204 H2 2024 (prezzi EU) · FIFA (calendario 104 partite). "
          "Parametri di visione e wattage = assunzioni di scenario trasparenti. Dati al 2 giugno 2026.",
          f=F(italic=True, size=8, color="555555"), fi=Fi(GRY), a=A("left", "center", True))
    sh.row_dimensions[last].height = 30

wb.save(OUT)
print(f"OK -> {OUT}")
print(f"     {len(wb.worksheets)} fogli: {', '.join(s.title for s in wb.worksheets)}")
