"""Step 06: aggregate numero-verde analysis (02c) into data/06_nv_pivot.json.

Deterministic, no LLM. Reads data/02c_nv_analysis/*.json (esito embedded).
Coverage gate: >=95% of eligible no_convert transcripts. Convert = control group, non-blocking.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json

PROJECT_ROOT = Path(__file__).parent.parent
NV_DIR = PROJECT_ROOT / "data" / "02c_nv_analysis"
MANIFEST = PROJECT_ROOT / "data" / "00_split.json"
CLEANED_DIR = PROJECT_ROOT / "data" / "01_cleaned"
OUT = PROJECT_ROOT / "data" / "06_nv_pivot.json"

ENUM_FIELDS = ["caller_expectation", "breakdown_stage", "conversion_blocker", "salvageable", "confidence"]
TOP_FORNITORI = 10


def is_nv_target(row: dict) -> bool:
    url = row.get("url") or ""
    return "papernest.it" in url and "numero-verde" in url


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cleaned_ids = {p.stem for p in CLEANED_DIR.glob("*.txt")}
    eligible = {
        esito: [r for r in manifest if is_nv_target(r) and r["esito"] == esito and r["row_id"] in cleaned_ids]
        for esito in ("no_convert", "convert")
    }

    records = []
    for path in sorted(NV_DIR.glob("*.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        rec["row_id"] = path.stem
        records.append(rec)

    by_esito = {"no_convert": [], "convert": []}
    for rec in records:
        if rec.get("esito") in by_esito:
            by_esito[rec["esito"]].append(rec)

    n_nc, n_cv = len(by_esito["no_convert"]), len(by_esito["convert"])
    elig_nc = len(eligible["no_convert"])
    coverage_nc = n_nc / elig_nc if elig_nc else 0.0

    pivot = {
        "coverage": {
            "eligible_no_convert": elig_nc,
            "eligible_convert": len(eligible["convert"]),
            "done_no_convert": n_nc,
            "done_convert": n_cv,
            "coverage_no_convert_pct": round(coverage_nc * 100, 1),
            "gate_95_passed": coverage_nc >= 0.95,
        },
        "counts": {},
        "rates_comparison": {},
        "thought_calling_supplier": {},
        "sankey": {},
        "blocker_by_fornitore": {},
        "evidence_samples": {},
    }

    for field in ENUM_FIELDS:
        pivot["counts"][field] = {
            esito: dict(Counter(r[field] for r in recs).most_common())
            for esito, recs in by_esito.items()
        }

    for esito, recs in by_esito.items():
        n = len(recs)
        true_count = sum(1 for r in recs if r.get("thought_calling_supplier"))
        pivot["thought_calling_supplier"][esito] = {
            "true": true_count,
            "total": n,
            "pct": round(true_count / n * 100, 1) if n else 0.0,
        }

    # convert-vs-no_convert rate deltas per enum value (the causal comparison)
    for field in ("caller_expectation", "breakdown_stage", "conversion_blocker"):
        rows = {}
        values = set(pivot["counts"][field]["no_convert"]) | set(pivot["counts"][field]["convert"])
        for value in sorted(values):
            nc_count = pivot["counts"][field]["no_convert"].get(value, 0)
            cv_count = pivot["counts"][field]["convert"].get(value, 0)
            rows[value] = {
                "no_convert_pct": round(nc_count / n_nc * 100, 1) if n_nc else 0.0,
                "convert_pct": round(cv_count / n_cv * 100, 1) if n_cv else 0.0,
            }
        pivot["rates_comparison"][field] = rows

    # sankey expectation -> stage -> blocker (no_convert only)
    links = Counter()
    for rec in by_esito["no_convert"]:
        links[("exp:" + rec["caller_expectation"], "stage:" + rec["breakdown_stage"])] += 1
        links[("stage:" + rec["breakdown_stage"], "blk:" + rec["conversion_blocker"])] += 1
    pivot["sankey"]["links"] = [
        {"from": src, "to": dst, "flow": flow} for (src, dst), flow in sorted(links.items(), key=lambda kv: -kv[1])
    ]

    top_forn = [f for f, _ in Counter(r.get("fornitore", "unknown") for r in by_esito["no_convert"]).most_common(TOP_FORNITORI)]
    matrix = defaultdict(lambda: defaultdict(int))
    for rec in by_esito["no_convert"]:
        forn = rec.get("fornitore", "unknown")
        if forn in top_forn:
            matrix[forn][rec["conversion_blocker"]] += 1
    pivot["blocker_by_fornitore"] = {f: dict(matrix[f]) for f in top_forn}

    # up to 3 evidence quotes per blocker for the report (no_convert, skip placeholder)
    samples = defaultdict(list)
    for rec in by_esito["no_convert"]:
        blocker = rec["conversion_blocker"]
        quote = rec.get("blocker_evidence", "")
        if len(samples[blocker]) < 3 and quote and "Non emerge" not in quote:
            samples[blocker].append({"row_id": rec["row_id"], "quote": quote[:300]})
    pivot["evidence_samples"] = dict(samples)

    atomic_write_json(OUT, pivot)
    print(f"[nv-aggregate] no_convert={n_nc}/{elig_nc} ({pivot['coverage']['coverage_no_convert_pct']}%) "
          f"convert={n_cv}/{len(eligible['convert'])}")
    print(f"[nv-aggregate] gate >=95% no_convert: {'PASS' if pivot['coverage']['gate_95_passed'] else 'FAIL'}")
    print(f"[nv-aggregate] wrote {OUT}")
    if not pivot["coverage"]["gate_95_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
