"""
run_eval.py — run one or all cases against one or all models.

Usage:
  python3 run_eval.py --case <slug|all> --model <id|all> [--date YYYY-MM-DD]
                      [--smoke] [--max-usd N]

DRY mode (default, no --smoke):
  No network calls. Writes stub raw files so downstream pipeline is testable.

SMOKE mode (--smoke):
  ONE real call for the single chosen case+model. Requires --case <slug> and
  --model <id> (not "all").

Output files:
  results/raw/<date>_<case>_<model>.json       (SCHEMA §2, quality fields null)
  results/raw/<date>_<case>_<model>.output.md  (raw model output text)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_HERE   = Path(__file__).parent
_BASE   = _HERE.parent
_CASES  = _BASE / "cases"
_RAW    = _BASE / "results" / "raw"

sys.path.insert(0, str(_HERE))
from _lib import (
    load_roster,
    load_prices,
    parse_case,
    call_model,
    check_budget,
    compute_value,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_model_id(model_id: str) -> str:
    """Replace characters invalid for filenames (none currently, but be safe)."""
    return model_id.replace("/", "_").replace(":", "_")


def _write_stub_raw(date: str, case: dict, model: dict) -> Path:
    """Write a DRY stub raw JSON (quality fields null, no real call made)."""
    mid = model["id"]
    out_md_name = f"{date}_{case['slug']}_{_safe_model_id(mid)}.output.md"
    out_md_path = _RAW / out_md_name

    out_md_path.write_text(
        f"[DRY RUN — no real call made]\nCase: {case['slug']}\nModel: {mid}\n"
    )

    raw = {
        "date": date,
        "case": case["slug"],
        "family": case["family"],
        "model": mid,
        "backend": model["backend"],
        "run_mode": case["mode"],

        "input_tokens": None,
        "output_tokens": None,
        "cost_usd": None,
        "latency_s": None,
        "tok_per_s": None,

        "quality": None,
        "quality_breakdown": None,
        "critical_failures": [],
        "value": None,

        "judge_models": None,
        "judge_scores": None,
        "judge_divergence": None,
        "judge_notes": None,

        "output_path": str(out_md_path),
        "error": "DRY_RUN",
    }

    json_path = _RAW / f"{date}_{case['slug']}_{_safe_model_id(mid)}.json"
    json_path.write_text(json.dumps(raw, indent=2))
    return json_path


def _write_real_raw(date: str, case: dict, model: dict, result: dict) -> Path:
    """
    Write a real raw JSON after a live call.
    result = {text, input_tokens, output_tokens, cost_usd, latency_s}
    Quality fields left null (judge.py fills them).
    """
    mid = model["id"]
    out_md_name = f"{date}_{case['slug']}_{_safe_model_id(mid)}.output.md"
    out_md_path = _RAW / out_md_name
    out_md_path.write_text(result["text"])

    input_tokens  = result["input_tokens"]
    output_tokens = result["output_tokens"]
    cost_usd      = result["cost_usd"]
    latency_s     = result["latency_s"]
    tok_per_s = (
        round(output_tokens / latency_s, 1)
        if latency_s and latency_s > 0 and output_tokens
        else None
    )

    raw = {
        "date": date,
        "case": case["slug"],
        "family": case["family"],
        "model": mid,
        "backend": model["backend"],
        "run_mode": case["mode"],

        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": cost_usd,
        "latency_s": latency_s,
        "tok_per_s": tok_per_s,

        "quality": None,          # judge fills
        "quality_breakdown": None,
        "critical_failures": [],
        "value": None,

        "judge_models": None,
        "judge_scores": None,
        "judge_divergence": None,
        "judge_notes": None,

        "output_path": str(out_md_path),
        "error": None,
    }

    json_path = _RAW / f"{date}_{case['slug']}_{_safe_model_id(mid)}.json"
    json_path.write_text(json.dumps(raw, indent=2))
    return json_path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Run eval cases against models. Default is DRY (no network)."
    )
    parser.add_argument("--case",  required=True,
                        help="Case slug to run, or 'all' for every case in cases/")
    parser.add_argument("--model", required=True,
                        help="Model id from roster.json, or 'all'")
    parser.add_argument("--date",  default=None,
                        help="Date string YYYY-MM-DD (default: placeholder 'DATE')")
    parser.add_argument("--smoke", action="store_true",
                        help="Make ONE real API call. Requires --case <slug> --model <id>.")
    parser.add_argument("--live", action="store_true",
                        help="Real calls for ALL selected case×model (batch). Guard with --max-usd.")
    parser.add_argument("--effort", default=None, choices=["low", "medium", "high"],
                        help="Reasoning effort for OpenRouter models (e.g. opus/gpt high).")
    parser.add_argument("--max-usd", type=float, default=None,
                        help="Abort if projected cost exceeds this value (USD).")
    args = parser.parse_args()

    # Date handling — DO NOT call datetime.now()
    if args.date:
        date = args.date
    else:
        print("WARNING: --date not provided. Using placeholder 'DATE'. "
              "Pass --date YYYY-MM-DD for real file names.", file=sys.stderr)
        date = "DATE"

    # Smoke requires specific targets
    if args.smoke and (args.case == "all" or args.model == "all"):
        print("ERROR: --smoke requires a specific --case <slug> and --model <id>, not 'all'.",
              file=sys.stderr)
        sys.exit(1)

    roster_raw = load_roster()
    all_models_map = {m["id"]: m for m in roster_raw["models"]}
    prices = load_prices()

    # Resolve models
    if args.model == "all":
        models = list(all_models_map.values())
    else:
        if args.model not in all_models_map:
            print(f"ERROR: model {args.model!r} not in roster.", file=sys.stderr)
            sys.exit(1)
        models = [all_models_map[args.model]]

    # Resolve cases
    if args.case == "all":
        case_files = sorted(_CASES.glob("*.md"))
    else:
        cf = _CASES / f"{args.case}.md"
        if not cf.exists():
            print(f"ERROR: case file not found: {cf}", file=sys.stderr)
            sys.exit(1)
        case_files = [cf]

    cases = []
    for cf in case_files:
        try:
            cases.append(parse_case(cf))
        except Exception as exc:
            print(f"ERROR parsing {cf.name}: {exc}", file=sys.stderr)
            sys.exit(1)

    if not cases:
        print("ERROR: no cases found.", file=sys.stderr)
        sys.exit(1)

    # Budget guard
    if args.max_usd is not None:
        check_budget(cases, models, prices, args.max_usd)
    elif not args.smoke and not args.live:
        proj = sum(
            (
                3000 * prices.get(m["id"], {}).get("input",  0) +
                1500 * prices.get(m["id"], {}).get("output", 0)
            ) / 1_000_000
            for m in models if m["backend"] != "ollama"
        ) * len(cases)
        print(f"  [dry] Projected cost (no --max-usd guard): ${proj:.4f}")

    _RAW.mkdir(parents=True, exist_ok=True)

    mode_label = "LIVE (real batch)" if args.live else ("SMOKE (1 real call)" if args.smoke else "DRY")
    print(f"Run mode: {mode_label} | {len(cases)} case(s) × {len(models)} model(s)")

    written = []
    for case in cases:
        for model in models:
            mid = model["id"]
            print(f"  {case['slug']} × {mid} ...", end=" ", flush=True)

            if args.smoke or args.live:
                try:
                    result = call_model(model, case["prompt"], effort=args.effort)
                    json_path = _write_real_raw(date, case, model, result)
                    print(f"OK  → {json_path.name}")
                except Exception as exc:
                    # Write error stub
                    out_md_name = f"{date}_{case['slug']}_{_safe_model_id(mid)}.output.md"
                    out_md_path = _RAW / out_md_name
                    out_md_path.write_text(f"ERROR: {exc}\n")
                    raw = {
                        "date": date, "case": case["slug"], "family": case["family"],
                        "model": mid, "backend": model["backend"], "run_mode": case["mode"],
                        "input_tokens": None, "output_tokens": None,
                        "cost_usd": None, "latency_s": None, "tok_per_s": None,
                        "quality": None, "quality_breakdown": None,
                        "critical_failures": [], "value": None,
                        "judge_models": None, "judge_scores": None,
                        "judge_divergence": None, "judge_notes": None,
                        "output_path": str(out_md_path),
                        "error": str(exc),
                    }
                    json_path = _RAW / f"{date}_{case['slug']}_{_safe_model_id(mid)}.json"
                    json_path.write_text(json.dumps(raw, indent=2))
                    print(f"ERROR: {exc}")
                written.append(json_path)
            else:
                json_path = _write_stub_raw(date, case, model)
                print(f"stub → {json_path.name}")
                written.append(json_path)

    print(f"\nWrote {len(written)} file(s) to {_RAW}")


if __name__ == "__main__":
    main()
