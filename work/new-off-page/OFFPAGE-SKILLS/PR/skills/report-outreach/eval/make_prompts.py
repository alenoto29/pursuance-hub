#!/usr/bin/env python3
"""make_prompts.py — fill prompts/{plan,discovery,complete}.md for one run, write to
runs/<scenario>/<slug>/.prompts/{stage}.txt and create the run dir skeleton.

Usage: python3 make_prompts.py --scenario A --slug finale-champions-league [--run-date 2026-06-15]
Subagents are then launched with a tiny pointer prompt: "Execute the task in <path>".

Per-run sequence (orchestratore, D3/D5):
  1. plan      subagent (model=S.first)                      -> PLAN/<slug>_plan.json
  2. copy frozen 00 fixture                                  -> .tmp/dashboard_shortlist.json
  3. discovery subagent  tools=[WebSearch, Write] ONLY       -> .tmp/urls.json   (NO WebFetch)
  4. python3 tools/00c_harvest.py --run-dir <dir>            -> .tmp/raw_candidates.json (out-of-context)
  5. complete  subagent (model=S.complete)                   -> .tmp/candidates.json
  6. python 01 -> 01b -> 02 -> 03 --mock -> 04 --mock -> 05 -> 06
Lo step 3 va spawnato con allowlist [WebSearch, Write]: il blowup in-context diventa
impossibile per costruzione (guard strutturale). Il fetch vive solo nello step 4 (Python).
"""
import argparse
import json
from pathlib import Path

EVAL = Path(__file__).resolve().parent
SKILL = EVAL.parent
PR = SKILL.parents[1]                      # .../OFFPAGE-SKILLS/PR
REPORTS_ROOT = PR / "report-writer"
SPEC = json.loads((EVAL / "run_spec.json").read_text())
CFG = json.loads((SKILL / "config" / "weights.json").read_text())
BLACKLIST = ", ".join(CFG["blacklist_domains"])


def report(slug: str) -> dict:
    for r in SPEC["reports"]:
        if r["slug"] == slug:
            return r
    raise SystemExit(f"unknown report slug: {slug}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--run-date", default="2026-06-15")
    args = ap.parse_args()

    r = report(args.slug)
    run_dir = SKILL / "runs" / args.scenario / args.slug
    for sub in ("PLAN", ".tmp", "OUTPUT", ".prompts"):
        (run_dir / sub).mkdir(parents=True, exist_ok=True)

    repl = {
        "{{DOCX_ABS}}": str(REPORTS_ROOT / r["docx"]),
        "{{TOPIC}}": r["topic"],
        "{{ANGLE}}": r["angle"],
        "{{REPORT_TYPE}}": r["report_type"],
        "{{RUN_DATE}}": args.run_date,
        "{{SLUG}}": args.slug,
        "{{RUN_DIR}}": str(run_dir),
        "{{PLAN_OUT}}": str(run_dir / "PLAN" / f"{args.slug}_plan.json"),
        "{{BLACKLIST}}": BLACKLIST,
    }
    for stage in ("plan", "discovery", "complete"):
        txt = (EVAL / "prompts" / f"{stage}.md").read_text()
        for k, v in repl.items():
            txt = txt.replace(k, v)
        (run_dir / ".prompts" / f"{stage}.txt").write_text(txt, encoding="utf-8")
    print(f"prompts ready: {args.scenario}/{args.slug}")


if __name__ == "__main__":
    main()
