"""
Genera FoglioDiCalcolo_Raffrescamento2026_Papernest.xlsx
Stesso schema del Foglio Riscaldamento papernest, applicato al fresco.
Modello termofisico: involucro (K_tot x ΔT) + apporti solari/interni.
"""
from pathlib import Path
import math
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent / "FoglioDiCalcolo_Raffrescamento2026_Papernest.xlsx"

# ── PHYSICS ─────────────────────────────────────────────────────────────────
PREZZO_LUCE = 0.3024        # €/kWh ARERA 2026
SEASON_DAYS = 93            # 15 giu – 15 set
T_INT = 26                  # setpoint interno (°C) — comfort baseline
H_M   = 2.7                 # altezza interna (m)
IRR   = 220                 # W/m² irraggiamento vetrate (ore di AC)
Q_INT_W_M2 = 4              # W/m² apporti interni
RHO_C = 0.34                # Wh/(m³·K) capacità termica aria (UNI/ISO 13789)

ZONES = [
    {"key": "calda",     "label": "ZONA CALDA (Centro-Sud)", "t_ext": 34},
    {"key": "temperata", "label": "ZONA TEMPERATA (Nord)",   "t_ext": 31},
]

SC_DEF = [
    {"id": 1, "short": "Casa Vecchia",    "full": "Villetta vecchia non isolata",
     "m2": 140, "u": 1.30, "a_disp": 300, "ach": 0.8, "a_w": 22, "shgc": 0.55, "seer": 2.6,  "h": 10},
    {"id": 2, "short": "Casa Normale",    "full": "Trilocale anni '90",
     "m2": 90,  "u": 0.90, "a_disp": 150, "ach": 0.6, "a_w": 14, "shgc": 0.45, "seer": 3.2,  "h": 8},
    {"id": 3, "short": "Casa Efficiente", "full": "Monolocale nuovo efficiente",
     "m2": 40,  "u": 0.30, "a_disp": 50,  "ach": 0.4, "a_w": 5,  "shgc": 0.30, "seer": 8.5,  "h": 6},
]
for s in SC_DEF:
    vol     = s["m2"] * H_M
    k_cond  = s["u"]   * s["a_disp"]
    k_inf   = RHO_C    * s["ach"] * vol
    k_tot   = k_cond   + k_inf
    q_sol   = s["a_w"] * IRR * s["shgc"]
    q_int   = Q_INT_W_M2 * s["m2"]
    s.update(k_cond=k_cond, k_inf=k_inf, k_tot=k_tot,
             q_solar=q_sol, q_internal=q_int, q_gain=q_sol + q_int)

def row_physics(s, t_ext):
    dt          = max(0.0, t_ext - T_INT)
    load_env    = s["k_tot"] * dt
    load_total  = load_env + s["q_gain"]
    kwh_th_day  = load_total * s["h"] / 1000.0
    kwh_th_s    = kwh_th_day * SEASON_DAYS
    kwh_el_s    = kwh_th_s  / s["seer"]
    eur_s       = kwh_el_s  * PREZZO_LUCE
    return dict(
        t_ext=t_ext, dt=dt,
        load_env=load_env, load_gain=s["q_gain"], load_total=load_total,
        pct_gain=s["q_gain"] / load_total if load_total > 0 else 0,
        kwh_th_day=kwh_th_day, kwh_el_day=kwh_el_s / SEASON_DAYS,
        kwh_th_season=kwh_th_s, kwh_el_season=kwh_el_s, eur_season=eur_s,
    )

# Pre-compute all sweep data (T_ext +0..+8 from zone baseline)
STEPS = 9   # 0..8
sweep = {}  # (zone_key, sc_id, step) -> dict
for z in ZONES:
    for s in SC_DEF:
        base = row_physics(s, z["t_ext"])
        cum = 0.0
        for step in range(STEPS):
            r = row_physics(s, z["t_ext"] + step)
            r["step"] = step
            r["delta_kwh"] = r["kwh_el_season"] - base["kwh_el_season"] if step else None
            r["delta_eur"]  = r["eur_season"]   - base["eur_season"]    if step else None
            if step:
                cum += r["delta_eur"]
            r["progressivo"] = cum if step else None
            sweep[(z["key"], s["id"], step)] = r

# ── STYLE HELPERS ────────────────────────────────────────────────────────────
def _side(color="BBBBBB"): return Side(style="thin", color=color)
def tborder(color="BBBBBB"):
    s = _side(color); return Border(left=s, right=s, top=s, bottom=s)
def hborder():
    t = Side(style="medium", color="555555")
    b = Side(style="thin",   color="BBBBBB")
    return Border(left=t, right=t, top=t, bottom=t)
def fill(c): return PatternFill("solid", fgColor=c)
def font(bold=False, color="000000", size=9, italic=False):
    return Font(bold=bold, color=color, size=size, italic=italic, name="Calibri")
def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

# Palette
BLU_DARK  = "1B3A6B"
BLU_MED   = "2B5BA8"
BLU_LIGHT = "D4E4F7"
BLU_XLIT  = "EBF3FF"
ORG_DARK  = "BF360C"
ORG_MED   = "E64A19"
ORG_LIGHT = "FBE9E7"
ORG_XLIT  = "FFF3E0"
GRN_DARK  = "1B5E20"
GRN_MED   = "388E3C"
GRN_LIGHT = "E8F5E9"
TLB_DARK  = "01579B"
TLB_LIGHT = "E1F5FE"
YLW       = "FFFDE7"
GRY       = "F5F5F5"
WHT       = "FFFFFF"

SC_DARK  = {1: ORG_DARK,  2: TLB_DARK,  3: GRN_DARK}
SC_MED   = {1: ORG_MED,   2: "1976D2",  3: GRN_MED}
SC_LIGHT = {1: ORG_LIGHT, 2: TLB_LIGHT, 3: GRN_LIGHT}
SC_XLIT  = {1: ORG_XLIT,  2: "EBF5FF",  3: "F1F8E9"}

# Gradient: white → deep orange (9 stops for steps 0-8)
GRAD = ["FFFFFF","FFF3E0","FFE0B2","FFCC80","FFB74D","FFA726","FF9800","F57C00","E65100"]

# ── WORKBOOK ─────────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Italy"
ws.sheet_view.showGridLines = False

# Column widths (mirror heating xlsx spacing)
col_w = {
    "A": 2,   "B": 30,  "C": 13,  "D": 13,  "E": 13,  "F": 7,   "G": 40,
    "H": 2,   "I": 2,
    "J": 9,   "K": 7,   "L": 13,  "M": 13,  "N": 13,  "O": 8,
    "P": 10,  "Q": 10,  "R": 11,  "S": 11,  "T": 12,  "U": 13,  "V": 14,
    "W": 2,   "X": 2,
    "AA": 10, "AB": 14, "AC": 14, "AD": 14,
    "AE": 3,
    "AF": 10, "AG": 14, "AH": 14, "AI": 14,
}
for c, w in col_w.items():
    ws.column_dimensions[c].width = w

# ── HELPERS ──────────────────────────────────────────────────────────────────
def cell(row, col):
    if isinstance(col, int): col = get_column_letter(col)
    return ws[f"{col}{row}"]

def sc(row, col, value, f=None, fi=None, a=None, b=None, fmt=None):
    if isinstance(col, int): col = get_column_letter(col)
    c = ws[f"{col}{row}"]
    c.value = value
    if f:   c.font = f
    if fi:  c.fill = fi
    if a:   c.alignment = a
    if b:   c.border = b
    if fmt: c.number_format = fmt

def merge(r1, c1, r2, c2, val, f=None, fi=None, a=None, b=None):
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    c = ws.cell(r1, c1)
    c.value = val
    if f: c.font = f
    if fi: c.fill = fi
    if a: c.alignment = a
    if b: c.border = b

def col_n(letter):  # A→1, AA→27…
    return openpyxl.utils.column_index_from_string(letter)

# ── ROW 3: Attribution ────────────────────────────────────────────────────────
ws.row_dimensions[3].height = 16
sc(3, "B", "In caso di riproduzione dei seguenti dati, si prega di menzionare la fonte: https://www.papernest.it",
   f=font(italic=True, size=8, color="666666"),
   a=align("left"))

# ── ROW 7: Section banners ────────────────────────────────────────────────────
ws.row_dimensions[7].height = 24
merge(7, col_n("B"), 7, col_n("G"),
      "Parametri del modello",
      f=font(bold=True, color="FFFFFF", size=11),
      fi=fill(BLU_DARK), a=align("center","center"))
merge(7, col_n("J"), 7, col_n("V"),
      "Analisi termofisica per zona e scenario — ogni grado di temperatura esterna in più",
      f=font(bold=True, color="FFFFFF", size=11),
      fi=fill(BLU_DARK), a=align("center","center"))
merge(7, col_n("AA"), 7, col_n("AD"),
      "ZONA CALDA — €/stagione",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_DARK), a=align("center","center"))
merge(7, col_n("AF"), 7, col_n("AI"),
      "ZONA TEMPERATA — €/stagione",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_MED), a=align("center","center"))

# ── CONSTANTS BLOCK (B–G) ─────────────────────────────────────────────────────
# ── Energy prices header (R11) ───────────────────────────────────────────────
r = 11
ws.row_dimensions[r].height = 18
merge(r, col_n("B"), r, col_n("G"), "Prezzi energetici di riferimento",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_MED), a=align("left","center"))

r = 12
for col, val in [("B","Costante"),("C","Valore"),("G","Descrizione")]:
    sc(r, col, val, f=font(bold=True, color="FFFFFF", size=9),
       fi=fill(BLU_MED), a=align("center","center"), b=tborder())

r = 13
sc(r,"B","Prezzo elettricità (€/kWh)", f=font(size=9), fi=fill(BLU_XLIT), b=tborder())
sc(r,"C", PREZZO_LUCE, f=font(bold=True, size=10), fi=fill(YLW),
   a=align("center","center"), b=hborder(), fmt='0.0000')
sc(r,"G","Prezzo medio elettricità 2026, incl. imposte — Fonte: ARERA / Acquirente Unico",
   f=font(italic=True, size=8, color="444444"), b=tborder())

# ── Thermal parameters header (R16) ──────────────────────────────────────────
r = 16
ws.row_dimensions[r].height = 18
merge(r, col_n("B"), r, col_n("G"), "Parametri termici e fisici delle abitazioni",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_MED), a=align("left","center"))

r = 17
ws.row_dimensions[r].height = 30
hdr_cols = [("B","Costante"),("C","Scenario 1:\nCasa Vecchia"),
            ("D","Scenario 2:\nCasa Normale"),("E","Scenario 3:\nCasa Efficiente"),
            ("F","Unità"),("G","Descrizione")]
for col, val in hdr_cols:
    sc(r, col, val, f=font(bold=True, color="FFFFFF", size=9),
       fi=fill(BLU_MED), a=align("center","center",True), b=tborder())

param_data = [
    # name                          sc1    sc2    sc3    unit   fmt     description
    ("U medio involucro",           1.30,  0.90,  0.30, "W/m²K","0.00","Trasmittanza termica media dell'involucro (pareti+tetto+infissi)"),
    ("Superficie disperdente",       300,   150,   50,  "m²",   "0",   "Superficie totale a contatto con l'esterno"),
    ("K_cond (Conduzione)",          390,   135,   15,  "W/K",  "0.0", "Perdita per conduzione: U × A_disp"),
    ("ACH (Ricambi d'aria/ora)",     0.8,   0.6,   0.4, "vol/h","0.0", "Infiltrazioni: tenuta infissi e cassonetti delle tapparelle"),
    ("K_inf (Infiltrazione)",       102.8,  49.6,  14.7,"W/K",  "0.0", "Perdita per infiltrazioni: 0,34 × ACH × Volume interno"),
    ("K_tot = K_cond + K_inf",      492.8, 184.6,  29.7,"W/K",  "0.0", "Conduttanza totale involucro — parametro chiave"),
    ("Superficie vetrata",            22,    14,     5,  "m²",   "0",   "Finestre e superfici transparenti"),
    ("Fattore solare (SHGC)",        0.55,  0.45,  0.30, "-",   "0.00","Frazione di irraggiamento che penetra (vetro × schermature/tende)"),
    ("Q_solare (apporti sole)",     2662,  1386,   330, "W",    "0",   "Calore solare: vetrate × 220 W/m² × SHGC (sole estivo)"),
    ("Q_interni (apporti interni)",  560,   360,   160, "W",    "0",   "Persone + elettrodomestici + luci: 4 W/m² × superficie"),
    ("Q_apporti totali",            3222,  1746,   490, "W",    "0",   "Apporti gratuiti estivi — NON dipendono dal ΔT"),
    ("SEER (efficienza stagionale)",  2.6,   3.2,   8.5, "-",   "0.0", "Efficienza: A+++ SEER≥8,5 · vecchio EER≈2,6 (Fonte: ENEA)"),
    ("Ore utilizzo AC (giorno)",      10,     8,     6,  "h/g",  "0",   "Ore di condizionatore acceso (Fonte: ISTAT / stime d'uso)"),
    ("Superficie utile",             140,    90,    40,  "m²",   "0",   "Dimensione dell'abitazione"),
]

key_rows = {2, 5, 10, 11}  # K_cond, K_tot, Q_apporti, SEER — grassetto
for i, (name, v1, v2, v3, unit, fmt, desc) in enumerate(param_data):
    pr = 18 + i
    ws.row_dimensions[pr].height = 16
    is_key = i in key_rows
    bg = BLU_XLIT if i % 2 == 0 else GRY
    sc(pr,"B", name, f=font(bold=is_key, size=9), fi=fill(bg), b=tborder())
    for col_l, val, sc_id in [("C", v1, 1), ("D", v2, 2), ("E", v3, 3)]:
        cell_bg = SC_LIGHT[sc_id] if is_key else bg
        sc(pr, col_l, val, f=font(bold=is_key, size=9, color=SC_DARK[sc_id] if is_key else "222222"),
           fi=fill(cell_bg), a=align("center","center"), b=tborder(), fmt=fmt)
    sc(pr,"F", unit, f=font(italic=True, size=8, color="666666"),
       fi=fill(bg), a=align("center","center"), b=tborder())
    sc(pr,"G", desc, f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())

# ── Climate constants (R33–R41) ───────────────────────────────────────────────
r = 33
ws.row_dimensions[r].height = 18
merge(r, col_n("B"), r, col_n("G"), "Costanti climatiche e stagionali",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_MED), a=align("left","center"))

r = 34
ws.row_dimensions[r].height = 16
for col, val in [("B","Costante"),("C","Zona calda"),("D","Zona temperata"),("F","Unità"),("G","Descrizione")]:
    sc(r, col, val, f=font(bold=True, color="FFFFFF", size=9),
       fi=fill(BLU_MED), a=align("center","center"), b=tborder())

climate = [
    ("T esterna (ore di AC)",      "34°C",    "31°C",    "°C",       "Temperatura media della giornata estiva calda, ore di AC acceso"),
    ("T interna (setpoint comfort)","26°C",    "26°C",    "°C",       "Temperatura target del termostato (comfort estivo raccomandato)"),
    ("ΔT baseline",                 "8°C",     "5°C",     "°C",       "T_esterna − T_interna (salto termico base per zona)"),
    ("Stagione raffrescamento",     "93 giorni","93 giorni","giorni",  "15 giugno – 15 settembre (D.P.R. 74/2013 adattato al fresco)"),
    ("Irraggiamento vetrate",       "220 W/m²","220 W/m²","W/m²",     "Media irraggiamento sulle vetrate nelle ore di funzionamento AC"),
    ("Apporti interni specifici",   "4 W/m²",  "4 W/m²",  "W/m²",    "Persone + elettrodomestici + luci (standard residenziale UNI)"),
    ("Capacità termica aria",       "0,34 Wh/(m³·K)","0,34 Wh/(m³·K)","costante","ρ·c dell'aria secca (costante fisica, UNI/ISO 13789)"),
]
for i, (name, vc, vt, unit, desc) in enumerate(climate):
    pr = 35 + i
    ws.row_dimensions[pr].height = 16
    bg = WHT if i % 2 == 0 else GRY
    sc(pr,"B", name, f=font(size=9), fi=fill(bg), b=tborder())
    sc(pr,"C", vc, f=font(bold=True, size=9), fi=fill(ORG_XLIT),
       a=align("center","center"), b=tborder())
    sc(pr,"D", vt, f=font(bold=True, size=9), fi=fill(BLU_XLIT),
       a=align("center","center"), b=tborder())
    sc(pr,"F", unit, f=font(italic=True, size=8, color="666666"),
       fi=fill(bg), a=align("center","center"), b=tborder())
    sc(pr,"G", desc, f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())

# ── SWEEP TABLES (J–V) ────────────────────────────────────────────────────────
# Columns (J=10 … V=22):
# J  K   L              M        N          O          P           Q           R          S         T             U                  V
# T  ΔT  Carico env(W)  Apporti  Totale(W)  %apporti   kWh th/g   kWh el/g   kWh el/s   €/stag    Δ kWh vs base  Δ€ vs base        Δ€ progressivo

SCOL = ["J","K","L","M","N","O","P","Q","R","S","T","U","V"]
SHDRS = [
    "T\nesterna\n(°C)", "ΔT\n(°C)", "Carico\ninvolucro\n(W)", "Apporti\ngratuiti\n(W)",
    "Carico\ntotale\n(W)", "% apporti\nsu totale", "kWh\ntermici\n/giorno",
    "kWh el.\n/giorno", "kWh el.\n/stagione", "€\n/stagione",
    "Sovracon.\nkWh vs\nbaseline", "Incremento\nfattura €\nvs baseline", "Incremento\nprogressivo\naccumulato €",
]
SFMTS = [
    "0","0","0","0","0","0.0%","0.00","0.00","0.0","#,##0.0",
    "0.0","#,##0.0","#,##0.0",
]

r_sweep = 11  # sweep tables start at row 11

for z_idx, z in enumerate(ZONES):
    if z_idx > 0:
        r_sweep += 2  # gap between zones

    # Zone banner
    ws.row_dimensions[r_sweep].height = 22
    merge(r_sweep, col_n("J"), r_sweep, col_n("V"),
          f"{'🔴 ' if z['key']=='calda' else '🔵 '}{z['label']} — T esterna baseline: {z['t_ext']}°C  |  Setpoint interno: {T_INT}°C  |  Stagione: {SEASON_DAYS} giorni",
          f=font(bold=True, color="FFFFFF", size=10),
          fi=fill(ORG_DARK if z["key"]=="calda" else TLB_DARK),
          a=align("center","center"))

    r_sweep += 1

    for s in SC_DEF:
        sc_id = s["id"]
        rows = [sweep[(z["key"], sc_id, step)] for step in range(STEPS)]
        base = rows[0]

        # Scenario banner
        ws.row_dimensions[r_sweep].height = 22
        info = (f"Scenario {sc_id}: {s['short']}  |  {s['full']}  |  "
                f"SEER {s['seer']}  ·  K_tot {s['k_tot']:.0f} W/K  ·  "
                f"Q_apporti {s['q_gain']:.0f} W  ·  {s['h']} ore AC/giorno")
        merge(r_sweep, col_n("J"), r_sweep, col_n("V"), info,
              f=font(bold=True, color="FFFFFF", size=9),
              fi=fill(SC_DARK[sc_id]), a=align("left","center"))
        r_sweep += 1

        # Column headers
        ws.row_dimensions[r_sweep].height = 48
        for c_letter, hdr in zip(SCOL, SHDRS):
            sc(r_sweep, c_letter, hdr,
               f=font(bold=True, color="FFFFFF", size=8),
               fi=fill(SC_MED[sc_id]),
               a=align("center","center",True), b=tborder())
        r_sweep += 1

        # Data rows
        for d in rows:
            step = d["step"]
            ws.row_dimensions[r_sweep].height = 16
            prog_bg = GRAD[step]
            row_bg  = SC_XLIT[sc_id] if step > 0 else WHT

            vals = [
                d["t_ext"], d["dt"],
                d["load_env"], d["load_gain"], d["load_total"],
                d["pct_gain"],
                d["kwh_th_day"], d["kwh_el_day"],
                d["kwh_el_season"], d["eur_season"],
                d["delta_kwh"], d["delta_eur"], d["progressivo"],
            ]
            for ci, (clet, val, fmt) in enumerate(zip(SCOL, vals, SFMTS)):
                is_incr = ci >= 10
                is_none = val is None
                bg    = prog_bg if is_incr else row_bg
                bold  = is_incr and step >= 4 and not is_none
                col_f = font(bold=bold, size=9,
                             color=SC_DARK[sc_id] if (is_incr and step > 0) else
                                   ("888888" if is_none else "222222"))
                display = "—" if is_none else val
                sc(r_sweep, clet, display,
                   f=col_f, fi=fill(bg),
                   a=align("right" if ci >= 2 else "center","center"),
                   b=tborder(), fmt=None if is_none else fmt)
            r_sweep += 1

        r_sweep += 1  # blank row between scenarios

# ── SUMMARY RESULTS BLOCKS (AA–AI) ───────────────────────────────────────────
# Two blocks side by side (or stacked):
# AA: T_ext offset  AB–AD: €/stagione sc1/2/3  AF: T_ext offset  AG–AI: incr progressivo sc1/2/3
# One block per zone, stacked vertically at rows 8 onward

rr = 8  # summary starts at row 8 (right columns)

for z_idx, z in enumerate(ZONES):
    if z_idx > 0:
        rr += 2  # gap

    # Zone headers
    ws.row_dimensions[rr].height = 20
    merge(rr, col_n("AA"), rr, col_n("AD"),
          f"{z['label']} — €/stagione per scenario",
          f=font(bold=True, color="FFFFFF", size=10),
          fi=fill(ORG_DARK if z["key"]=="calda" else TLB_DARK),
          a=align("center","center"))
    merge(rr, col_n("AF"), rr, col_n("AI"),
          f"{z['label']} — Incremento progressivo accumulato (€)",
          f=font(bold=True, color="FFFFFF", size=10),
          fi=fill(ORG_DARK if z["key"]=="calda" else TLB_DARK),
          a=align("center","center"))
    rr += 1

    # Column headers
    ws.row_dimensions[rr].height = 32
    sc(rr,"AA","T esterna\n(offset °C)",
       f=font(bold=True, color="FFFFFF", size=9),
       fi=fill(BLU_MED), a=align("center","center",True), b=tborder())
    sc(rr,"AF","T esterna\n(offset °C)",
       f=font(bold=True, color="FFFFFF", size=9),
       fi=fill(BLU_MED), a=align("center","center",True), b=tborder())
    for ci, s in enumerate(SC_DEF):
        for col_letter in [get_column_letter(col_n("AB")+ci), get_column_letter(col_n("AG")+ci)]:
            sc(rr, col_letter,
               f"Sc.{s['id']}: {s['short']}",
               f=font(bold=True, color="FFFFFF", size=9),
               fi=fill(SC_DARK[s["id"]]),
               a=align("center","center",True), b=tborder())
    rr += 1

    # Data rows per step
    for step in range(STEPS):
        ws.row_dimensions[rr].height = 16
        prog_bg = GRAD[step]
        t_offset_label = f"Baseline ({z['t_ext']}°C)" if step == 0 else f"+{step}°C  ({z['t_ext']+step}°C)"

        sc(rr,"AA", t_offset_label,
           f=font(bold=(step==0), size=9), fi=fill(BLU_XLIT if step==0 else WHT),
           a=align("left","center"), b=tborder())
        sc(rr,"AF", t_offset_label,
           f=font(bold=(step==0), size=9), fi=fill(BLU_XLIT if step==0 else WHT),
           a=align("left","center"), b=tborder())

        for ci, s in enumerate(SC_DEF):
            d = sweep[(z["key"], s["id"], step)]
            eur_col   = get_column_letter(col_n("AB") + ci)
            prog_col  = get_column_letter(col_n("AG") + ci)
            prog_val  = d["progressivo"]
            bold_f = step >= 4

            sc(rr, eur_col, d["eur_season"],
               f=font(bold=bold_f, size=10, color=SC_DARK[s["id"]] if step > 3 else "222222"),
               fi=fill(prog_bg),
               a=align("right","center"), b=hborder(), fmt="#,##0.0 €")

            sc(rr, prog_col, "—" if prog_val is None else prog_val,
               f=font(bold=bold_f, size=10, color=SC_DARK[s["id"]] if step > 0 else "888888"),
               fi=fill(prog_bg),
               a=align("right","center"), b=hborder(),
               fmt=None if prog_val is None else "+#,##0.0 €;-#,##0.0 €")

        rr += 1

    rr += 1  # blank between zones

# ── SECOND SUMMARY BLOCK: costo per grado (involucro) ────────────────────────
# Below the first summary: shows €/°C of ΔT = physics-derived, zone-independent
rr += 1
ws.row_dimensions[rr].height = 22
merge(rr, col_n("AA"), rr, col_n("AI"),
      "Costo marginale per +1°C di ΔT (involucro) — identico per zona calda e temperata (solo K_tot conta)",
      f=font(bold=True, color="FFFFFF", size=10),
      fi=fill(BLU_DARK), a=align("center","center"))
rr += 1

ws.row_dimensions[rr].height = 30
sc(rr,"AA","Casa",
   f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED),
   a=align("center","center",True), b=tborder())
for ci, hdr in enumerate(["€/°C (tutto stagione)","€ per +2°C","€ per +3°C","€ per +4°C","€ per +5°C"]):
    sc(rr, get_column_letter(col_n("AB")+ci), hdr,
       f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED),
       a=align("center","center",True), b=tborder())
rr += 1

for s in SC_DEF:
    ws.row_dimensions[rr].height = 18
    # €/°C = K_tot * h * season_days / 1000 / SEER * tariff
    eur_per_deg = s["k_tot"] * s["h"] * SEASON_DAYS / 1000.0 / s["seer"] * PREZZO_LUCE
    sc(rr,"AA", f"Scenario {s['id']}: {s['short']} ({s['full']})",
       f=font(bold=True, size=9, color=SC_DARK[s["id"]]),
       fi=fill(SC_LIGHT[s["id"]]), b=tborder())
    for ci, delta_t in enumerate([1, 2, 3, 4, 5]):
        val = eur_per_deg * delta_t
        sc(rr, get_column_letter(col_n("AB")+ci), val,
           f=font(bold=(delta_t>=3), size=10, color=SC_DARK[s["id"]]),
           fi=fill(GRAD[delta_t+2]),
           a=align("right","center"), b=hborder(), fmt="#,##0.0 €")
    rr += 1

# ── FORMULA EXPLANATION BOX ───────────────────────────────────────────────────
rr += 1
ws.row_dimensions[rr].height = 18
merge(rr, col_n("AA"), rr, col_n("AI"),
      "Come si calcola: Carico (W) = K_tot × ΔT  +  Q_apporti     →    kWh termici = Carico × ore × giorni / 1000    →    kWh elettrici = kWh termici / SEER    →    € = kWh el. × 0,3024 €/kWh",
      f=font(italic=True, size=8, color="333333"), fi=fill(YLW),
      a=align("center","center"))
rr += 1
ws.row_dimensions[rr].height = 18
merge(rr, col_n("AA"), rr, col_n("AI"),
      "Nota: gli apporti gratuiti (Q_apporti = sole + interni) NON dipendono dal ΔT — sono costanti per casa. "
      "Il costo marginale di +1°C è solo involucro (K_tot × 1°C × ore × giorni / SEER × tariffa).",
      f=font(italic=True, size=8, color="333333"), fi=fill(YLW),
      a=align("center","center"))
rr += 1
ws.row_dimensions[rr].height = 18
merge(rr, col_n("AA"), rr, col_n("AI"),
      "Fonti: ARERA (prezzo luce) · ENEA/etichetta EU (SEER) · ISTAT (famiglie, ore utilizzo) · UNI/ISO 13789 (trasmittanze, 0,34 Wh/(m³·K)) · GME (fasce orarie) · Eurostat nrg_chdd_a (CDD). Dati al 2 giugno 2026.",
      f=font(italic=True, size=8, color="444444"), fi=fill(GRY),
      a=align("center","center"))

# ── FREEZE PANES & ZOOM ───────────────────────────────────────────────────────
ws.freeze_panes = "J12"
ws.sheet_view.zoomScale = 90

# ── SAVE ──────────────────────────────────────────────────────────────────────
wb.save(OUT)
print(f"OK → {OUT}")
print(f"     {rr} rows used, {r_sweep} sweep rows, {len(ZONES)*len(SC_DEF)*STEPS} data cells in sweep")
