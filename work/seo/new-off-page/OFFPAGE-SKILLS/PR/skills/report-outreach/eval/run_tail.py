#!/usr/bin/env python3
"""run_tail.py — runs the deterministic tail of the pipeline for one benchmark run.

Assumes plan.json, .tmp/dashboard_shortlist.json and .tmp/candidates.json already exist
(plan/fetch/complete subagents + 00 done by the orchestrator). Runs, in order:
  01_unified_scoring -> mock_dr_gate -> 02_select_mix -> mock_resolve -> 05_write_csv -> 06_qa_gate
Stops on the first non-zero exit (06 exit 1 = QA FAIL = delivery blocked).
No model, no network (DR/Hunter mocked). Same input -> same output.
"""
import argparse
import subprocess
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent
TOOLS = EVAL.parents[0] / "tools"

STEPS = [
    (TOOLS / "01_unified_scoring.py", "01 scoring"),
    (EVAL / "mock_dr_gate.py", "01b dr-gate [mock]"),
    (TOOLS / "02_select_mix.py", "02 select"),
    (EVAL / "mock_resolve.py", "03/04 emails+dr [mock]"),
    (TOOLS / "05_write_csv.py", "05 csv"),
    (TOOLS / "06_qa_gate.py", "06 qa"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_dir = str(Path(args.run_dir).resolve())

    for script, label in STEPS:
        print(f"\n=== {label} ===")
        r = subprocess.run([sys.executable, str(script), "--run-dir", run_dir])
        if r.returncode != 0:
            print(f"STOP: {label} exit {r.returncode}")
            sys.exit(r.returncode)
    print("\nTAIL OK")


if __name__ == "__main__":
    main()
