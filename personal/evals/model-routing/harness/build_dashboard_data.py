"""
build_dashboard_data.py — compile results/raw/*.json into results/index.json.

Usage:
  python3 build_dashboard_data.py [--raw-dir <path>] [--out <path>] [--date YYYY-MM-DD]

Reads all *.json files in results/raw/ (or --raw-dir).
Keeps only the LATEST run per (case, model) by date string comparison.
Aggregates by_family_model, recommendations, chart_scatter.
Embeds roster/prices/thresholds verbatim.
Writes results/index.json (or --out).

Conforms to SCHEMA.md §3.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
_HERE = Path(__file__).parent
_BASE = _HERE.parent
_RAW_DEFAULT = _BASE / "results" / "raw"
_OUT_DEFAULT = _BASE / "results" / "index.json"

sys.path.insert(0, str(_HERE))
from _lib import (
    load_roster,
    load_prices,
    load_thresholds,
    blended_price,
)


# ---------------------------------------------------------------------------
# Load raw files
# ---------------------------------------------------------------------------

def load_raw_files(raw_dir: Path) -> list[dict]:
    runs = []
    for p in sorted(raw_dir.glob("*.json")):
        try:
            data = json.loads(p.read_text())
            runs.append(data)
        except Exception as exc:
            print(f"  WARN: could not parse {p.name}: {exc}", file=sys.stderr)
    return runs


def keep_latest(runs: list[dict]) -> list[dict]:
    """
    Keep only the most recent run per (case, model) by date string comparison.
    Date strings are YYYY-MM-DD or 'DATE' (placeholder); sort lexicographically.
    """
    latest: dict[tuple, dict] = {}
    for run in runs:
        key = (run.get("case", ""), run.get("model", ""))
        existing = latest.get(key)
        if existing is None:
            latest[key] = run
        else:
            # Lexicographic date comparison works for YYYY-MM-DD
            if str(run.get("date", "")) >= str(existing.get("date", "")):
                latest[key] = run
    return list(latest.values())


# ---------------------------------------------------------------------------
# Aggregations
# ---------------------------------------------------------------------------

def _safe_avg(values: list) -> float | None:
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return round(sum(vals) / len(vals), 2)


def build_by_family_model(runs: list[dict]) -> list[dict]:
    """
    Average quality/cost/speed/value per (family, model) across all cases.
    Only include runs with quality not None (i.e. judged).
    """
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for run in runs:
        if run.get("quality") is not None:
            key = (run.get("family", ""), run.get("model", ""))
            groups[key].append(run)

    result = []
    for (family, model), group in sorted(groups.items()):
        quality_avg = _safe_avg([r["quality"] for r in group])
        cost_avg    = _safe_avg([r.get("cost_usd") for r in group])
        speed_avg   = _safe_avg([r.get("tok_per_s") for r in group])
        value_avg   = _safe_avg([r.get("value") for r in group])

        result.append({
            "family":      family,
            "model":       model,
            "quality_avg": quality_avg,
            "cost_avg":    cost_avg,
            "speed_avg":   speed_avg,
            "value_avg":   value_avg,
            "n":           len(group),
        })

    return result


def build_recommendations(
    by_family_model: list[dict],
    thresholds: dict,
    prices: dict,
    roster_raw: dict,
) -> list[dict]:
    """
    Per family: recommended = cheapest model with quality_avg >= threshold.
    None if no model passes.
    """
    model_map = {m["id"]: m for m in roster_raw["models"]}

    # Group by_family_model by family
    families: dict[str, list[dict]] = defaultdict(list)
    for row in by_family_model:
        families[row["family"]].append(row)

    # Also include families from thresholds that have no runs yet
    for fam in thresholds:
        if fam not in families:
            families[fam] = []

    result = []
    for family in sorted(families.keys()):
        threshold = thresholds.get(family, 80)
        rows = families[family]

        passing = [r for r in rows if r.get("quality_avg") is not None
                   and r["quality_avg"] >= threshold]

        candidates_passing = [r["model"] for r in passing]

        if not passing:
            result.append({
                "family":              family,
                "threshold":           threshold,
                "recommended":         None,
                "reason":              "no model clears threshold",
                "candidates_passing":  [],
            })
            continue

        # Cheapest = lowest blended price (input+output)/2
        def _blended(model_id: str) -> float:
            mcfg = model_map.get(model_id)
            if mcfg and mcfg.get("backend") == "ollama":
                return 0.0
            bp = blended_price(model_id, prices)
            return bp if bp is not None else float("inf")

        cheapest = min(passing, key=lambda r: _blended(r["model"]))
        bp = _blended(cheapest["model"])
        reason = (
            f"cheapest model with quality >= {threshold}"
            if bp > 0
            else f"free (ollama) model with quality >= {threshold}"
        )

        result.append({
            "family":             family,
            "threshold":          threshold,
            "recommended":        cheapest["model"],
            "reason":             reason,
            "candidates_passing": candidates_passing,
        })

    return result


def build_chart_scatter(runs: list[dict], roster_raw: dict, prices: dict) -> list[dict]:
    """
    One entry per model: overall quality_avg (across all families) vs price_blended.
    Only models with at least one judged run.
    """
    model_runs: dict[str, list[dict]] = defaultdict(list)
    for run in runs:
        if run.get("quality") is not None:
            model_runs[run["model"]].append(run)

    model_map = {m["id"]: m for m in roster_raw["models"]}
    result = []

    for model_id, group in sorted(model_runs.items()):
        quality_avg = _safe_avg([r["quality"] for r in group])
        speed_avg   = _safe_avg([r.get("tok_per_s") for r in group])
        mcfg = model_map.get(model_id, {})
        color = mcfg.get("color", "#888888")
        bp = blended_price(model_id, prices)

        result.append({
            "model":          model_id,
            "quality":        quality_avg,
            "price_blended":  bp,
            "speed":          speed_avg,
            "color":          color,
        })

    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build(
    raw_dir: Path,
    out_path: Path,
    date_str: str,
    roster_raw: dict,
    prices: dict,
    thresholds_raw: dict,
) -> dict:
    thresholds = thresholds_raw["thresholds"]

    print(f"Reading raw files from: {raw_dir}")
    all_runs = load_raw_files(raw_dir)
    print(f"  Loaded {len(all_runs)} run file(s)")

    runs = keep_latest(all_runs)
    print(f"  After dedup (latest per case×model): {len(runs)} run(s)")

    by_family_model = build_by_family_model(runs)
    recommendations = build_recommendations(by_family_model, thresholds, prices, roster_raw)
    chart_scatter   = build_chart_scatter(runs, roster_raw, prices)

    # Roster trimmed to match sample_index.json shape (id/display/tier/color subset)
    roster_out = [
        {k: m[k] for k in ("id", "display", "tier", "color") if k in m}
        for m in roster_raw["models"]
    ]

    index = {
        "generated":       date_str,
        "roster":          roster_out,
        "prices":          prices,
        "thresholds":      thresholds,
        "runs":            runs,
        "by_family_model": by_family_model,
        "recommendations": recommendations,
        "chart_scatter":   chart_scatter,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(index, indent=2))
    print(f"Wrote: {out_path}")
    return index


def main():
    parser = argparse.ArgumentParser(
        description="Compile results/raw/*.json into results/index.json"
    )
    parser.add_argument("--raw-dir", default=None,
                        help="Directory of raw .json files (default: results/raw/)")
    parser.add_argument("--out", default=None,
                        help="Output path for index.json (default: results/index.json)")
    parser.add_argument("--date", default="DATE",
                        help="Date string for 'generated' field (default: DATE)")
    args = parser.parse_args()

    raw_dir  = Path(args.raw_dir)  if args.raw_dir else _RAW_DEFAULT
    out_path = Path(args.out)      if args.out     else _OUT_DEFAULT

    roster_raw    = load_roster()
    prices        = load_prices()
    thresholds_raw = load_thresholds()

    build(raw_dir, out_path, args.date, roster_raw, prices, thresholds_raw)


if __name__ == "__main__":
    main()
