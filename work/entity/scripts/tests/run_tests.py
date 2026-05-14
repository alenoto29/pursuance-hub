"""Esegue tutti i test della pipeline IA fornitori. Output pass/fail."""
import pathlib
import subprocess
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
TEST_FILES = [
    "test_lib.py",
    "test_crawl_hp.py",
    "test_build_graph.py",
    "test_hop_bfs.py",
    "test_subset.py",
    "test_report.py",
    "test_viz.py",
]


def main():
    failed = []
    for name in TEST_FILES:
        path = TESTS_DIR / name
        result = subprocess.run([sys.executable, str(path)],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"{name}: FAIL")
            print(result.stdout.strip())
            print(result.stderr.strip())
            failed.append(name)
    print("-" * 40)
    if failed:
        print(f"FAILED: {len(failed)}/{len(TEST_FILES)} — {failed}")
        sys.exit(1)
    print(f"ALL PASS ({len(TEST_FILES)} file di test)")


if __name__ == "__main__":
    main()
