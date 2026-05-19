#!/usr/bin/env python3
"""LanguageTool wrapper for syntactic/grammatical/period analysis on Italian text.

Severity mapping (deciso 2026-05-19, vedi vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md):
- blocking: GRAMMAR, TYPOS
- warning:  STYLE, REPETITIONS, REPETITIONS_STYLE, PUNCTUATION, REDUNDANCY
- filtered: TYPOGRAPHY (troppi falsi positivi su accenti curly/dritti su HTML)

Graceful degradation: se `language_tool_python` non installato o LanguageTool non
disponibile (Java mancante, network al primo download), ritorna status `UNAVAILABLE`
con findings vuoti e non blocca la pipeline.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from typing import Any


BLOCKING_CATEGORIES = {"GRAMMAR", "TYPOS"}
WARNING_CATEGORIES = {
    "STYLE",
    "REPETITIONS",
    "REPETITIONS_STYLE",
    "PUNCTUATION",
    "REDUNDANCY",
    "MISC",
    "CONFUSED_WORDS",
    "SEMANTICS",
}
FILTERED_CATEGORIES = {"TYPOGRAPHY"}

# Skip noisy rules on HTML/WP content (curly quotes, non-breaking spaces).
SKIP_RULE_IDS = {
    "WHITESPACE_RULE",
    "DOUBLE_PUNCTUATION",
    "UNPAIRED_BRACKETS",
}


@dataclass(frozen=True)
class LTFinding:
    line: int
    column: int
    rule_id: str
    category: str
    severity: str
    message: str
    context: str
    replacements: list[str] = field(default_factory=list)


def _classify(category: str) -> str | None:
    cat = category.upper()
    if cat in BLOCKING_CATEGORIES:
        return "blocking"
    if cat in WARNING_CATEGORIES:
        return "warning"
    return None


def _strip_html(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _line_column(text: str, offset: int) -> tuple[int, int]:
    prefix = text[:offset]
    line = prefix.count("\n") + 1
    last_nl = prefix.rfind("\n")
    column = offset - last_nl if last_nl >= 0 else offset + 1
    return line, column


def check_text(text: str, language: str = "it") -> dict[str, Any]:
    """Run LanguageTool on text. Returns dict with status + findings.

    Status values:
    - UNAVAILABLE: tool not installed or Java missing → skip gracefully
    - PASS:        zero findings
    - WARN:        only warning findings
    - FAIL:        at least one blocking finding
    """
    try:
        import language_tool_python  # type: ignore
    except ImportError:
        print(
            "[languagetool] WARN: language_tool_python not installed. "
            "Install: pip install language-tool-python",
            file=sys.stderr,
        )
        return {"status": "UNAVAILABLE", "findings": [], "blocking": 0, "warning": 0}

    try:
        tool = language_tool_python.LanguageTool(language)
    except Exception as exc:  # noqa: BLE001 — graceful fallback
        print(f"[languagetool] WARN: LanguageTool init failed ({exc}). Skipping.", file=sys.stderr)
        return {"status": "UNAVAILABLE", "findings": [], "blocking": 0, "warning": 0}

    stripped = _strip_html(text)
    try:
        matches = tool.check(stripped)
    except Exception as exc:  # noqa: BLE001
        print(f"[languagetool] WARN: check failed ({exc}). Skipping.", file=sys.stderr)
        try:
            tool.close()
        except Exception:  # noqa: BLE001
            pass
        return {"status": "UNAVAILABLE", "findings": [], "blocking": 0, "warning": 0}
    finally:
        try:
            tool.close()
        except Exception:  # noqa: BLE001
            pass

    findings: list[LTFinding] = []
    blocking = 0
    warning = 0
    for match in matches:
        category = getattr(match, "category", "MISC")
        if category in FILTERED_CATEGORIES:
            continue
        rule_id = getattr(match, "ruleId", "")
        if rule_id in SKIP_RULE_IDS:
            continue
        severity = _classify(category)
        if severity is None:
            continue
        offset = getattr(match, "offset", 0)
        line, column = _line_column(stripped, offset)
        finding = LTFinding(
            line=line,
            column=column,
            rule_id=rule_id,
            category=category,
            severity=severity,
            message=getattr(match, "message", ""),
            context=getattr(match, "context", ""),
            replacements=list(getattr(match, "replacements", []) or [])[:5],
        )
        findings.append(finding)
        if severity == "blocking":
            blocking += 1
        else:
            warning += 1

    status = "FAIL" if blocking else ("WARN" if warning else "PASS")
    return {
        "status": status,
        "blocking": blocking,
        "warning": warning,
        "findings": [
            {
                "line": f.line,
                "column": f.column,
                "rule_id": f.rule_id,
                "category": f.category,
                "severity": f.severity,
                "message": f.message,
                "context": f.context,
                "replacements": f.replacements,
            }
            for f in findings
        ],
    }


def markdown_section(qa: dict[str, Any], top_n: int = 3) -> str:
    lines = ["", "## LanguageTool Findings"]
    status = qa.get("status", "UNAVAILABLE")
    lines.append(f"- Status: **{status}**")
    if status == "UNAVAILABLE":
        lines.append("- Skip motivo: `language_tool_python` non installato o Java mancante.")
        lines.append("- Install: `pip install language-tool-python` (richiede JRE).")
        return "\n".join(lines) + "\n"
    blocking = qa.get("blocking", 0)
    warning = qa.get("warning", 0)
    lines.append(f"- Blocking (GRAMMAR + TYPOS): **{blocking}**")
    lines.append(f"- Warning (STYLE/REPETITIONS/PUNCTUATION/REDUNDANCY): {warning}")
    findings = qa.get("findings", [])
    if not findings:
        lines.append("- Nessun finding sintattico/grammaticale rilevato.")
        return "\n".join(lines) + "\n"
    findings_sorted = sorted(
        findings,
        key=lambda f: (0 if f["severity"] == "blocking" else 1, f["line"]),
    )
    lines.append(f"- Top {min(top_n, len(findings_sorted))} finding più severi:")
    for finding in findings_sorted[:top_n]:
        repl = ", ".join(finding["replacements"][:3]) or "—"
        lines.append(
            f"  - Riga {finding['line']} col {finding['column']} "
            f"[{finding['category']}/{finding['rule_id']}] **{finding['severity']}**: "
            f"{finding['message']} (suggest: `{repl}`)"
        )
    remaining = len(findings_sorted) - top_n
    if remaining > 0:
        lines.append(f"  - ... altri {remaining} finding nel JSON completo")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import json

    text_input = sys.stdin.read()
    result = check_text(text_input)
    print(json.dumps(result, ensure_ascii=False, indent=2))
