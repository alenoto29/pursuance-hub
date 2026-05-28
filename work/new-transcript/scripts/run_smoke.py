"""End-to-end smoke test su fixture 30 sample.

Lancia 00 → 02 → 03 → 04 → 05 sequenziale, su sample_30.csv. NO step 01 (skip cleaning, copia raw → cleaned).
Tempo target: <5 min. Costo target: <$2.
"""
from __future__ import annotations
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


def main():
    smoke_root = PROJECT_ROOT / "data" / "_smoke"
    if smoke_root.exists():
        shutil.rmtree(smoke_root)
    smoke_root.mkdir(parents=True)

    sample_csv = PROJECT_ROOT / "tests" / "fixtures" / "sample_30.csv"
    if not sample_csv.exists():
        print(f"ERROR: fixture {sample_csv} mancante. Lanciare Task 3 step 1.", file=sys.stderr)
        sys.exit(1)

    manifest = smoke_root / "00_split.json"
    raw_dir = smoke_root / "00_raw_transcripts"
    cleaned_dir = smoke_root / "01_cleaned"
    painpoints_dir = smoke_root / "02_painpoints"
    topics = smoke_root / "03_topics.json"
    pivot = smoke_root / "04_pivot.json"
    errors = smoke_root / "errors.jsonl"
    html_out = PROJECT_ROOT / "output" / "dashboard_smoke.html"

    py = sys.executable

    print("=" * 50)
    print("STEP 00")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "00_load_split.py"),
                            "--csv", str(sample_csv), "--manifest", str(manifest),
                            "--raw-dir", str(raw_dir)])

    print("\n" + "=" * 50)
    print("STEP 01 (SKIP — copia raw → cleaned per smoke)")
    print("=" * 50)
    cleaned_dir.mkdir(parents=True, exist_ok=True)
    for f in raw_dir.glob("*.txt"):
        shutil.copy(f, cleaned_dir / f.name)
    print(f"Copied {len(list(cleaned_dir.glob('*.txt')))} files to {cleaned_dir}")

    print("\n" + "=" * 50)
    print("STEP 02 (extraction Sonnet)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "02_extract_painpoints.py"),
                            "--manifest", str(manifest), "--cleaned-dir", str(cleaned_dir),
                            "--out-dir", str(painpoints_dir), "--errors-file", str(errors),
                            "--workers", "5"])

    print("\n" + "=" * 50)
    print("STEP 03 (cluster + label)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "03_cluster_topics.py"),
                            "--painpoints-dir", str(painpoints_dir), "--out", str(topics),
                            "--min-cluster-size", "2"])  # cluster size minore per 30 sample

    print("\n" + "=" * 50)
    print("STEP 04 (aggregate)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "04_aggregate.py"),
                            "--manifest", str(manifest), "--painpoints-dir", str(painpoints_dir),
                            "--topics", str(topics), "--out", str(pivot)])

    print("\n" + "=" * 50)
    print("STEP 05 (dashboard)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "05_dashboard.py"),
                            "--pivot", str(pivot), "--out", str(html_out)])

    print("\n" + "=" * 50)
    print(f"SMOKE OK. Dashboard: {html_out}")
    print(f"open {html_out}")
    print("=" * 50)


if __name__ == "__main__":
    main()
