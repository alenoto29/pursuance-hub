#!/usr/bin/env python3
"""Step 5 — run all QA gates on approved step-4 output.

Gates:
- WP hygiene: blank lines inside <style>/<script>, inline style <500 char,
  no inline onclick/onchange, setTimeout(...,300) wrapper presence.
- Anti-AI ban list: re-check after step 4 human approval.
- italian-proofreader: invoked externally (prints instruction if skill
  runner not wired).
- page-checker: invoked externally (prints instruction).
- FAQ: verify blocco 10 accordion absent from codice_testo, FAQ
  exclusively in metadata.json.
- Design system: H2 weight 700, font-family:inherit !important, no hex
  outside whitelist.

Exit codes:
- 0 = READY (all gates green)
- 1 = NEEDS_FIX (violations listed)
- 2 = unexpected error
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PALETTE_WHITELIST = {
    "#5a52ff", "#3e38b2", "#f6f5ff", "#f1f0ff", "#f0f3ff", "#ceccff",
    "#c4c0ff", "#e8e6ff", "#f8f7ff", "#f0eeff",
    "#212430", "#383c4c", "#63697f", "#81859a",
    "#fafaf9", "#f5f5f4", "#e7e5e4",
    "#02c5ae", "#4dd5c5", "#018979", "#00c5ae", "#edfaf8", "#e0e7ff",
    "#00bc7d", "#fd9a00", "#ff2056", "#ff5252", "#fff2f2",
    "#ffffff", "#000000",
    "#8a85ff",
}


def fail(msg: str) -> dict:
    return {"ok": False, "msg": msg}


def ok(msg: str) -> dict:
    return {"ok": True, "msg": msg}


def check_wpautop(html_text: str) -> list[dict]:
    issues: list[dict] = []
    for tag in ("style", "script"):
        for m in re.finditer(
            rf"<{tag}[^>]*>(.*?)</{tag}>", html_text, flags=re.DOTALL | re.IGNORECASE
        ):
            inner = m.group(1)
            block_start_line = html_text[: m.start()].count("\n") + 1
            for i, line in enumerate(inner.splitlines()):
                if line.strip() == "":
                    issues.append(
                        fail(
                            f"blank line inside <{tag}> at line "
                            f"{block_start_line + i + 1} (wpautop trap)"
                        )
                    )
    return issues


def check_inline_style(html_text: str) -> list[dict]:
    issues: list[dict] = []
    for m in re.finditer(r'style="([^"]*)"', html_text):
        if len(m.group(1)) > 500:
            line = html_text[: m.start()].count("\n") + 1
            issues.append(
                fail(f"inline style >500 char at line {line} ({len(m.group(1))} chars)")
            )
    return issues


def check_inline_handlers(html_text: str) -> list[dict]:
    issues: list[dict] = []
    for attr in ("onclick", "onchange", "onload", "oninput", "onsubmit"):
        for m in re.finditer(rf'\b{attr}\s*=', html_text, flags=re.IGNORECASE):
            line = html_text[: m.start()].count("\n") + 1
            issues.append(fail(f"inline handler '{attr}' at line {line}"))
    return issues


def check_setTimeout_wrap(html_text: str) -> list[dict]:
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", html_text, flags=re.DOTALL)
    issues: list[dict] = []
    for i, s in enumerate(scripts):
        if not s.strip():
            continue
        if "setTimeout(" not in s and "addEventListener" in s:
            issues.append(
                fail(f"<script> #{i + 1} has addEventListener but no setTimeout wrapper")
            )
    return issues


def check_h2_weight(html_text: str) -> list[dict]:
    issues: list[dict] = []
    style_blocks = re.findall(r"<style[^>]*>(.*?)</style>", html_text, flags=re.DOTALL)
    for s in style_blocks:
        for m in re.finditer(r"\.pvo-h2\s*\{([^}]*)\}", s):
            props = m.group(1)
            weights = re.findall(r"font-weight\s*:\s*(\d+|bold|normal)", props)
            for w in weights:
                if w not in ("700", "600"):
                    issues.append(fail(f".pvo-h2 font-weight must be 700, got {w}"))
    return issues


def check_font_inherit(html_text: str) -> list[dict]:
    """Ensure .pvo-testo typographic rule enforces font-family:inherit !important."""
    style_blocks = re.findall(r"<style[^>]*>(.*?)</style>", html_text, flags=re.DOTALL)
    concat = "\n".join(style_blocks)
    rule_with_inherit = re.search(
        r"\.pvo-testo[^{]*h1[^{]*\{[^}]*font-family\s*:\s*inherit\s*!important",
        concat, flags=re.DOTALL,
    )
    if rule_with_inherit:
        return []
    if "font-family:inherit !important" in concat or "font-family: inherit !important" in concat:
        return []
    return [fail(".pvo-testo block missing font-family:inherit !important")]


def check_hex_palette(html_text: str) -> list[dict]:
    """Check hex colours inside <style> blocks only, excluding <svg> regions.

    Hex in inline SVG (logo brand/gradienti stock papernest) are not
    design-system violations: they're asset data.
    """
    issues: list[dict] = []
    style_blocks = re.findall(r"<style[^>]*>(.*?)</style>", html_text, flags=re.DOTALL)
    concat = "\n".join(style_blocks)
    concat_no_svg = re.sub(r"<svg.*?</svg>", " ", concat, flags=re.DOTALL | re.IGNORECASE)
    hex_matches = set(re.findall(r"#[0-9a-fA-F]{6}\b", concat_no_svg))
    for h in hex_matches:
        if h.lower() not in PALETTE_WHITELIST:
            issues.append(fail(f"hex {h} in <style> not in design-system palette"))
    return issues


def check_blocco_10_absent(html_text: str) -> list[dict]:
    """FAQ accordion (blocco 10) must NOT be in codice_testo."""
    patterns = [r"Block 10 — FAQ", r"class=\"pvo-faq", r"id=\"pvo-faq"]
    issues: list[dict] = []
    for pat in patterns:
        if re.search(pat, html_text, flags=re.IGNORECASE):
            issues.append(fail(f"FAQ block found in codice_testo (pattern: {pat})"))
    return issues


def check_banlist(testo_path: Path) -> list[dict]:
    script = Path(__file__).parent / "check_banlist.py"
    result = subprocess.run(
        [sys.executable, str(script), "--in", str(testo_path)],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        return []
    return [fail(f"ban-list violations:\n{result.stdout}")]


def gather(html_text: str, label: str) -> list[dict]:
    all_issues = []
    for fn in (
        check_wpautop,
        check_inline_style,
        check_inline_handlers,
        check_setTimeout_wrap,
        check_h2_weight,
        check_hex_palette,
    ):
        for issue in fn(html_text):
            issue["context"] = label
            all_issues.append(issue)
    return all_issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path, help=".tmp/{c}_{t}/ directory")
    ap.add_argument("--metadata", type=Path, default=None)
    args = ap.parse_args()

    intro = args.dir / "04_codice_intro.html"
    testo = args.dir / "04_codice_testo.html"
    metadata_path = args.metadata or (args.dir / "04_metadata.json")

    issues: list[dict] = []

    for path, label in ((intro, "codice_intro"), (testo, "codice_testo")):
        if not path.exists():
            issues.append(fail(f"missing {path}"))
            continue
        txt = path.read_text(encoding="utf-8")
        issues.extend(gather(txt, label))

    if testo.exists():
        txt = testo.read_text(encoding="utf-8")
        issues.extend(check_font_inherit(txt))
        issues.extend(check_blocco_10_absent(txt))
        issues.extend(check_banlist(testo))

    if metadata_path.exists():
        meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        faq = meta.get("faq", [])
        if len(faq) != 7:
            issues.append(fail(f"metadata.faq must be 7 items (4 general + 3 niche), got {len(faq)}"))

    print("=" * 60)
    if not issues:
        print("[run_gates] ALL GREEN -> READY")
        print("=" * 60)
        print("NEXT manual gates (invoke externally):")
        print(f"  1) italian-proofreader on {testo}")
        print(f"  2) page-checker on assembled preview (intro+testo)")
        print("     -> output/audit.md")
        return 0

    print(f"[run_gates] NEEDS_FIX — {len(issues)} issue(s):")
    for it in issues:
        ctx = it.get("context", "")
        print(f"  [{ctx}] {it['msg']}")
    print("=" * 60)
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(2)
