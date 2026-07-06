"""run_pipeline.py — orchestratore end-to-end content-dedup-batch.

Pipeline:
1. pre-check (working tree pulito, scripts esistenti)
2. baseline (similarity check)
3. nonsense fix (rewrite_nonsense_italian.py)
4. diversification (rewrite_p_diversify.py)
5. re-measure
6. report

Usage:
  python3 run_pipeline.py                           # tutti i file, default threshold
  python3 run_pipeline.py --random 6 --seed 42      # 6 file random deterministici
  python3 run_pipeline.py --files a.html,b.html     # batch esplicito
  python3 run_pipeline.py --dry-run                 # solo misura
"""
from __future__ import annotations
import argparse
import datetime
import glob
import json
import random
import re
import subprocess
import sys
from pathlib import Path

THIS = Path(__file__).resolve()
ROOT = THIS.parents[3]  # pag-verticali-offerte
CHECKER_DIR = ROOT / "skills" / "content-differentiation-checker" / "scripts"

CHECK = CHECKER_DIR / "check_similarity.py"
NONSENSE = CHECKER_DIR / "rewrite_nonsense_italian.py"
DIVERSIFY = CHECKER_DIR / "rewrite_p_diversify.py"

REPORTS_DIR = ROOT / "reports"


def fail(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def run(cmd, capture=False):
    print(f"\n$ {' '.join(str(c) for c in cmd)}")
    if capture:
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode not in (0, 1):  # 1 = check_similarity FAIL but still produced output
            print(r.stderr, file=sys.stderr)
            fail(f"command failed (rc={r.returncode})")
        return r.stdout
    else:
        r = subprocess.run(cmd)
        return r.returncode


def precheck():
    git_root = ROOT.parent.parent  # pursuance-hub
    res = subprocess.run(
        ["git", "-C", str(git_root), "status", "--porcelain"],
        capture_output=True, text=True,
    )
    if res.stdout.strip():
        fail("working tree not clean — commit or stash before running")
    for p in (CHECK, NONSENSE, DIVERSIFY):
        if not p.exists():
            fail(f"missing script: {p}")


def discover_batch(args):
    """Return list of paths in scope based on args."""
    all_files = sorted(
        glob.glob(str(ROOT / "fornitori-vert" / "*" / "builds" / "*" / "codice_*.html"))
        + glob.glob(str(ROOT / "offerte-vert" / "skills" / "generate-vertical-page" / "output" / "*" / "codice_*.html"))
        + [str(ROOT / "offerte-vert" / "pages" / "luce" / "01_intro.html"),
           str(ROOT / "offerte-vert" / "pages" / "luce" / "luce_testo.html")]
    )
    all_files = [f for f in all_files if "WORKING" not in f and "/.tmp/" not in f]

    if args.files:
        wanted = set(args.files.split(","))
        return [f for f in all_files if any(w in f for w in wanted)]
    if args.random:
        seed = args.seed if args.seed is not None else 0
        rng = random.Random(seed)
        return sorted(rng.sample(all_files, min(args.random, len(all_files))))
    return all_files


def parse_check_output(stdout: str) -> dict:
    """Parse human-readable check_similarity output to extract violations + max sim per group."""
    groups = {}
    cur = None
    for line in stdout.splitlines():
        m = re.match(r'\[(\w+)\] Units in scope: (\d+)', line)
        if m:
            cur = m.group(1)
            groups[cur] = {"units": int(m.group(2)), "violations": 0, "max_sim": 0.0}
            continue
        m = re.match(r'PASS: all pairs are below threshold\. Max similarity: ([\d.]+)', line)
        if m and cur:
            groups[cur]["max_sim"] = float(m.group(1))
            groups[cur]["violations"] = 0
            continue
        m = re.match(r'FAIL: (\d+) pair\(s\) above threshold', line)
        if m and cur:
            groups[cur]["violations"] = int(m.group(1))
            continue
        # capture max sim from top pairs section
        m = re.match(r'\s*-\s+sim=([\d.]+)\s+', line)
        if m and cur and groups[cur]["max_sim"] == 0.0:
            groups[cur]["max_sim"] = float(m.group(1))
    return groups


def measure(threshold):
    out = run([sys.executable, str(CHECK), "--root", str(ROOT), "--threshold", str(threshold), "--top", "5"], capture=True)
    return parse_check_output(out)


def write_report(baseline, final, files, threshold, iterations):
    REPORTS_DIR.mkdir(exist_ok=True)
    date = datetime.date.today().isoformat()
    fp = REPORTS_DIR / f"content-dedup-batch-{date}.md"

    def fmt_state(name, s):
        if s is None:
            return f"- {name}: (skipped)"
        return f"- {name}: max sim {s.get('max_sim', 0):.3f}, violations {s.get('violations', 0)}/units {s.get('units', 0)}"

    content = f"""# Content Dedup Batch — {date}

## Input

- Batch: {len(files)} files
- Threshold: {threshold} (target diff >= {(1-threshold)*100:.0f}%)
- Iterations: {iterations}

## Baseline

{chr(10).join(fmt_state(g, baseline.get(g)) for g in ('intro', 'text', 'page'))}

## Final

{chr(10).join(fmt_state(g, final.get(g)) for g in ('intro', 'text', 'page'))}

## Verdict

{ 'PASS' if all(s.get('violations',0)==0 for s in final.values()) else 'FAIL' }

## Files in batch

```
{chr(10).join(str(Path(f).relative_to(ROOT)) for f in files)}
```
"""
    fp.write_text(content, encoding="utf-8")
    print(f"\nreport: {fp.relative_to(ROOT.parent.parent)}")
    return fp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", default=False)
    ap.add_argument("--random", type=int)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--files", type=str, help="comma-separated paths/substrings")
    ap.add_argument("--threshold", type=float, default=0.15)
    ap.add_argument("--max-iter", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-nonsense", action="store_true")
    ap.add_argument("--skip-diversify", action="store_true")
    ap.add_argument("--skip-precheck", action="store_true")
    args = ap.parse_args()

    if not args.skip_precheck:
        precheck()

    files = discover_batch(args)
    print(f"\nBatch: {len(files)} files")

    print("\n=== STEP 1: baseline measure ===")
    baseline = measure(args.threshold)
    print(json.dumps(baseline, indent=2))

    if args.dry_run:
        print("\n[dry-run] stopping after baseline")
        return 0

    final = baseline
    for it in range(args.max_iter):
        violations = sum(s.get("violations", 0) for s in final.values())
        if violations == 0:
            print(f"\n[iter {it}] no violations, stopping")
            break
        print(f"\n=== ITER {it+1}: applying fixes (violations={violations}) ===")

        if not args.skip_nonsense:
            print("\n--- nonsense italian fix ---")
            run([sys.executable, str(NONSENSE)])

        if not args.skip_diversify:
            print("\n--- diversification ---")
            run([sys.executable, str(DIVERSIFY)])

        print("\n--- re-measure ---")
        new_state = measure(args.threshold)
        print(json.dumps(new_state, indent=2))
        # if state didn't improve, stop
        new_viol = sum(s.get("violations", 0) for s in new_state.values())
        if new_viol >= violations:
            print(f"\n[iter {it+1}] no improvement ({violations} -> {new_viol}), stopping")
            final = new_state
            break
        final = new_state

    report_path = write_report(baseline, final, files, args.threshold, it + 1 if 'it' in locals() else 0)

    final_viol = sum(s.get("violations", 0) for s in final.values())
    print(f"\nFINAL: {final_viol} violations across {sum(s.get('units',0) for s in final.values())} units")
    return 0 if final_viol == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
