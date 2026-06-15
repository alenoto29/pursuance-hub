#!/usr/bin/env python3
"""record_cost.py — write cost.json for one benchmark run.

Given the run dir, scenario, and the three subagent ids (plan/fetch/complete),
prices each stage from its transcript and bundles run metadata (QA, rows, source
mix) pulled from run_log.json. Models per role come from eval/run_spec.json.

Usage:
  python3 record_cost.py --run-dir runs/A/<slug> --scenario A \
      --plan-agent <id> --fetch-agent <id> --complete-agent <id>
"""
import argparse
import json
from pathlib import Path

import cost_from_transcript as cc

EVAL = Path(__file__).resolve().parent
SPEC = json.loads((EVAL / "run_spec.json").read_text())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--plan-agent", required=True)
    ap.add_argument("--fetch-agent", required=True)
    ap.add_argument("--complete-agent", required=True)
    args = ap.parse_args()

    run = Path(args.run_dir)
    models = SPEC["scenarios"][args.scenario]  # {first, fetch, complete}
    stages = {
        "plan": cc.compute(args.plan_agent, models["first"]),
        "fetch": cc.compute(args.fetch_agent, models["fetch"]),
        "complete": cc.compute(args.complete_agent, models["complete"]),
    }
    total = round(sum(s["cost_usd"] for s in stages.values()), 6)

    log = json.loads((run / "OUTPUT" / "run_log.json").read_text())
    out = {
        "scenario": args.scenario,
        "report": run.name,
        "models": models,
        "stages": stages,
        "total_cost_usd": total,
        "csv_rows": log.get("csv", {}).get("rows"),
        "source_mix": log.get("selection", {}).get("counts"),
        "qa": log.get("qa", {}).get("result"),
        "dr_unknown": len(log.get("dr_gate", {}).get("dr_unknown", [])),
        "gate_excluded": len(log.get("dr_gate", {}).get("excluded_dr_gate", [])),
    }
    (run / "cost.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"cost.json written: {args.scenario}/{run.name} total=${total:.4f} "
          f"rows={out['csv_rows']} qa={out['qa']} mix={out['source_mix']}")


if __name__ == "__main__":
    main()
