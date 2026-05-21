#!/usr/bin/env python3
"""Run all content-dedup-cluster-kit auto-rewrite tests."""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = ["test_protected_tokens.py", "test_node_segmenter.py", "test_auto_rewrite.py"]

if __name__ == "__main__":
    failed = False
    for t in TESTS:
        print(f"\n=== {t} ===")
        try:
            runpy.run_path(str(HERE / t), run_name="__main__")
        except Exception as exc:  # noqa: BLE001
            print(f"FAILED {t}: {exc}")
            failed = True
    sys.exit(1 if failed else 0)
