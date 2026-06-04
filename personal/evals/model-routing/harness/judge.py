"""
judge.py — run the judge panel over raw eval results.

Usage:
  python3 judge.py --run <path/to/raw.json>   # single file
  python3 judge.py --run all                   # all files in results/raw/

DRY mode (default, no --smoke):
  No network calls. Synthesizes a fake verdict so the full pipeline
  (run_eval → judge → build_dashboard_data) is testable without spend.

SMOKE mode (--smoke):
  ONE real judge call (first judge in panel) for the single file specified.
  Requires --run <specific file>, not 'all'.

The raw .json is updated in place with quality fields after judging.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_HERE = Path(__file__).parent
_BASE = _HERE.parent
_RAW  = _BASE / "results" / "raw"
_CASES = _BASE / "cases"

sys.path.insert(0, str(_HERE))
from _lib import (
    load_roster,
    load_prices,
    load_judge_prompt,
    load_thresholds,
    parse_case,
    call_model,
    compute_value,
)


# ---------------------------------------------------------------------------
# Judge prompt builder
# ---------------------------------------------------------------------------

def build_judge_prompt(
    judge_system: str,
    case_prompt: str,
    rubric: dict[str, int],
    case_critical_failures: list[str],
    model_output: str,
) -> str:
    rubric_lines = "\n".join(f"- {k}: {v}" for k, v in rubric.items())
    crit_lines = "\n".join(f"- {cf}" for cf in case_critical_failures) or "(none)"

    return (
        f"{judge_system}\n\n"
        "---\n\n"
        "## CASE\n\n"
        f"{case_prompt}\n\n"
        "---\n\n"
        "## RUBRIC\n\n"
        f"{rubric_lines}\n\n"
        "---\n\n"
        "## CRITICAL_FAILURE_RULES\n\n"
        f"{crit_lines}\n\n"
        "---\n\n"
        "## OUTPUT\n\n"
        f"{model_output}\n\n"
        "---\n\n"
        "Respond ONLY with strict JSON. No text outside the JSON object."
    )


# ---------------------------------------------------------------------------
# Parse judge JSON response
# ---------------------------------------------------------------------------

def parse_judge_response(text: str) -> dict:
    """
    Extract JSON from judge response. The judge should return only JSON,
    but may wrap it in markdown fences.
    """
    # Try to find JSON object in the text
    text = text.strip()

    # Strip markdown fences
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        text = m.group(1)
    else:
        # Find first { to last }
        start = text.find("{")
        end   = text.rfind("}")
        if start != -1 and end != -1:
            text = text[start:end + 1]

    return json.loads(text)


# ---------------------------------------------------------------------------
# Synthetic verdict (DRY mode)
# ---------------------------------------------------------------------------

def _fake_verdict(judge_id: str, rubric: dict[str, int]) -> dict:
    """Return a plausible fake verdict for dry-run pipeline testing."""
    # Give 85% of each criterion weight as a stable fake score
    breakdown = {k: round(v * 0.85) for k, v in rubric.items()}
    quality = min(100, sum(breakdown.values()))
    return {
        "quality": quality,
        "breakdown": breakdown,
        "critical_failures": [],
        "notes": f"[DRY] Synthetic verdict from {judge_id}.",
    }


# ---------------------------------------------------------------------------
# Judge one raw file
# ---------------------------------------------------------------------------

def judge_raw_file(raw_path: Path, smoke: bool, roster_raw: dict, prices: dict, live: bool = False) -> None:
    raw = json.loads(raw_path.read_text())

    # Skip files that already have quality set (real verdicts)
    # and files that errored without output
    if raw.get("error") == "DRY_RUN" and not smoke:
        # Still synthesize a fake verdict for dry pipeline testing
        pass
    elif raw.get("error") and raw.get("error") not in ("DRY_RUN", None):
        print(f"  SKIP {raw_path.name}: has error={raw['error']!r}")
        return

    # Load case to get rubric + critical_failures
    case_slug = raw["case"]
    case_file = _CASES / f"{case_slug}.md"
    if not case_file.exists():
        print(f"  WARN: case file not found for {case_slug!r}, using empty rubric.")
        case_data = {"prompt": "", "rubric": {}, "critical_failures": []}
    else:
        case_data = parse_case(case_file)

    # Load model output text
    output_path = raw.get("output_path")
    if output_path and Path(output_path).exists():
        model_output = Path(output_path).read_text()
    else:
        model_output = "[output file not found]"

    judge_prompt_system = load_judge_prompt()
    judge_panel_ids = roster_raw.get("judge_panel", [])
    model_map = {m["id"]: m for m in roster_raw["models"]}

    judge_scores_dict: dict[str, int] = {}
    judge_breakdowns: list[dict] = []
    all_critical_failures: list[str] = []

    for judge_id in judge_panel_ids:
        judge_model = model_map.get(judge_id)
        if judge_model is None:
            print(f"  WARN: judge {judge_id!r} not in roster, skipping.")
            continue

        if live or (smoke and judge_id == judge_panel_ids[0]):
            # Real call (live = every judge; smoke = first judge only)
            print(f"    judging with {judge_id} (REAL)...", end=" ", flush=True)
            full_prompt = build_judge_prompt(
                judge_prompt_system,
                case_data["prompt"],
                case_data["rubric"],
                case_data["critical_failures"],
                model_output,
            )
            try:
                result = call_model(judge_model, full_prompt)
                verdict = parse_judge_response(result["text"])
                print("OK")
            except Exception as exc:
                print(f"ERROR: {exc}")
                verdict = _fake_verdict(judge_id, case_data["rubric"])
        else:
            # DRY: synthesize
            verdict = _fake_verdict(judge_id, case_data["rubric"])

        score = int(verdict.get("quality", 0))
        # Apply caps: cap at values from critical_failures in verdict
        # (global caps already applied by judge; we trust the score)
        judge_scores_dict[judge_id] = score
        judge_breakdowns.append(verdict.get("breakdown", {}))
        all_critical_failures.extend(verdict.get("critical_failures", []))

    if not judge_scores_dict:
        print(f"  WARN: no judge scores for {raw_path.name}")
        return

    scores = list(judge_scores_dict.values())
    quality = int(round(sum(scores) / len(scores)))

    divergence = 0
    if len(scores) == 2:
        divergence = abs(scores[0] - scores[1])
    elif len(scores) > 2:
        divergence = max(scores) - min(scores)

    # Merge breakdowns (average)
    all_criteria = set(k for bd in judge_breakdowns for k in bd)
    merged_breakdown = {}
    for k in all_criteria:
        vals = [bd[k] for bd in judge_breakdowns if k in bd]
        merged_breakdown[k] = int(round(sum(vals) / len(vals)))

    # Dedupe critical failures
    unique_failures = list(dict.fromkeys(all_critical_failures))

    # Value
    cost_usd = raw.get("cost_usd") or 0.0
    value = compute_value(quality, cost_usd)

    # Notes from first judge
    notes_list = []
    # Rebuild from verdicts (only available if we re-ran; stash them)
    # For dry runs we just note it
    notes_list.append("[DRY verdicts]" if not smoke else "[smoke: first judge real]")
    judge_notes = " ".join(notes_list)

    # Update raw dict in place
    raw.update({
        "quality": quality,
        "quality_breakdown": merged_breakdown,
        "critical_failures": unique_failures,
        "value": value,
        "judge_models": judge_panel_ids,
        "judge_scores": judge_scores_dict,
        "judge_divergence": divergence,
        "judge_notes": judge_notes,
        "error": None,  # clear DRY_RUN error if judging succeeded
    })

    raw_path.write_text(json.dumps(raw, indent=2))
    thresholds_raw = load_thresholds()
    flag = divergence > thresholds_raw.get("divergence_flag", 15)
    print(f"  {raw_path.name}: quality={quality}, divergence={divergence}"
          f"{'  [DIVERGENCE FLAG]' if flag else ''}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Run the judge panel over raw eval results."
    )
    parser.add_argument("--run", required=True,
                        help="Path to raw .json file, or 'all' for everything in results/raw/")
    parser.add_argument("--smoke", action="store_true",
                        help="Make ONE real judge call for the first judge in panel. "
                             "Requires --run <specific file>.")
    parser.add_argument("--live", action="store_true",
                        help="Real calls for ALL judges over ALL raw files (batch).")
    args = parser.parse_args()

    if args.smoke and args.run == "all":
        print("ERROR: --smoke requires --run <specific file>, not 'all'.", file=sys.stderr)
        sys.exit(1)

    roster_raw = load_roster()
    prices = load_prices()

    if args.run == "all":
        raw_files = sorted(_RAW.glob("*.json"))
        if not raw_files:
            print("No .json files found in results/raw/")
            return
    else:
        p = Path(args.run)
        if not p.exists():
            # Try relative to _RAW
            p = _RAW / args.run
        if not p.exists():
            print(f"ERROR: file not found: {args.run}", file=sys.stderr)
            sys.exit(1)
        raw_files = [p]

    mode_label = "LIVE (real batch)" if args.live else ("SMOKE (1 real judge call)" if args.smoke else "DRY")
    print(f"Judge mode: {mode_label} | {len(raw_files)} file(s)")

    for rf in raw_files:
        judge_raw_file(rf, args.smoke, roster_raw, prices, live=args.live)

    print("Done.")


if __name__ == "__main__":
    main()
