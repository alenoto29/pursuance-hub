"""Generate FoglioDiCalcolo_ChampionsA2026_Papernest.xlsx.

Style reference: consumo-condizionatori/build_xlsx.py.
Data rule: analytical numbers come only from numbers.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
OUT = HERE / "FoglioDiCalcolo_ChampionsA2026_Papernest.xlsx"
NUMBERS = HERE / "numbers.json"


def _side(color="BBBBBB"):
    return Side(style="thin", color=color)


def tborder(color="BBBBBB"):
    s = _side(color)
    return Border(left=s, right=s, top=s, bottom=s)


def hborder():
    t = Side(style="medium", color="555555")
    b = Side(style="thin", color="BBBBBB")
    return Border(left=t, right=t, top=t, bottom=t)


def fill(c):
    return PatternFill("solid", fgColor=c)


def font(bold=False, color="000000", size=9, italic=False):
    return Font(bold=bold, color=color, size=size, italic=italic, name="Calibri")


def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)


# Same core palette as consumo-condizionatori/build_xlsx.py.
BLU_DARK = "1B3A6B"
BLU_MED = "2B5BA8"
BLU_LIGHT = "D4E4F7"
BLU_XLIT = "EBF3FF"
ORG_DARK = "BF360C"
ORG_MED = "E64A19"
ORG_LIGHT = "FBE9E7"
ORG_XLIT = "FFF3E0"
GRN_DARK = "1B5E20"
GRN_MED = "388E3C"
GRN_LIGHT = "E8F5E9"
TLB_DARK = "01579B"
TLB_LIGHT = "E1F5FE"
YLW = "FFFDE7"
GRY = "F5F5F5"
WHT = "FFFFFF"

PROFILE_DARK = {
    "tv43_a": GRN_DARK,
    "tv55_c": TLB_DARK,
    "tv65_f_soundbar": ORG_DARK,
}
PROFILE_MED = {
    "tv43_a": GRN_MED,
    "tv55_c": "1976D2",
    "tv65_f_soundbar": ORG_MED,
}
PROFILE_LIGHT = {
    "tv43_a": GRN_LIGHT,
    "tv55_c": TLB_LIGHT,
    "tv65_f_soundbar": ORG_LIGHT,
}
PROFILE_XLIT = {
    "tv43_a": "F1F8E9",
    "tv55_c": "EBF5FF",
    "tv65_f_soundbar": ORG_XLIT,
}


def col_n(letter: str) -> int:
    return openpyxl.utils.column_index_from_string(letter)


def pct_diff(a: float, b: float) -> float:
    return round((float(a) - float(b)) / abs(float(b)) * 100.0, 1)


def profile_label(tv: dict) -> str:
    labels = {
        "tv43_a": 'TV 43" classe A',
        "tv55_c": 'TV 55" classe C',
        "tv65_f_soundbar": 'TV 65" F + soundbar',
    }
    return labels.get(tv["id"], tv["name"])


def load_numbers() -> dict:
    n = json.loads(NUMBERS.read_text(encoding="utf-8"))
    for key in ("constants", "angle_a_tv", "pun_analysis", "national"):
        if key not in n:
            raise KeyError(f"numbers.json missing required key: {key}")
    return n


def main() -> None:
    n = load_numbers()
    constants = n["constants"]
    tvs = n["angle_a_tv"]
    pun = n["pun_analysis"]
    national = n["national"]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Champions A"
    ws.sheet_view.showGridLines = False

    col_w = {
        "A": 2,
        "B": 30,
        "C": 14,
        "D": 14,
        "E": 14,
        "F": 12,
        "G": 44,
        "H": 2,
        "I": 2,
        "J": 24,
        "K": 25,
        "L": 11,
        "M": 10,
        "N": 9,
        "O": 12,
        "P": 12,
        "Q": 12,
        "R": 12,
        "S": 12,
        "T": 2,
        "U": 2,
        "AA": 13,
        "AB": 12,
        "AC": 13,
        "AD": 13,
        "AE": 12,
        "AF": 34,
        "AG": 2,
        "AH": 28,
        "AI": 12,
        "AJ": 24,
        "AK": 13,
        "AL": 15,
        "AM": 40,
    }
    for c, w in col_w.items():
        ws.column_dimensions[c].width = w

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

    def merge(r1, c1, r2, c2, val, f=None, fi=None, a=None, b=None):
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
        cell = ws.cell(r1, c1)
        cell.value = val
        if f:
            cell.font = f
        if fi:
            cell.fill = fi
        if a:
            cell.alignment = a
        if b:
            cell.border = b

    # ── Title + attribution ──────────────────────────────────────────────────
    ws.row_dimensions[3].height = 16
    sc(
        3,
        "B",
        "In caso di riproduzione dei seguenti dati, si prega di menzionare la fonte: https://www.papernest.it",
        f=font(italic=True, size=8, color="666666"),
        a=align("left"),
    )
    ws.row_dimensions[5].height = 28
    merge(
        5,
        col_n("B"),
        5,
        col_n("S"),
        "Finale Champions League — Angolo A: costo TV in bolletta",
        f=font(bold=True, color="FFFFFF", size=15),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )
    merge(
        5,
        col_n("AA"),
        5,
        col_n("AM"),
        "Sintesi e scala nazionale",
        f=font(bold=True, color="FFFFFF", size=13),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )

    # ── Section banners ──────────────────────────────────────────────────────
    ws.row_dimensions[7].height = 24
    merge(
        7,
        col_n("B"),
        7,
        col_n("G"),
        "Parametri del modello",
        f=font(bold=True, color="FFFFFF", size=11),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )
    merge(
        7,
        col_n("J"),
        7,
        col_n("S"),
        "Sweep principale — profilo TV × durata/scenario",
        f=font(bold=True, color="FFFFFF", size=11),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )
    merge(
        7,
        col_n("AA"),
        7,
        col_n("AF"),
        "Confronto EU — finale su TV 55\" C",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )
    merge(
        7,
        col_n("AH"),
        7,
        col_n("AM"),
        "Aggregati nazionali",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_MED),
        a=align("center", "center"),
    )

    # ── Constants block ──────────────────────────────────────────────────────
    r = 10
    merge(
        r,
        col_n("B"),
        r,
        col_n("G"),
        "Costanti energetiche e audience",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_MED),
        a=align("left", "center"),
    )
    r += 1
    for col, val in [("B", "Costante"), ("C", "Valore"), ("F", "Unità"), ("G", "Descrizione")]:
        sc(
            r,
            col,
            val,
            f=font(bold=True, color="FFFFFF", size=9),
            fi=fill(BLU_MED),
            a=align("center", "center"),
            b=tborder(),
        )
    constants_rows = [
        ("Tariffa flat ARERA", constants["tariff_flat_eur_kwh"], "€/kWh", "Prezzo elettricità famiglia tipo 2026"),
        ("Tariffa F2 sera", constants["tariff_f2_eur_kwh"], "€/kWh", "Tariffa flat + premium F2 retail"),
        ("F2 premium", constants["f2_premium_eur_kwh"], "€/kWh", "Delta retail F2 vs flat"),
        ("PUN F1", pun["pun_f1_eur_mwh"], "€/MWh", "Prezzo all'ingrosso fascia F1"),
        ("PUN F2", pun["pun_f2_eur_mwh"], "€/MWh", "Prezzo all'ingrosso fascia F2"),
        ("F2 vs F1", pun["f2_vs_f1_pct"], "%", "Differenziale wholesale PUN"),
        ("Famiglie Italia", constants["households_it_m"], "mln", "Totale famiglie IT"),
        ("Famiglie con TV", constants["families_tv_m"], "mln", "Base TV stimata"),
        ("Finale senza italiana", constants["final_viewers_no_it_m"], "mln HH", "Stima Auditel conservativa"),
        ("Finale con italiana", constants["final_viewers_with_it_m"], "mln HH", "Stima Auditel alta"),
        ("Stagione Champions", constants["season_viewers_m"], "mln HH", "Audience stagionale stimata"),
    ]
    for i, (name, value, unit, desc) in enumerate(constants_rows):
        r += 1
        bg = BLU_XLIT if i % 2 == 0 else GRY
        sc(r, "B", name, f=font(size=9), fi=fill(bg), b=tborder())
        fmt = "0.0000" if unit == "€/kWh" else ("0.00" if unit == "mln" else "0.0")
        sc(r, "C", value, f=font(bold=True, size=10), fi=fill(YLW), a=align("center"), b=hborder(), fmt=fmt)
        sc(r, "F", unit, f=font(italic=True, size=8, color="666666"), fi=fill(bg), a=align("center"), b=tborder())
        sc(r, "G", desc, f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())

    r += 3
    merge(
        r,
        col_n("B"),
        r,
        col_n("G"),
        "Parametri dispositivi",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_MED),
        a=align("left", "center"),
    )
    r += 1
    for col, val in [("B", "Profilo"), ("C", "W"), ("F", "Fonte"), ("G", "Nota fonte ENEA / assunzione")]:
        sc(r, col, val, f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED), a=align("center", "center"), b=tborder())
    for i, tv in enumerate(tvs):
        r += 1
        bg = PROFILE_XLIT[tv["id"]] if i % 2 == 0 else WHT
        sc(r, "B", profile_label(tv), f=font(bold=True, size=9, color=PROFILE_DARK[tv["id"]]), fi=fill(bg), b=tborder())
        sc(r, "C", tv["w"], f=font(bold=True, size=10), fi=fill(YLW), a=align("center"), b=hborder(), fmt="0")
        sc(r, "F", "ENEA", f=font(italic=True, size=8, color="666666"), fi=fill(bg), a=align("center"), b=tborder())
        sc(r, "G", tv["source_note"], f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())

    r += 3
    merge(
        r,
        col_n("B"),
        r,
        col_n("G"),
        "Formula box",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_MED),
        a=align("left", "center"),
    )
    r += 1
    merge(
        r,
        col_n("B"),
        r,
        col_n("G"),
        "kWh = W × h / 1000 · € = kWh × tariffa",
        f=font(italic=True, size=10, color="333333"),
        fi=fill(YLW),
        a=align("center", "center"),
        b=hborder(),
    )

    # ── Sweep table ──────────────────────────────────────────────────────────
    sweep_headers = ["Profilo TV", "Scenario", "Ore", "Partite", "W", "kWh", "€ flat", "€ F2", "Premium €", "Premium %"]
    r_sweep = 10
    for col_offset, header in enumerate(sweep_headers):
        col = get_column_letter(col_n("J") + col_offset)
        sc(r_sweep, col, header, f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED), a=align("center", "center", True), b=tborder())
    r_sweep += 1

    scenario_defs = [
        ("match_only", "Match ufficiale", constants["match_duration_h"], None),
        ("full_viewing", "Serata Champions", constants["full_viewing_h"], None),
        ("final", f"Finale — {pun['finale_fascia']}", constants["final_viewing_h"], None),
        ("season_8", "Stagione media", constants["full_viewing_h"], constants["season_matches_avg"]),
        ("season_13", "Tifoso hardcore", constants["full_viewing_h"], constants["season_matches_hardcore"]),
    ]

    for tv in tvs:
        merge(
            r_sweep,
            col_n("J"),
            r_sweep,
            col_n("S"),
            f"{profile_label(tv)} — {tv['w']} W",
            f=font(bold=True, color="FFFFFF", size=10),
            fi=fill(PROFILE_DARK[tv["id"]]),
            a=align("left", "center"),
        )
        r_sweep += 1
        for idx, (key, label, hours, matches) in enumerate(scenario_defs):
            d = tv[key]
            eur_flat = d["eur_flat"]
            eur_f2 = d["eur_f2"]
            premium = d.get("eur_f2_premium", round(eur_f2 - eur_flat, 4))
            premium_pct = pct_diff(eur_f2, eur_flat)
            vals = [
                profile_label(tv),
                label,
                hours,
                matches or "",
                tv["w"],
                d["kwh"],
                eur_flat,
                eur_f2,
                premium,
                premium_pct / 100.0,
            ]
            bg = PROFILE_XLIT[tv["id"]] if idx % 2 == 0 else WHT
            fmts = [None, None, "0.000", "0", "0", "0.0000", '€0.0000', '€0.0000', '+€0.0000', '+0.0%']
            for ci, (val, fmt) in enumerate(zip(vals, fmts)):
                col = get_column_letter(col_n("J") + ci)
                is_money = ci >= 6
                sc(
                    r_sweep,
                    col,
                    val,
                    f=font(bold=is_money and key in {"final", "season_13"}, size=9, color=PROFILE_DARK[tv["id"]] if is_money else "222222"),
                    fi=fill(YLW if ci in {6, 7, 8, 9} and key == "final" else bg),
                    a=align("right" if ci >= 2 else "left", "center", ci < 2),
                    b=hborder() if key == "final" else tborder(),
                    fmt=fmt,
                )
            r_sweep += 1
        r_sweep += 1

    # ── EU comparison block ──────────────────────────────────────────────────
    r_eu = 10
    tv55 = next(tv for tv in tvs if tv["id"] == "tv55_c")
    italy_cost = tv55["eu_finale"]["Italia"]
    kwh_final = tv55["final"]["kwh"]
    for col, val in [
        ("AA", "Paese"),
        ("AB", "kWh finale"),
        ("AC", "Tariffa derivata"),
        ("AD", "€/finale"),
        ("AE", "vs Italia"),
        ("AF", "Fonte"),
    ]:
        sc(r_eu, col, val, f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED), a=align("center", "center", True), b=tborder())
    r_eu += 1
    for country, eur_finale in sorted(tv55["eu_finale"].items(), key=lambda item: item[1]):
        is_it = country == "Italia"
        bg = BLU_LIGHT if is_it else WHT
        tariff_derived = eur_finale / kwh_final
        sc(r_eu, "AA", country, f=font(bold=is_it, size=9, color=BLU_DARK if is_it else "222222"), fi=fill(bg), b=tborder())
        sc(r_eu, "AB", kwh_final, f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.000")
        sc(r_eu, "AC", tariff_derived, f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.000")
        sc(r_eu, "AD", eur_finale, f=font(bold=is_it, size=10, color=BLU_DARK if is_it else "222222"), fi=fill(YLW if is_it else bg), a=align("right"), b=hborder() if is_it else tborder(), fmt='€0.000')
        sc(r_eu, "AE", "" if is_it else pct_diff(eur_finale, italy_cost) / 100.0, f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt='+0%;-0%;—')
        sc(r_eu, "AF", "Eurostat nrg_pc_204 H2 2024 — tariffa derivata da €/finale ÷ kWh finale", f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())
        r_eu += 1

    # ── National aggregates block ────────────────────────────────────────────
    r_nat = 10
    for col, val in [("AH", "Scenario"), ("AI", "HH"), ("AJ", "Profilo/mix"), ("AK", "GWh"), ("AL", "€ totale"), ("AM", "Nota")]:
        sc(r_nat, col, val, f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED), a=align("center", "center", True), b=tborder())
    r_nat += 1
    scenario_labels = {
        "finale_no_it": "Finale senza squadra italiana",
        "finale_with_it": "Finale con squadra italiana",
        "season_all": "Stagione intera",
    }
    for scenario_key in ("finale_no_it", "finale_with_it", "season_all"):
        rows = national[scenario_key]
        mix = rows["mix_realistico"]
        bg = BLU_XLIT if scenario_key != "season_all" else ORG_XLIT
        sc(r_nat, "AH", scenario_labels[scenario_key], f=font(bold=True, size=9), fi=fill(bg), b=tborder())
        sc(r_nat, "AI", mix["households_m"], f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.0")
        sc(r_nat, "AJ", "mix realistico", f=font(size=9), fi=fill(bg), b=tborder())
        sc(r_nat, "AK", mix["total_gwh"], f=font(bold=True, size=10), fi=fill(YLW), a=align("right"), b=hborder(), fmt="0.000")
        sc(r_nat, "AL", mix["total_eur"], f=font(bold=True, size=10), fi=fill(YLW), a=align("right"), b=hborder(), fmt='€#,##0')
        sc(r_nat, "AM", mix.get("mix_assumption", ""), f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())
        r_nat += 1

    r_nat += 2
    merge(
        r_nat,
        col_n("AH"),
        r_nat,
        col_n("AM"),
        "Dettaglio per profilo TV",
        f=font(bold=True, color="FFFFFF", size=10),
        fi=fill(BLU_DARK),
        a=align("center", "center"),
    )
    r_nat += 1
    for col, val in [("AH", "Scenario"), ("AI", "HH"), ("AJ", "Profilo"), ("AK", "GWh"), ("AL", "€ totale"), ("AM", "Nota")]:
        sc(r_nat, col, val, f=font(bold=True, color="FFFFFF", size=9), fi=fill(BLU_MED), a=align("center", "center", True), b=tborder())
    r_nat += 1
    for scenario_key in ("finale_no_it", "finale_with_it", "season_all"):
        for tv in tvs:
            d = national[scenario_key][tv["id"]]
            bg = PROFILE_XLIT[tv["id"]]
            sc(r_nat, "AH", scenario_labels[scenario_key], f=font(size=9), fi=fill(bg), b=tborder())
            sc(r_nat, "AI", d["households_m"], f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.0")
            sc(r_nat, "AJ", profile_label(tv), f=font(bold=True, size=9, color=PROFILE_DARK[tv["id"]]), fi=fill(bg), b=tborder())
            sc(r_nat, "AK", d["total_gwh"], f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt="0.000")
            sc(r_nat, "AL", d["total_eur"], f=font(size=9), fi=fill(bg), a=align("right"), b=tborder(), fmt='€#,##0')
            sc(r_nat, "AM", "da numbers.json", f=font(italic=True, size=8, color="444444"), fi=fill(bg), b=tborder())
            r_nat += 1

    # ── Premium note ─────────────────────────────────────────────────────────
    r_note = max(r_eu + 2, r_nat + 2)
    merge(
        r_note,
        col_n("AA"),
        r_note,
        col_n("AM"),
        f"Premium F2 nazionale sulla finale: {pun['national_f2_premium']['finale_no_it']['extra_eur_vs_flat']:,.0f} € "
        f"(7M HH) · {pun['national_f2_premium']['finale_with_it']['extra_eur_vs_flat']:,.0f} € (10M HH) — valori da numbers.json",
        f=font(italic=True, size=9, color="333333"),
        fi=fill(YLW),
        a=align("center", "center"),
    )

    ws.freeze_panes = "J10"
    ws.sheet_view.zoomScale = 90
    wb.save(OUT)
    print(f"OK -> {OUT}")
    print(f"     sweep rows used: {r_sweep - 10}; national rows used: {r_nat - 10}")


if __name__ == "__main__":
    main()
