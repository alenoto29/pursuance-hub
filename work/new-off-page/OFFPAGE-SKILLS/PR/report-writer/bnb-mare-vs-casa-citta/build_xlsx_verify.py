"""Verify topic_analysis.xlsx against numbers.json using the `formulas` engine."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import formulas


HERE = Path(__file__).resolve().parent
XLSX = HERE / "topic_analysis.xlsx"
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
REPORT_KEYS = N["report_keys"]
FNAME = XLSX.name


def value(sol, sheet: str, ref: str):
    key = f"'[{FNAME}]{sheet.upper()}'!{ref}"
    if key not in sol:
        raise KeyError(key)
    raw = sol[key].value
    try:
        return raw[0, 0]
    except Exception:
        return raw


def as_float(v) -> float:
    return float(v)


def main() -> None:
    print(f"Recalculating {XLSX.name} with formulas ...")
    xl = formulas.ExcelModel().loads(str(XLSX)).finish()
    sol = xl.calculate()

    fails = []
    row = 7
    while True:
        try:
            k = value(sol, "Dashboard", f"A{row}")
        except KeyError:
            break
        if k is None:
            break
        if k not in REPORT_KEYS:
            fails.append((k, "missing in numbers.json", None))
        else:
            precision = 1 if k.endswith("_pct") else 2
            tol = 0.05 if k.endswith("_pct") else 0.01
            got = round(as_float(value(sol, "Dashboard", f"B{row}")), precision)
            want = round(as_float(REPORT_KEYS[k]), precision)
            if abs(got - want) > tol:
                fails.append((k, got, want))
        row += 1
        if row > 200:
            break

    if fails:
        print("--- MISMATCHES ---")
        for item in fails:
            print(item)
        sys.exit(1)

    checked = row - 7
    if checked == 0:
        print("STOP — verifier checked 0 keys; Dashboard layout mismatch")
        sys.exit(1)
    print(f"OK — Dashboard matches numbers.json ({checked} report_keys checked).")


if __name__ == "__main__":
    main()
