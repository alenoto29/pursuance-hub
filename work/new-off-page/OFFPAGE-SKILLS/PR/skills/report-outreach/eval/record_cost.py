#!/usr/bin/env python3
"""record_cost.py — write cost.json for one optimized-discovery benchmark run.

New flow (optimize-report-outreach-discovery): the in-context `fetch` is gone.
Stages are plan -> discovery (WebSearch URLs-only) -> harvest (Python, $0) -> complete.
Prices each MODEL stage from its transcript; harvest costs 0 model tokens by design.
Also computes overlap@25 vs the golden scenario-A CSV (same slug), per person.

Usage:
  python3 record_cost.py --run-dir runs/S/<slug> --scenario S \
      --plan-agent <id> --discovery-agent <id> --complete-agent <id>
"""
import argparse
import csv as csvmod
import json
import sys
from pathlib import Path

import cost_from_transcript as cc

EVAL = Path(__file__).resolve().parent
SKILL = EVAL.parent
sys.path.insert(0, str(SKILL / "tools"))
from lib_common import normalize_domain, normalize_name  # noqa: E402

SPEC = json.loads((EVAL / "run_spec.json").read_text())


def _persons(csv_path: Path) -> set:
    """Insieme persone (nome-normalizzato, dominio) da un CSV outreach."""
    if not csv_path.exists():
        return set()
    with csv_path.open(encoding="utf-8") as f:
        rows = list(csvmod.DictReader(f))
    out = set()
    for r in rows:
        name = (r.get("name") or "").strip()
        parts = name.split()
        first, last = (parts[0], " ".join(parts[1:])) if len(parts) >= 2 else (name, "")
        out.add((normalize_name(first, last), normalize_domain(r.get("domain", ""))))
    return out


def _csv_in(run_dir: Path) -> Path:
    files = sorted((run_dir / "OUTPUT").glob("*.csv"))
    return files[0] if files else run_dir / "OUTPUT" / "_none.csv"


def overlap_at_25(run_dir: Path, slug: str) -> dict:
    """overlap = |run ∩ golden_A| / |golden_A|. Golden = runs/<golden_scenario>/<slug>."""
    golden_sc = SPEC.get("golden_scenario", "A")
    golden_dir = SKILL / "runs" / golden_sc / slug
    golden = _persons(_csv_in(golden_dir))
    this = _persons(_csv_in(run_dir))
    if not golden:
        return {"overlap": None, "hit": 0, "golden_total": 0, "golden_scenario": golden_sc}
    hit = len(this & golden)
    return {"overlap": round(hit / len(golden), 3), "hit": hit,
            "golden_total": len(golden), "golden_scenario": golden_sc}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--plan-agent")
    ap.add_argument("--discovery-agent")
    ap.add_argument("--complete-agent")
    ap.add_argument("--no-cost", action="store_true",
                    help="salta il pricing da transcript (quando gli agent id non sono disponibili): "
                         "scrive solo overlap@25/QA/rows/mix. Cost = null.")
    args = ap.parse_args()

    run = Path(args.run_dir)
    models = SPEC["scenarios"][args.scenario]  # {first, discovery, complete}
    harvest = {"model": "python", "cost_usd": 0.0,
               "note": "00c_harvest.py — out-of-context, zero model tokens"}
    if args.no_cost:
        stages = {"plan": {"model": models["first"], "cost_usd": None},
                  "discovery": {"model": models["discovery"], "cost_usd": None},
                  "harvest": harvest,
                  "complete": {"model": models["complete"], "cost_usd": None}}
        total = None
    else:
        if not (args.plan_agent and args.discovery_agent and args.complete_agent):
            raise SystemExit("servono --plan-agent/--discovery-agent/--complete-agent (o usa --no-cost)")
        stages = {
            "plan": cc.compute(args.plan_agent, models["first"]),
            "discovery": cc.compute(args.discovery_agent, models["discovery"]),
            "harvest": harvest,
            "complete": cc.compute(args.complete_agent, models["complete"]),
        }
        total = round(sum(s["cost_usd"] for s in stages.values()), 6)

    slug = run.name
    log = json.loads((run / "OUTPUT" / "run_log.json").read_text())
    out = {
        "scenario": args.scenario,
        "report": slug,
        "models": models,
        "stages": stages,
        "total_cost_usd": total,
        "overlap_at_25": overlap_at_25(run, slug),
        "cost_ceiling_ok": (total <= 0.50) if total is not None else None,
        "csv_rows": log.get("csv", {}).get("rows"),
        "source_mix": log.get("selection", {}).get("counts"),
        "qa": log.get("qa", {}).get("result"),
        "dr_unknown": len(log.get("dr_gate", {}).get("dr_unknown", [])),
        "gate_excluded": len(log.get("dr_gate", {}).get("excluded_dr_gate", [])),
    }
    (run / "cost.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    ov = out["overlap_at_25"]
    tot_s = "n/a" if total is None else f"${total:.4f}"
    ceil_s = "n/a" if out["cost_ceiling_ok"] is None else ("OK" if out["cost_ceiling_ok"] else "EXCEEDED")
    print(f"cost.json written: {args.scenario}/{slug} total={tot_s} (ceiling {ceil_s}) "
          f"overlap@25={ov['overlap']} ({ov['hit']}/{ov['golden_total']}) "
          f"rows={out['csv_rows']} qa={out['qa']}")


if __name__ == "__main__":
    main()
