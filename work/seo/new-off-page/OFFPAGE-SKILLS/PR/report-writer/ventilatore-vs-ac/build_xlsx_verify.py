"""build_xlsx_verify.py — prova che il libro VIVO riproduce numbers.json.

Carica ventilatore_vs_ac_papernest.xlsx, RICALCOLA tutte le formule col motore
`formulas` (non openpyxl: openpyxl non valuta), e confronta le celle del foglio
Dashboard (colonna C, nell'ordine di dashboard_order) contro numbers.json["report_keys"]
al centesimo. Iron rule: il modello a formule deve dare ESATTAMENTE gli stessi numeri
del motore deterministico compute_run.py → numbers.json.

Uso (con il venv che ha `formulas`):
    .venv_verify/bin/python build_xlsx_verify.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import formulas

HERE = Path(__file__).resolve().parent
XLSX = HERE / "ventilatore_vs_ac_papernest.xlsx"
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
RK = N["report_keys"]
ORDER = N["dashboard_order"]

print(f"Ricalcolo {XLSX.name} col motore `formulas` ...")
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


# tolleranza: ratio/€ a 4 decimali → 0.0001 + margine; usiamo 0.005 (mezzo centesimo).
TOL = 0.005
checks = []
for i, key in enumerate(ORDER):
    r = 6 + i  # Dashboard: dati da riga 6, valore in colonna C
    got = cell("Dashboard", f"C{r}")
    want = float(RK[key])
    checks.append((key, got, want))

fails = [(k, g, w) for (k, g, w) in checks if abs(g - w) > TOL]

print(f"\nControlli: {len(checks)}   ·   fallimenti: {len(fails)}   ·   tol: {TOL}")
if fails:
    print("\n--- MISMATCH ---")
    for k, g, w in fails:
        print(f"  {k}: Dashboard {g} vs numbers.json {w}  (diff {abs(g - w):.5f})")
    sys.exit(1)
print("OK — il libro vivo riproduce numbers.json al centesimo (parametri di default).")
