"""Re-embed the hardcoded data arrays in docs/pun-story.html from the current
dashboard.json + data/raw/pun_hourly.csv. Run after the pipeline to refresh the
narrative page (it has no fetch layer — all data is inlined).

Usage: python3 scratch/update_pun_story.py
"""
import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent.parent
STORY = HERE / "docs" / "pun-story.html"
DJSON = HERE / "dashboard.json"
HOURLY = HERE / "data" / "raw" / "pun_hourly.csv"
ROME = ZoneInfo("Europe/Rome")
MESI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
        "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def it_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d.day} {MESI[d.month]}"


def build_heatmap(n_days=35):
    """Last n complete local-IT days x 24h from UTC hourly series."""
    by_day = defaultdict(dict)
    with open(HOURLY) as f:
        for row in csv.DictReader(f):
            ts = datetime.fromisoformat(row["ts_utc"]).astimezone(ROME)
            by_day[ts.strftime("%Y-%m-%d")][ts.hour] = float(row["pun"])
    full = [d for d in sorted(by_day) if len(by_day[d]) == 24]
    days = full[-n_days:]
    matrix = [[round(by_day[d][h], 1) for h in range(24)] for d in days]
    return days, matrix


def main():
    d = json.loads(DJSON.read_text())
    html = STORY.read_text()

    # --- HISTORY (last 45 daily obs) ---
    hist = [{"date": r["date"], "pun": round(r["pun"], 1)} for r in d["history"][-45:]]
    history_js = "const HISTORY = " + json.dumps(hist, separators=(",", ":")) + ";"
    # collapse the original `const HISTORY = ...;` + `HISTORY.push(...);` two-liner
    html = re.sub(r"const HISTORY\s*=.*?;\s*\nHISTORY\.push\(.*?\);",
                  history_js, html, count=1, flags=re.DOTALL)

    # --- WEEKLY (forecast triplets, the live blend model) ---
    wk = [{"date": x["date"], "p10": round(x["p10"], 3), "p50": round(x["p50"], 3),
           "p90": round(x["p90"], 3)} for x in d["weekly"]["days"]]
    origin = d["weekly"]["origin"]
    weekly_js = (f"const WEEKLY = /*weekly origin {origin}*/"
                 + json.dumps(wk, separators=(",", ":")) + ";")
    html = re.sub(r"const WEEKLY\s*=.*?;", weekly_js, html, count=1, flags=re.DOTALL)

    # --- TRACK_RECORD (scored forecasts only) ---
    rows = [r for r in d["track_record"]["rows"] if r.get("actual") is not None]
    tr_lines = ["const TRACK_RECORD = ["]
    for i, r in enumerate(rows):
        obj = {"origin": r["origin"], "date": r["date"], "horizon": r["horizon"],
               "p10": round(r["p10"], 3), "p50": round(r["p50"], 3),
               "p90": round(r["p90"], 3), "actual": round(r["actual"], 3),
               "in_band": r["in_band"], "abs_err_p50": round(r["abs_err_p50"], 3)}
        comma = "," if i < len(rows) - 1 else ""
        tr_lines.append("  " + json.dumps(obj, separators=(",", ":")) + comma)
    tr_lines.append("];")
    track_js = "\n".join(tr_lines)
    html = re.sub(r"const TRACK_RECORD\s*=.*?\n\];", track_js, html, count=1, flags=re.DOTALL)

    # --- HEATMAP (35d x 24h local IT) ---
    hdays, hmatrix = build_heatmap()
    heat_js = ("const HEATMAP = /*35g x 24h pun_hourly (ora locale IT)*/"
               + json.dumps({"days": hdays, "matrix": hmatrix}, separators=(",", ":")) + ";")
    html = re.sub(r"const HEATMAP\s*=.*?;", heat_js, html, count=1, flags=re.DOTALL)

    # --- MAE (ENTSO-E without/with comparison) ---
    ph = d["entsoe_comparison"]["per_horizon"]
    mae_rows = ",".join(
        f"[{h},{round(ph[str(h)]['mae_without'],3)},{round(ph[str(h)]['mae_with'],3)},{round(ph[str(h)]['delta_pct'],2)}]"
        for h in range(1, 8))
    mae_js = ("const MAE = [ // [hz, senza, con, delta%]\n  " + mae_rows + "];")
    html = re.sub(r"const MAE\s*=.*?\];", mae_js, html, count=1, flags=re.DOTALL)

    # --- GATE (walk-forward improvement vs seasonal-naive) ---
    gph = d["backtest"]["gate"]["per_horizon"]
    gate_rows = ",".join(
        f"[{h},{round(gph[str(h)]['improvement']*100,1)},{round(gph[str(h)]['threshold']*100)}]"
        for h in range(1, 8))
    gate_js = (f"const GATE = [ // [hz, improvement%, threshold%] — run origine {origin}\n  "
               + gate_rows + "];")
    html = re.sub(r"const GATE\s*=.*?\];", gate_js, html, count=1, flags=re.DOTALL)

    # --- COVERAGE (calibrated band coverage) ---
    cov = {c["horizon"]: c for c in d["backtest"]["coverage_calibrated"]}
    cov_rows = ",".join(
        f"[{h},{round(cov[h]['coverage']*100,1)},{str(cov[h]['in_target']).lower()}]"
        for h in range(1, 8))
    cov_js = (f"const COVERAGE = [ // [hz, coverage%, inTarget] — run origine {origin}\n  "
              + cov_rows + "];")
    html = re.sub(r"const COVERAGE\s*=.*?\];", cov_js, html, count=1, flags=re.DOTALL)

    # --- prose / labels ---
    m = d["weekly"]["model"]
    fc_first, fc_last = wk[0]["date"], wk[-1]["date"]
    last_hist = hist[-1]["date"]
    short = lambda iso: iso[8:] + "/" + iso[5:7]  # DD/MM

    html = html.replace(
        "Questa fotografia oraria copre l'8 maggio–11 giugno.",
        f"Questa fotografia oraria copre dal {it_date(hdays[0])} al {it_date(hdays[-1])}.")
    html = html.replace("aggiornati al <b>15 giugno 2026</b>",
                        f"aggiornati al <b>{it_date(last_hist)} 2026</b>")
    html = html.replace("aggiornati al 2026-06-15)", f"aggiornati al {origin})")
    html = html.replace("La previsione <em>live</em>: origine 2026-06-15",
                        f"La previsione <em>live</em>: origine {origin}")
    html = html.replace(
        "Questo è l'output reale del run del 15 giugno: storia osservata fino al 15 (ambra) e le 7 triplette previste per il 16–22 giugno (ciano)",
        f"Questo è l'output reale del run del {it_date(origin)}: storia osservata fino al {origin[8:]} (ambra) e le 7 triplette previste per il {fc_first[8:]}–{fc_last[8:]} giugno (ciano)")
    html = html.replace(
        "code cdcc0e7 · config 19930b0d93fd · origine 2026-06-15 · recency half-life 365g · ENTSO-E + holiday features",
        f"code {m['code_version']} · config {m['config_hash']} · origine {origin} · recency half-life 365g · ENTSO-E + holiday + naive-blend")
    html = html.replace("ultimo dato · origine 15/06", f"ultimo dato · origine {short(origin)}")

    STORY.write_text(html)
    print(f"pun-story.html updated: origin={origin}, history={len(hist)}d, "
          f"track_record={len(rows)} rows, heatmap={len(hdays)}d "
          f"({hdays[0]}..{hdays[-1]}), forecast {fc_first}..{fc_last}")


if __name__ == "__main__":
    main()
