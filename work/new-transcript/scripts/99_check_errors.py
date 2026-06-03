"""Report coverage step 01/02 + errori accumulati in errors.jsonl."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from pathlib import Path


def coverage(raw_dir: Path, out_dir: Path, ext: str = ".txt") -> dict:
    raw = {p.stem for p in raw_dir.glob(f"*{ext}")}
    done = {p.stem for p in out_dir.glob(f"*{ext}")}
    missing = sorted(raw - done)
    extra = sorted(done - raw)
    return {
        "raw_count": len(raw),
        "done_count": len(done),
        "missing_count": len(missing),
        "extra_count": len(extra),
        "coverage_pct": round((len(done) / len(raw) * 100) if raw else 0.0, 2),
        "missing": missing[:50],  # top 50 mancanti, troncato
    }


def errors_summary(errors_file: Path) -> dict:
    if not errors_file.exists():
        return {"total_errors": 0, "by_step": {}, "by_class": {}}
    rows = []
    with open(errors_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return {
        "total_errors": len(rows),
        "by_step": dict(Counter(r.get("step", "?") for r in rows)),
        "by_class": dict(Counter(r.get("error_class", "?") for r in rows)),
        "recent_5": rows[-5:],
    }


def main():
    project_root = Path(__file__).parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=project_root / "data")
    args = parser.parse_args()

    print("=" * 60)
    print("STEP 01 — Cleaning (Cline+Qwen)")
    print("=" * 60)
    cov01 = coverage(args.data_dir / "00_raw_transcripts", args.data_dir / "01_cleaned", ext=".txt")
    print(f"  raw:      {cov01['raw_count']}")
    print(f"  done:     {cov01['done_count']}")
    print(f"  missing:  {cov01['missing_count']}")
    print(f"  coverage: {cov01['coverage_pct']}%")
    if cov01["missing"] and cov01["missing_count"] <= 20:
        print(f"  missing IDs: {cov01['missing']}")

    print()
    print("=" * 60)
    print("STEP 02 — Painpoint extraction (Sonnet)")
    print("=" * 60)
    # i file in 02 sono .json, in 01 sono .txt → compara basename
    raw01 = {p.stem for p in (args.data_dir / "01_cleaned").glob("*.txt")}
    done02 = {p.stem for p in (args.data_dir / "02_painpoints").glob("*.json")}
    print(f"  source (01_cleaned): {len(raw01)}")
    print(f"  done (02_painpoints): {len(done02)}")
    print(f"  missing:              {len(raw01 - done02)}")
    if raw01:
        print(f"  coverage:             {round(len(done02 & raw01) / len(raw01) * 100, 2)}%")

    print()
    print("=" * 60)
    print("STEP 02b — Call brief extraction (MiniMax M3)")
    print("=" * 60)
    done02b = {p.stem for p in (args.data_dir / "02_call_briefs").glob("*.json")}
    print(f"  source (01_cleaned): {len(raw01)}")
    print(f"  done (02_call_briefs): {len(done02b)}")
    print(f"  missing:               {len(raw01 - done02b)}")
    if raw01:
        print(f"  coverage:              {round(len(done02b & raw01) / len(raw01) * 100, 2)}%")

    print()
    print("=" * 60)
    print("ERRORS LOG")
    print("=" * 60)
    err = errors_summary(args.data_dir / "errors.jsonl")
    print(f"  total errors logged: {err['total_errors']}")
    print(f"  by step:  {err['by_step']}")
    print(f"  by class: {err['by_class']}")
    if err.get("recent_5"):
        print(f"  recent 5:")
        for e in err["recent_5"]:
            print(f"    {e.get('ts', '?')[:19]} | step={e.get('step')} | row={e.get('row_id')} | {e.get('error_class')}: {e.get('msg', '')[:80]}")


if __name__ == "__main__":
    main()
