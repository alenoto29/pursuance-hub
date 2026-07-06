"""build_xlsx_verify.py — Verifies that the live topic_analysis.xlsx matches numbers.json.

Usage (in venv with formulas package):
    .venv_verify/bin/python build_xlsx_verify.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import formulas

HERE = Path(__file__).resolve().parent
XLSX = HERE / "topic_analysis.xlsx"
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
report_keys = N["report_keys"]

print(f"Recalculando {XLSX.name} con il motore `formulas` ...")
xl = formulas.ExcelModel().loads(str(XLSX)).finish()
sol = xl.calculate()

FNAME = XLSX.name

def cell(sheet, ref):
    key = f"'[{FNAME}]{sheet.upper()}'!{ref}"
    if key not in sol:
        raise KeyError(key)
    v = sol[key].value
    try:
        return float(v[0, 0])
    except Exception:
        return float(v)

checks = []
def chk(label, got, want, tol):
    checks.append((label, got, want, tol))

# ---- Verification Checks against numbers.json report_keys ----
chk("USA Lighting Energy (Illuminazione!B8)", cell("Illuminazione", "B8"), report_keys["usa_lighting_kwh"], 0.1)
chk("USA Lighting Cost (Illuminazione!B10)", cell("Illuminazione", "B10"), report_keys["usa_lighting_eur"], 0.05)
chk("Serie A Lighting Energy (Illuminazione!C8)", cell("Illuminazione", "C8"), report_keys["seriea_lighting_kwh"], 0.1)
chk("Serie A Lighting Cost (Illuminazione!C10)", cell("Illuminazione", "C10"), report_keys["seriea_lighting_eur"], 0.05)

chk("USA Screens Energy (Schermi!B8)", cell("Schermi", "B8"), report_keys["usa_screens_kwh"], 0.1)
chk("USA Screens Cost (Schermi!B10)", cell("Schermi", "B10"), report_keys["usa_screens_eur"], 0.05)
chk("Serie A Screens Energy (Schermi!C8)", cell("Schermi", "C8"), report_keys["seriea_screens_kwh"], 0.1)
chk("Serie A Screens Cost (Schermi!C10)", cell("Schermi", "C10"), report_keys["seriea_screens_eur"], 0.05)

# HVAC row 8, Ausiliari row 9 on sheet Totali Match
chk("USA HVAC (Totali Match!B8)", cell("Totali Match", "B8"), report_keys["usa_hvac_kwh"], 0.1)
chk("Serie A HVAC (Totali Match!C8)", cell("Totali Match", "C8"), report_keys["seriea_hvac_kwh"], 0.1)
chk("USA Aux (Totali Match!B9)", cell("Totali Match", "B9"), report_keys["usa_aux_kwh"], 0.1)
chk("Serie A Aux (Totali Match!C9)", cell("Totali Match", "C9"), report_keys["seriea_aux_kwh"], 0.1)

# Totals row 10, costs row 11, local costs row 12, family years row 13
chk("USA Total Energy (Totali Match!B10)", cell("Totali Match", "B10"), report_keys["usa_match_total_kwh"], 0.1)
chk("USA Total Cost IT Rate (Totali Match!B11)", cell("Totali Match", "B11"), report_keys["usa_match_total_it_eur"], 0.05)
chk("USA Total Cost USA Rate (Totali Match!B12)", cell("Totali Match", "B12"), report_keys["usa_match_total_eur"], 0.05)
chk("Serie A Total Energy (Totali Match!C10)", cell("Totali Match", "C10"), report_keys["seriea_match_total_kwh"], 0.1)
chk("Serie A Total Cost (Totali Match!C11)", cell("Totali Match", "C11"), report_keys["seriea_match_total_eur"], 0.05)

chk("USA Family Years (Totali Match!B13)", cell("Totali Match", "B13"), report_keys["usa_match_family_years"], 0.05)
chk("Serie A Family Years (Totali Match!C13)", cell("Totali Match", "C13"), report_keys["seriea_match_family_years"], 0.05)

chk("USA CO2 Footprint (CO2 Footprint!B8)", cell("CO2 Footprint", "B8"), report_keys["usa_match_co2_kg"], 0.1)
chk("Serie A CO2 Footprint (CO2 Footprint!C8)", cell("CO2 Footprint", "C8"), report_keys["seriea_match_co2_kg"], 0.1)
chk("USA vs Serie A CO2 Ratio (CO2 Footprint!B9)", cell("CO2 Footprint", "B9"), report_keys["usa_vs_seriea_co2_ratio"], 0.05)

fails = []
for label, got, want, tol in checks:
    if abs(got - want) > tol:
        fails.append((label, got, want, tol))

print(f"\nControlli eseguiti: {len(checks)}   ·   falliti: {len(fails)}")
if fails:
    print("\n--- DIFFERENZE RISCONTRATE ---")
    for label, got, want, tol in fails:
        print(f"  {label}: got {got} want {want} (tol {tol}, diff {abs(got-want):.4f})")
    sys.exit(1)
else:
    print("OK — il modello parametric Excel vivo corrisponde perfettamente al numbers.json!")
    sys.exit(0)
