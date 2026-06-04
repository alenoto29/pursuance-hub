"""Generate FoglioDiCalcolo_ChampionsB2026_Papernest.xlsx.

Angolo B, Finale Champions League: tablet / laptop device model.
Iron rule: analysis values are read from numbers.json or deterministically derived
from values present in numbers.json (W, durations, tariffs).
"""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


HERE = Path(__file__).resolve().parent
NUMBERS_PATH = HERE / "numbers.json"
OUT = HERE / "FoglioDiCalcolo_ChampionsB2026_Papernest.xlsx"


def load_numbers() -> dict:
    data = json.loads(NUMBERS_PATH.read_text(encoding="utf-8"))
    for key in ("constants", "angle_b_devices", "angle_b_comparisons", "angle_a_tv"):
        if key not in data:
            raise KeyError(f"numbers.json missing required key: {key}")
    return data


N = load_numbers()
C = N["constants"]
DEVICES = N["angle_b_devices"]
COMPARISONS = N["angle_b_comparisons"]
TV43 = next((d for d in N["angle_a_tv"] if d["id"] == "tv43_a"), None)
if TV43 is None:
    raise KeyError("numbers.json missing angle_a_tv device id tv43_a")


# Style helpers mirror consumo-condizionatori/build_xlsx.py.
def _side(color="BBBBBB"):
    return Side(style="thin", color=color)


def tborder(color="BBBBBB"):
    s = _side(color)
    return Border(left=s, right=s, top=s, bottom=s)


def hborder():
    top = Side(style="medium", color="555555")
    bot = Side(style="thin", color="BBBBBB")
    return Border(left=top, right=top, top=top, bottom=bot)


def fill(color):
    return PatternFill("solid", fgColor=color)


def font(bold=False, color="000000", size=9, italic=False):
    return Font(bold=bold, color=color, size=size, italic=italic, name="Calibri")


def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)


def col_n(letter):
    return openpyxl.utils.column_index_from_string(letter)


def eur(value, digits=4):
    return round(float(value), digits)


def kwh_for_duration(device, duration_key):
    """Return kWh / EUR flat / EUR F2 for one duration.

    Existing model outputs are read directly from numbers.json. The only derived
    duration is match_only, using W and match_duration_h from numbers.json.
    """
    if duration_key == "match_only":
        kwh = round(float(device["w"]) / 1000.0 * float(C["match_duration_h"]), 4)
        return {
            "kwh": kwh,
            "eur_flat": eur(kwh * C["tariff_flat_eur_kwh"]),
            "eur_f2": eur(kwh * C["tariff_f2_eur_kwh"]),
        }
    if duration_key == "full_viewing":
        return device["full_viewing"]
    if duration_key == "final":
        return device["final"]
    if duration_key == "season_8":
        return device["season_8"]
    if duration_key == "season_13":
        return device["season_13"]
    raise KeyError(duration_key)


DURATIONS = [
    ("match_only", "Solo match", C["match_duration_h"], "90' + HT + recupero"),
    ("full_viewing", "Serata tipo", C["full_viewing_h"], "pre + gara + post"),
    ("final", "Finale", C["final_viewing_h"], "sabato ore 21:00, fascia F2"),
    (
        "season_8",
        "Stagione 8",
        C["full_viewing_h"] * C["season_matches_avg"],
        f"{C['season_matches_avg']} partite x serata tipo",
    ),
    (
        "season_13",
        "Stagione 13",
        C["full_viewing_h"] * C["season_matches_hardcore"],
        f"{C['season_matches_hardcore']} partite x serata tipo",
    ),
]

DEVICE_DARK = {
    "tablet_10": "1B5E20",
    "laptop_ultra": "01579B",
    "laptop_std": "6A1B9A",
    "laptop_gaming": "BF360C",
}
DEVICE_MED = {
    "tablet_10": "388E3C",
    "laptop_ultra": "1976D2",
    "laptop_std": "8E24AA",
    "laptop_gaming": "E64A19",
}
DEVICE_LIGHT = {
    "tablet_10": "E8F5E9",
    "laptop_ultra": "E1F5FE",
    "laptop_std": "F3E5F5",
    "laptop_gaming": "FBE9E7",
}
DEVICE_XLIT = {
    "tablet_10": "F1F8E9",
    "laptop_ultra": "EBF5FF",
    "laptop_std": "F8EFFA",
    "laptop_gaming": "FFF3E0",
}

BLU_DARK = "1B3A6B"
BLU_MED = "2B5BA8"
BLU_XLIT = "EBF3FF"
GRY = "F5F5F5"
WHT = "FFFFFF"
YLW = "FFFDE7"
TEAL = "E0F7FA"


wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Champions B"
ws.sheet_view.showGridLines = False

for column, width in {
    "A": 2,
    "B": 30,
    "C": 13,
    "D": 13,
    "E": 14,
    "F": 13,
    "G": 46,
    "H": 2,
    "I": 2,
    "J": 24,
    "K": 13,
    "L": 12,
    "M": 12,
    "N": 12,
    "O": 12,
    "P": 13,
    "Q": 16,
    "R": 2,
    "S": 2,
    "T": 30,
    "U": 13,
    "V": 13,
    "W": 13,
    "X": 13,
    "Y": 16,
    "Z": 2,
    "AA": 28,
    "AB": 15,
    "AC": 15,
    "AD": 15,
    "AE": 15,
    "AF": 2,
}.items():
    ws.column_dimensions[column].width = width


def sc(row, col, value, f=None, fi=None, a=None, b=None, fmt=None):
    if isinstance(col, int):
        col = get_column_letter(col)
    cell = ws[f"{col}{row}"]
    cell.value = value
    if f:
        cell.font = f
    if fi:
        cell.fill = fi
    if a:
        cell.alignment = a
    if b:
        cell.border = b
    if fmt:
        cell.number_format = fmt
    return cell


def merge(r1, c1, r2, c2, value, f=None, fi=None, a=None, b=None):
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    cell = ws.cell(r1, c1)
    cell.value = value
    if f:
        cell.font = f
    if fi:
        cell.fill = fi
    if a:
        cell.alignment = a
    if b:
        cell.border = b
    return cell


# Attribution.
ws.row_dimensions[3].height = 16
sc(
    3,
    "B",
    "In caso di riproduzione dei seguenti dati, si prega di menzionare la fonte: https://www.papernest.it",
    f=font(italic=True, size=8, color="666666"),
    a=align("left"),
)

# Section banners.
ws.row_dimensions[7].height = 24
merge(
    7,
    col_n("B"),
    7,
    col_n("G"),
    "Parametri del modello",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("J"),
    7,
    col_n("Q"),
    "Sweep principale — dispositivo x durata",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("T"),
    7,
    col_n("Y"),
    "Sintesi e confronti",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("AA"),
    7,
    col_n("AE"),
    "Formula box",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_MED),
    a=align("center"),
)


# Constants block.
r = 11
merge(
    r,
    col_n("B"),
    r,
    col_n("G"),
    "Costanti energetiche e stime HH",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(BLU_MED),
    a=align("left"),
)
r += 1
for col, val in [("B", "Costante"), ("C", "Valore"), ("D", "Unita"), ("G", "Descrizione")]:
    sc(r, col, val, f=font(bold=True, color="FFFFFF"), fi=fill(BLU_MED), a=align("center", wrap=True), b=tborder())

constant_rows = [
    ("Tariffa flat", C["tariff_flat_eur_kwh"], "€/kWh", "Prezzo elettricita famiglia tipo, ARERA 2026", "0.0000"),
    ("Tariffa F2 sera", C["tariff_f2_eur_kwh"], "€/kWh", "Tariffa flat + premium retail F2", "0.0000"),
    ("Premium F2 retail", C["f2_premium_eur_kwh"], "€/kWh", "Delta retail F2 vs flat", "0.0000"),
    ("PUN F1", C["pun_f1_eur_kwh"], "€/kWh", "GME maggio 2026, fascia giorno", "0.00000"),
    ("PUN F2", C["pun_f2_eur_kwh"], "€/kWh", "GME maggio 2026, sera/sabato/festivi", "0.00000"),
    ("Famiglie Italia", C["households_it_m"], "mln", "Stima ISTAT in numbers.json", "0.0"),
    ("Famiglie con TV", C["families_tv_m"], "mln", "Penetrazione TV applicata in compute_run.py", "0.00"),
    ("Finale senza IT", C["final_viewers_no_it_m"], "mln HH", "Scenario audience conservativo", "0.0"),
    ("Finale con IT", C["final_viewers_with_it_m"], "mln HH", "Scenario audience con squadra italiana", "0.0"),
    ("Stagione viewers", C["season_viewers_m"], "mln HH", "HH che guardano almeno una partita", "0.0"),
]
r += 1
for i, (name, value, unit, desc, fmt) in enumerate(constant_rows):
    bg = BLU_XLIT if i % 2 == 0 else GRY
    sc(r, "B", name, f=font(bold=i < 5), fi=fill(bg), b=tborder())
    sc(r, "C", value, f=font(bold=i < 5), fi=fill(YLW if i < 5 else bg), a=align("center"), b=hborder(), fmt=fmt)
    sc(r, "D", unit, f=font(italic=True, size=8, color="666666"), fi=fill(bg), a=align("center"), b=tborder())
    sc(r, "G", desc, f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())
    r += 1


# Device parameters.
r += 2
merge(
    r,
    col_n("B"),
    r,
    col_n("G"),
    "Parametri dispositivi portatili",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(BLU_MED),
    a=align("left"),
)
r += 1
for col, val in [("B", "Dispositivo"), ("C", "W"), ("D", "kWh serata"), ("E", "kWh stagione 8"), ("G", "Fonte tecnica")]:
    sc(r, col, val, f=font(bold=True, color="FFFFFF"), fi=fill(BLU_MED), a=align("center", wrap=True), b=tborder())
r += 1
for i, device in enumerate(DEVICES):
    did = device["id"]
    bg = DEVICE_LIGHT[did]
    ws.row_dimensions[r].height = 32
    sc(r, "B", device["name"], f=font(bold=True, color=DEVICE_DARK[did]), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    sc(r, "C", device["w"], f=font(bold=True, color=DEVICE_DARK[did], size=10), fi=fill(bg), a=align("center"), b=hborder(), fmt="0")
    sc(r, "D", device["full_viewing"]["kwh"], f=font(bold=True), fi=fill(bg), a=align("center"), b=hborder(), fmt="0.000")
    sc(r, "E", device["season_8"]["kwh"], f=font(bold=True), fi=fill(bg), a=align("center"), b=hborder(), fmt="0.000")
    sc(r, "G", device["source_note"], f=font(italic=True, size=8, color="444444"), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    r += 1


# Main sweep.
sweep_header_row = 11
headers = ["Dispositivo", "Durata", "Ore", "W", "kWh", "€ flat", "€ F2", "x vs tablet"]
for col, hdr in zip(["J", "K", "L", "M", "N", "O", "P", "Q"], headers):
    sc(
        sweep_header_row,
        col,
        hdr,
        f=font(bold=True, color="FFFFFF", size=9),
        fi=fill(BLU_MED),
        a=align("center", wrap=True),
        b=tborder(),
    )

baseline_by_duration = {
    key: kwh_for_duration(DEVICES[0], key)["kwh"]
    for key, _, _, _ in DURATIONS
}

r = sweep_header_row + 1
for device in DEVICES:
    did = device["id"]
    for duration_key, duration_label, hours, note in DURATIONS:
        rec = kwh_for_duration(device, duration_key)
        baseline = baseline_by_duration[duration_key]
        multiplier = round(float(rec["kwh"]) / float(baseline), 1)
        bg = DEVICE_XLIT[did] if duration_key != "season_8" else DEVICE_LIGHT[did]
        ws.row_dimensions[r].height = 20
        sc(r, "J", device["name"], f=font(bold=duration_key == "season_8", color=DEVICE_DARK[did]), fi=fill(bg), a=align("left", wrap=True), b=tborder())
        sc(r, "K", duration_label, f=font(bold=True, color=DEVICE_DARK[did]), fi=fill(bg), a=align("center"), b=tborder())
        sc(r, "L", hours, f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.000")
        sc(r, "M", device["w"], f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0")
        sc(r, "N", rec["kwh"], f=font(bold=duration_key == "season_8", size=10), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.0000")
        sc(r, "O", rec["eur_flat"], f=font(size=9), fi=fill(bg), a=align("right"), b=hborder(), fmt='€#,##0.0000')
        sc(r, "P", rec["eur_f2"], f=font(size=9), fi=fill(bg), a=align("right"), b=hborder(), fmt='€#,##0.0000')
        sc(r, "Q", multiplier, f=font(bold=multiplier > 10, color=DEVICE_DARK[did]), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.0x")
        r += 1
    r += 1


# Direct comparison block.
r = 11
merge(
    r,
    col_n("T"),
    r,
    col_n("Y"),
    "Confronto diretto — stagione 8 partite",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(BLU_MED),
    a=align("left"),
)
r += 1
for col, hdr in [("T", "Scenario"), ("U", "kWh"), ("V", "€ flat"), ("W", "€ F2"), ("X", "x vs tablet"), ("Y", "Nota")]:
    sc(r, col, hdr, f=font(bold=True, color="FFFFFF"), fi=fill(BLU_MED), a=align("center", wrap=True), b=tborder())

tablet = DEVICES[0]
gaming = next(d for d in DEVICES if d["id"] == "laptop_gaming")
comparison_rows = [
    (
        "Tablet 10\"",
        tablet["season_8"]["kwh"],
        tablet["season_8"]["eur_flat"],
        tablet["season_8"]["eur_f2"],
        1.0,
        "Baseline portatile",
        DEVICE_LIGHT["tablet_10"],
        DEVICE_DARK["tablet_10"],
    ),
    (
        "TV 43\" smart LED classe A",
        TV43["season_8"]["kwh"],
        TV43["season_8"]["eur_flat"],
        TV43["season_8"]["eur_f2"],
        round(float(TV43["season_8"]["kwh"]) / float(tablet["season_8"]["kwh"]), 1),
        f"Gaming vs TV: x{COMPARISONS['gaming_vs_tv43a']['multiplier']}",
        TEAL,
        BLU_DARK,
    ),
    (
        "Laptop gaming 15\"",
        gaming["season_8"]["kwh"],
        gaming["season_8"]["eur_flat"],
        gaming["season_8"]["eur_f2"],
        COMPARISONS["gaming_vs_tablet"]["multiplier"],
        f"Delta vs TV: €{COMPARISONS['gaming_vs_tv43a']['delta_eur_season8']:.4f}",
        DEVICE_LIGHT["laptop_gaming"],
        DEVICE_DARK["laptop_gaming"],
    ),
]
r += 1
for scenario, kwh, flat, f2, mult, note, bg, dark in comparison_rows:
    sc(r, "T", scenario, f=font(bold=True, color=dark), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    sc(r, "U", kwh, f=font(bold=True, color=dark), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.000")
    sc(r, "V", flat, f=font(bold=True, color=dark), fi=fill(bg), a=align("right"), b=hborder(), fmt='€#,##0.0000')
    sc(r, "W", f2, f=font(size=9), fi=fill(bg), a=align("right"), b=hborder(), fmt='€#,##0.0000')
    sc(r, "X", mult, f=font(bold=True, color=dark), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.0x")
    sc(r, "Y", note, f=font(italic=True, size=8, color="444444"), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    r += 1


# Appliance equivalences.
r += 2
merge(
    r,
    col_n("T"),
    r,
    col_n("Y"),
    "Equivalenze elettrodomestici — stagione 8 partite",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(BLU_MED),
    a=align("left"),
)
r += 1
appliance_names = list(DEVICES[0]["appliance_equiv_season8"].keys())
equiv_headers = ["Dispositivo", "kWh stagione"] + [name.split(" (")[0] for name in appliance_names]
for idx, hdr in enumerate(equiv_headers):
    col = get_column_letter(col_n("T") + idx)
    sc(r, col, hdr, f=font(bold=True, color="FFFFFF", size=8), fi=fill(BLU_MED), a=align("center", wrap=True), b=tborder())
r += 1
for device in DEVICES:
    did = device["id"]
    bg = DEVICE_LIGHT[did]
    sc(r, "T", device["name"], f=font(bold=True, color=DEVICE_DARK[did]), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    sc(r, "U", device["season_8"]["kwh"], f=font(bold=True, color=DEVICE_DARK[did]), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.000")
    for idx, app in enumerate(appliance_names, start=2):
        col = get_column_letter(col_n("T") + idx)
        sc(r, col, device["appliance_equiv_season8"][app], f=font(size=9), fi=fill(bg), a=align("right"), b=hborder(), fmt="0.00")
    r += 1


# National switch block.
r += 2
switch = COMPARISONS["national_switch_gaming_to_tablet"]
merge(
    r,
    col_n("T"),
    r,
    col_n("Y"),
    "Se 1M italiani passassero da gaming laptop a tablet",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(DEVICE_DARK["laptop_gaming"]),
    a=align("left"),
)
r += 1
switch_rows = [
    ("HH coinvolti", switch["households_m"], "mln", "Scenario in numbers.json", "0.0"),
    ("Delta kWh stagionale", switch["delta_kwh_season"], "kWh", "Gaming stagione 8 - tablet stagione 8, x HH", "#,##0"),
    ("Delta € stagionale", switch["delta_eur_season"], "€", "Risparmio economico aggregato", '€#,##0'),
    ("Delta € per HH", COMPARISONS["gaming_vs_tablet"]["delta_eur_season8"], "€/HH", "Dato comparison gaming_vs_tablet", '€#,##0.0000'),
]
for label, value, unit, note, fmt in switch_rows:
    sc(r, "T", label, f=font(bold=True), fi=fill(YLW), b=tborder())
    sc(r, "U", value, f=font(bold=True, color=DEVICE_DARK["laptop_gaming"], size=11), fi=fill(YLW), a=align("right"), b=hborder(), fmt=fmt)
    sc(r, "V", unit, f=font(italic=True, size=8), fi=fill(YLW), a=align("center"), b=tborder())
    merge(r, col_n("W"), r, col_n("Y"), note, f=font(italic=True, size=8, color="444444"), fi=fill(YLW), a=align("left", wrap=True), b=tborder())
    r += 1


# Formula box.
r = 11
formula_rows = [
    ("Modello", "appliance bottom-up: W x h = kWh x tariffa"),
    ("kWh", "Potenza dispositivo [W] / 1000 x ore di visione [h]"),
    ("€ flat", "kWh x constants.tariff_flat_eur_kwh"),
    ("€ F2", "kWh x constants.tariff_f2_eur_kwh"),
    ("Stagione 8", "full_viewing.kwh x constants.season_matches_avg"),
    ("Moltiplicatore", "kWh dispositivo / kWh tablet nella stessa durata"),
    ("Switch 1M HH", "(kWh gaming stagione 8 - kWh tablet stagione 8) x households"),
    ("Fonte numeri", "numbers.json: constants, angle_b_devices, angle_b_comparisons"),
]
for i, (label, formula) in enumerate(formula_rows):
    bg = YLW if i < 7 else GRY
    sc(r, "AA", label, f=font(bold=True, color=BLU_DARK), fi=fill(bg), b=tborder())
    merge(r, col_n("AB"), r, col_n("AE"), formula, f=font(italic=True, size=8, color="333333"), fi=fill(bg), a=align("left", wrap=True), b=tborder())
    r += 1

r += 2
merge(
    r,
    col_n("AA"),
    r,
    col_n("AE"),
    "Quality gate",
    f=font(bold=True, color="FFFFFF", size=10),
    fi=fill(BLU_MED),
    a=align("left"),
)
r += 1
for label, value in [
    ("Device rows", len(DEVICES)),
    ("Sweep rows", len(DEVICES) * len(DURATIONS)),
    ("Baseline tablet season kWh", tablet["season_8"]["kwh"]),
    ("Gaming/tablet multiplier", COMPARISONS["gaming_vs_tablet"]["multiplier"]),
]:
    sc(r, "AA", label, f=font(bold=True), fi=fill(BLU_XLIT), b=tborder())
    merge(r, col_n("AB"), r, col_n("AE"), value, f=font(bold=True, color=BLU_DARK), fi=fill(BLU_XLIT), a=align("right"), b=hborder())
    r += 1


ws.freeze_panes = "J12"
ws.sheet_view.zoomScale = 90
wb.save(OUT)
print(f"OK -> {OUT}")
print(f"     {len(DEVICES)} devices, {len(DURATIONS)} durations, {len(DEVICES) * len(DURATIONS)} sweep rows")
