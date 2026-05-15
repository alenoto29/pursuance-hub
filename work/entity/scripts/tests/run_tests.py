"""Esegue tutti i test della pipeline IA fornitori v2. Output pass/fail."""
import pathlib
import subprocess
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
TEST_FILES = [
    "test_lib.py",
    "test_parse_export.py",
    "test_fornitori_subset.py",
    "test_report.py",
    "test_viz.py",
]


def main():
    failed = []
    for name in TEST_FILES:
        path = TESTS_DIR / name
        if not path.exists():
            print(f"{name.removesuffix('.py')}: SKIP (non ancora creato)")
            continue
        result = subprocess.run([sys.executable, str(path)],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"{name.removesuffix('.py')}: FAIL")
            print(result.stdout.strip())
            print(result.stderr.strip())
            failed.append(name)
    print("-" * 40)
    if failed:
        print(f"FAILED: {len(failed)} — {failed}")
        sys.exit(1)
    print("ALL PASS")


if __name__ == "__main__":
    main()
