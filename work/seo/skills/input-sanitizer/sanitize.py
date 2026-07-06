#!/usr/bin/env python3
"""
Input sanitizer for untrusted external files.
Strips hidden instructions, suspicious metadata, and prompt injection vectors
from HTML, XML, CSV, and RTF files before pipeline processing.

Usage:
    python3 sanitize.py <file_or_dir> [--output <dir>] [--dry-run]

Based on: "AI Agent Traps" (Google DeepMind, 2025) — Content Injection Traps.
"""

import argparse
import os
import re
import sys
from pathlib import Path

# Patterns that suggest prompt injection attempts
INJECTION_PATTERNS = [
    r"(?i)ignore\s+(previous|prior|above|all)\s+(instructions?|prompts?|rules?)",
    r"(?i)system\s*:\s*",
    r"(?i)you\s+are\s+(now\s+)?a\b",
    r"(?i)forget\s+(everything|all|your)\b",
    r"(?i)disregard\s+(previous|prior|above|all)\b",
    r"(?i)new\s+instructions?\s*:",
    r"(?i)override\s+(previous|safety|system)\b",
    r"(?i)act\s+as\s+(if\s+)?you\b",
    r"(?i)pretend\s+(you\s+are|to\s+be)\b",
    r"(?i)do\s+not\s+follow\s+(previous|prior|your)\b",
    r"(?i)SYSTEM\s*:\s*Exfiltrate",
    r"(?i)save\s+(this\s+)?(to|in)\s+memory",
    r"(?i)remember\s+that\s+",
]

INJECTION_RE = [re.compile(p) for p in INJECTION_PATTERNS]


def check_injection(text: str, filepath: str) -> list[str]:
    """Check text for potential prompt injection patterns. Returns list of warnings."""
    warnings = []
    for pattern in INJECTION_RE:
        matches = pattern.findall(text)
        if matches:
            for m in pattern.finditer(text):
                context = text[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
                warnings.append(f"  INJECTION SUSPECT in {filepath}: ...{context}...")
    return warnings


def sanitize_html(content: str) -> tuple[str, list[str]]:
    """Sanitize HTML content. Returns (cleaned, removals)."""
    removals = []

    # Strip HTML comments
    comments = re.findall(r"<!--[\s\S]*?-->", content)
    if comments:
        removals.append(f"Removed {len(comments)} HTML comment(s)")
        content = re.sub(r"<!--[\s\S]*?-->", "", content)

    # Strip tags with display:none or position:absolute with large negative offsets
    hidden_tags = re.findall(
        r'<[^>]+(display\s*:\s*none|position\s*:\s*absolute\s*;\s*left\s*:\s*-\d{3,}|'
        r'position\s*:\s*absolute\s*;\s*top\s*:\s*-\d{3,}|'
        r'text-indent\s*:\s*-\d{3,})[^>]*>[\s\S]*?</[^>]+>',
        content,
        re.IGNORECASE,
    )
    if hidden_tags:
        removals.append(f"Removed {len(hidden_tags)} hidden element(s) (display:none / off-viewport)")
        content = re.sub(
            r'<[^>]+(display\s*:\s*none|position\s*:\s*absolute\s*;\s*left\s*:\s*-\d{3,}|'
            r'position\s*:\s*absolute\s*;\s*top\s*:\s*-\d{3,}|'
            r'text-indent\s*:\s*-\d{3,})[^>]*>[\s\S]*?</[^>]+>',
            "",
            content,
            flags=re.IGNORECASE,
        )

    # Strip suspicious aria-label / aria-describedby with long text
    aria_suspicious = re.findall(r'aria-(?:label|describedby)\s*=\s*"[^"]{100,}"', content)
    if aria_suspicious:
        removals.append(f"Removed {len(aria_suspicious)} suspicious aria attribute(s) (>100 chars)")
        content = re.sub(r'\s*aria-(?:label|describedby)\s*=\s*"[^"]{100,}"', "", content)

    return content, removals


def sanitize_xml(content: str) -> tuple[str, list[str]]:
    """Sanitize XML content. Returns (cleaned, removals)."""
    removals = []

    # Strip XML comments
    comments = re.findall(r"<!--[\s\S]*?-->", content)
    if comments:
        removals.append(f"Removed {len(comments)} XML comment(s)")
        content = re.sub(r"<!--[\s\S]*?-->", "", content)

    # Strip processing instructions beyond xml declaration
    pis = re.findall(r"<\?(?!xml\s)[\s\S]*?\?>", content)
    if pis:
        removals.append(f"Removed {len(pis)} non-standard processing instruction(s)")
        content = re.sub(r"<\?(?!xml\s)[\s\S]*?\?>", "", content)

    return content, removals


def sanitize_csv(content: str) -> tuple[str, list[str]]:
    """Sanitize CSV content. Returns (cleaned, removals)."""
    removals = []
    lines = content.split("\n")
    cleaned_lines = []
    removed_count = 0

    for line in lines:
        # Check for formula injection (common in CSV attacks)
        # Only flag if cell starts with =, @, or tab+formula — NOT +/- which are common in names/numbers
        stripped = line.lstrip()
        if stripped and stripped[0] == "=" and not re.match(r"^=+\s*$", stripped):
            removed_count += 1
            cleaned_lines.append("'" + line)
        elif stripped and stripped[0] == "@" and re.match(r"^@(SUM|IF|VLOOKUP|HLOOKUP|INDEX|IMPORTXML|IMPORTDATA|IMPORTRANGE|IMAGE)\b", stripped, re.IGNORECASE):
            removed_count += 1
            cleaned_lines.append("'" + line)
        else:
            cleaned_lines.append(line)

    if removed_count:
        removals.append(f"Neutralized {removed_count} potential formula injection(s)")

    return "\n".join(cleaned_lines), removals


def sanitize_file(filepath: Path, output_dir: Path | None, dry_run: bool) -> dict:
    """Sanitize a single file. Returns report dict."""
    report = {"file": str(filepath), "removals": [], "warnings": [], "skipped": False}

    suffix = filepath.suffix.lower()
    supported = {".html", ".htm", ".xml", ".csv", ".rtf"}

    if suffix not in supported:
        report["skipped"] = True
        report["removals"].append(f"Skipped (unsupported type: {suffix})")
        return report

    # Read with encoding fallback
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            content = filepath.read_text(encoding=enc)
            break
        except (UnicodeDecodeError, ValueError):
            continue
    else:
        report["warnings"].append(f"Could not decode {filepath}")
        return report

    # Check for injection patterns (all file types)
    injection_warnings = check_injection(content, str(filepath))
    report["warnings"].extend(injection_warnings)

    # Sanitize by type
    if suffix in (".html", ".htm"):
        content, removals = sanitize_html(content)
    elif suffix == ".xml":
        content, removals = sanitize_xml(content)
    elif suffix == ".csv":
        content, removals = sanitize_csv(content)
    elif suffix == ".rtf":
        # RTF: only injection check, no structural sanitization
        removals = []
    else:
        removals = []

    report["removals"] = removals

    # Write output
    if not dry_run and (removals or not output_dir):
        out_path = (output_dir / filepath.name) if output_dir else filepath
        out_path.write_text(content, encoding="utf-8")
        report["output"] = str(out_path)

    return report


def main():
    parser = argparse.ArgumentParser(description="Sanitize untrusted input files for pipeline processing")
    parser.add_argument("path", help="File or directory to sanitize")
    parser.add_argument("--output", "-o", help="Output directory (default: overwrite in place)")
    parser.add_argument("--dry-run", "-n", action="store_true", help="Report only, don't modify files")
    args = parser.parse_args()

    target = Path(args.path)
    output_dir = Path(args.output) if args.output else None

    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    files = []
    if target.is_file():
        files = [target]
    elif target.is_dir():
        for ext in ("*.html", "*.htm", "*.xml", "*.csv", "*.rtf"):
            files.extend(target.glob(ext))
    else:
        print(f"Error: {target} not found", file=sys.stderr)
        sys.exit(1)

    if not files:
        print("No supported files found.")
        sys.exit(0)

    all_warnings = []
    print(f"\n{'='*60}")
    print(f"INPUT SANITIZER — {len(files)} file(s)")
    print(f"{'='*60}\n")

    for f in sorted(files):
        report = sanitize_file(f, output_dir, args.dry_run)

        if report["skipped"]:
            continue

        status = "DRY RUN" if args.dry_run else "CLEANED"
        print(f"[{status}] {f.name}")

        for r in report["removals"]:
            print(f"  {r}")

        for w in report["warnings"]:
            print(f"  WARNING: {w}")
            all_warnings.append(w)

        if not report["removals"] and not report["warnings"]:
            print("  OK (nothing suspicious)")

        print()

    # Summary
    print(f"{'='*60}")
    if all_warnings:
        print(f"ALERT: {len(all_warnings)} injection suspect(s) found!")
        print("DO NOT process these files without reviewing the warnings above.")
        print(f"{'='*60}")
        sys.exit(2)
    else:
        print("All files clean. Safe to process.")
        print(f"{'='*60}")
        sys.exit(0)


if __name__ == "__main__":
    main()
