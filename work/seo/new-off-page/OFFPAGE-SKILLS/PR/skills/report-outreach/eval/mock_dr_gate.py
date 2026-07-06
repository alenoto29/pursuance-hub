#!/usr/bin/env python3
"""mock_dr_gate.py — offline stand-in for tools/01b_dr_gate.py (benchmark only).

Identical gate logic, ZERO network: DR comes from the committed PR/data/dr_lookup.json
(read-only — never written) where the domain is known, else None (exempt, kept).
This isolates the model-routing benchmark from Ahrefs quota/noise while keeping the
TOP/MID gate real for domains we already know. Production 01b is untouched.

Input/Output: .tmp/scored.json (DR written per candidate + pool filtered by gate).
"""
import argparse
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from lib_common import DR_LOOKUP_PATH, load_config, load_plan, normalize_domain, update_run_log  # noqa: E402
from importlib import import_module  # noqa: E402

dr_gate = import_module("01b_dr_gate")  # reuse passes_dr_gate


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()

    cfg = load_config()
    plan = load_plan(args.run_dir)
    report_type = (plan.get("report_type") or "").strip().upper()
    if report_type not in ("TOP", "MID"):
        raise SystemExit("plan.report_type mancante o invalido (atteso TOP | MID)")

    tmp = Path(args.run_dir) / ".tmp"
    data = json.loads((tmp / "scored.json").read_text(encoding="utf-8"))
    lookup = json.loads(DR_LOOKUP_PATH.read_text(encoding="utf-8")) if DR_LOOKUP_PATH.exists() else {}

    # DR offline: lookup-only. Unknown domain -> None (exempt from gate, flagged).
    for c in data["scored"]:
        dom = normalize_domain(c.get("domain"))
        c["dr"] = lookup.get(dom) if dom in lookup else (c.get("dr") if isinstance(c.get("dr"), (int, float)) else None)

    kept = [c for c in data["scored"] if dr_gate.passes_dr_gate(c.get("dr"), report_type, cfg)]
    excluded = [c for c in data["scored"] if not dr_gate.passes_dr_gate(c.get("dr"), report_type, cfg)]
    dr_unknown = [c for c in kept if c.get("dr") is None]

    data["scored"] = kept
    data["report_type"] = report_type
    (tmp / "scored.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    update_run_log(args.run_dir, "dr_gate", {
        "report_type": report_type,
        "gate": cfg["dr_gate"],
        "mock": True,
        "api_hits": [],
        "excluded_dr_gate": [
            {"name": f"{c.get('first_name')} {c.get('last_name')}", "domain": c.get("domain"),
             "dr": c.get("dr"), "reason": f"dr fuori range {report_type}"}
            for c in excluded
        ],
        "dr_unknown": [
            {"name": f"{c.get('first_name')} {c.get('last_name')}", "domain": c.get("domain")}
            for c in dr_unknown
        ],
    })
    print(f"OK[mock] report_type={report_type} kept={len(kept)} gate_excluded={len(excluded)} "
          f"dr_unknown={len(dr_unknown)}")


if __name__ == "__main__":
    main()
