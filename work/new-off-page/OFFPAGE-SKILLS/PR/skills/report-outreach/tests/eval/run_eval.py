#!/usr/bin/env python3
"""run_eval.py — eval scoring vs golden set (D11).

Golden = review umana riga-per-riga di un run (keep / drop / missing), formato:
  tests/eval/golden_<slug>.json
  {
    "run_dir": "runs/nucleare",
    "keep":    ["email1@x.it", ...],     // righe del CSV confermate
    "drop":    ["email2@y.it", ...],     // righe del CSV bocciate
    "missing": ["Nome Cognome <dominio>", ...]   // chi mancava (solo report)
  }

Metriche:
  - overlap@N    = |csv ∩ keep| / |keep|
  - keep_rank    = posizione media (1-based) dei keep nel CSV (più bassa = meglio)
  - drop_rank    = posizione media dei drop (più ALTA = meglio: i bocciati in fondo)
Report per weights_version: i pesi si toccano SOLO se overlap/keep_rank migliorano.

Uso: python3 tests/eval/run_eval.py --golden tests/eval/golden_nucleare.json
"""
import argparse
import csv
import json
from pathlib import Path


def evaluate(rows: list, golden: dict) -> dict:
    emails = [(r.get("email") or "").lower() for r in rows]
    keep = [e.lower() for e in golden.get("keep", [])]
    drop = [e.lower() for e in golden.get("drop", [])]

    hit = [e for e in keep if e in emails]
    overlap = len(hit) / len(keep) if keep else None
    keep_ranks = [emails.index(e) + 1 for e in hit]
    drop_ranks = [emails.index(e) + 1 for e in drop if e in emails]
    return {
        "overlap": round(overlap, 3) if overlap is not None else None,
        "keep_found": len(hit), "keep_total": len(keep),
        "keep_rank_avg": round(sum(keep_ranks) / len(keep_ranks), 1) if keep_ranks else None,
        "drop_rank_avg": round(sum(drop_ranks) / len(drop_ranks), 1) if drop_ranks else None,
        "missing_reported": len(golden.get("missing", [])),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", required=True)
    args = ap.parse_args()

    golden = json.loads(Path(args.golden).read_text(encoding="utf-8"))
    run_dir = Path(args.golden).resolve().parents[2] / golden["run_dir"] \
        if not Path(golden["run_dir"]).is_absolute() else Path(golden["run_dir"])
    csvs = sorted((run_dir / "OUTPUT").glob("*.csv"))
    if not csvs:
        raise SystemExit(f"CSV mancante in {run_dir}/OUTPUT")
    with csvs[0].open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    weights_version = rows[0].get("weights_version", "?") if rows else "?"
    result = evaluate(rows, golden)
    result["weights_version"] = weights_version
    result["csv"] = str(csvs[0])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
