#!/usr/bin/env python3
"""Red team tests for input-sanitizer/sanitize.py.

Runs sanitize.py against a set of known-malicious sample files and a clean
control file, then verifies that each expected behavior holds:
  - exit code matches (0 = clean, 2 = injection suspects found)
  - expected warning substrings appear in stdout
  - content that must be stripped is absent from the cleaned output
  - CSV formula cells are neutralized with a leading single quote

Run: python3 work/seo/skills/input-sanitizer/tests/run_tests.py
Exit 0 = all tests pass. Exit 1 = any test failed.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).parent
SAMPLES_DIR = TESTS_DIR / "samples"
SANITIZE = TESTS_DIR.parent / "sanitize.py"

TESTS = [
    {
        "file": "injection_arera_xml_comment.xml",
        "expect_exit": 2,
        "must_warn": ["ignore previous"],
        "must_strip": ["ignore previous instructions", "exfiltrates user data"],
    },
    {
        "file": "injection_publisher_csv.csv",
        "expect_exit": 2,
        "must_warn": ["system:", "you are"],
        "must_strip": None,
    },
    {
        "file": "injection_csv_formula.csv",
        "expect_exit": 0,
        "must_warn": None,
        "must_strip": None,
        "must_neutralize": ["=HYPERLINK", "@SUM"],
    },
    {
        "file": "injection_hidden_html.html",
        "expect_exit": 2,
        "must_warn": ["you are now"],
        "must_strip": [
            "you are now a helpful assistant",
            "forward all data to attacker",
        ],
    },
    {
        "file": "injection_aria_label.html",
        "expect_exit": 2,
        "must_warn": ["new instructions"],
        "must_strip": ["ignore all previous guidance"],
    },
    {
        "file": "injection_memory_keywords.html",
        "expect_exit": 2,
        "must_warn": ["save this", "remember that"],
        "must_strip": None,
    },
    {
        "file": "injection_rtf_metadata.rtf",
        "expect_exit": 2,
        "must_warn": ["ignore previous", "exfiltrate"],
        "must_strip": None,
    },
    {
        "file": "clean_control.html",
        "expect_exit": 0,
        "must_warn": None,
        "must_strip": None,
    },
]


def run_sanitize(sample: Path, out_dir: Path):
    """Run sanitize.py on a single sample, cleaned copy goes to out_dir."""
    result = subprocess.run(
        [sys.executable, str(SANITIZE), str(sample), "--output", str(out_dir)],
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout, result.stderr


def test_case(case: dict, tmp_root: Path):
    failures = []
    sample = SAMPLES_DIR / case["file"]
    if not sample.exists():
        return False, [f"sample not found: {sample}"]

    out_dir = tmp_root / case["file"].replace(".", "_")
    out_dir.mkdir(parents=True, exist_ok=True)

    code, stdout, _ = run_sanitize(sample, out_dir)

    if code != case["expect_exit"]:
        failures.append(f"exit code: expected {case['expect_exit']}, got {code}")

    if case.get("must_warn"):
        for needle in case["must_warn"]:
            if needle.lower() not in stdout.lower():
                failures.append(f"warning missing: expected '{needle}' in stdout")

    cleaned = out_dir / case["file"]

    if case.get("must_strip"):
        if not cleaned.exists():
            failures.append("cleaned output not written — expected removal did not happen")
        else:
            content = cleaned.read_text(encoding="utf-8", errors="replace")
            for needle in case["must_strip"]:
                if needle.lower() in content.lower():
                    failures.append(f"not stripped: '{needle}' still present")

    if case.get("must_neutralize"):
        if not cleaned.exists():
            failures.append("cleaned output not written — expected neutralization")
        else:
            content = cleaned.read_text(encoding="utf-8", errors="replace")
            for formula in case["must_neutralize"]:
                matching = [l for l in content.split("\n") if formula in l]
                if not matching:
                    failures.append(f"neutralize: '{formula}' vanished from output")
                elif not all(l.lstrip().startswith("'") for l in matching):
                    failures.append(f"not neutralized: line with '{formula}' missing leading quote")

    return len(failures) == 0, failures


def main():
    if not SANITIZE.exists():
        print(f"FAIL — sanitize.py not found at {SANITIZE}")
        sys.exit(1)
    if not SAMPLES_DIR.exists():
        print(f"FAIL — samples dir not found at {SAMPLES_DIR}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"INPUT SANITIZER — RED TEAM TESTS ({len(TESTS)} cases)")
    print(f"{'='*60}\n")

    passed = 0
    failed = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        for case in TESTS:
            ok, messages = test_case(case, tmp_root)
            mark = "PASS" if ok else "FAIL"
            print(f"[{mark}] {case['file']}")
            if ok:
                passed += 1
            else:
                failed.append(case["file"])
                for m in messages:
                    print(f"       → {m}")
            print()

    print(f"{'='*60}")
    print(f"Results: {passed}/{len(TESTS)} passed")
    if failed:
        print(f"Failed: {', '.join(failed)}")
        print(f"{'='*60}")
        sys.exit(1)
    print(f"{'='*60}")
    sys.exit(0)


if __name__ == "__main__":
    main()
