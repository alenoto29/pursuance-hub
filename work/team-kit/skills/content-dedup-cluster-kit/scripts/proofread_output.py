#!/usr/bin/env python3
"""Lightweight Italian proofreading QA for generated reports and CLI output."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ACCENT_RULES = {
    "perche": "perché",
    "poiche": "poiché",
    "benche": "benché",
    "finche": "finché",
    "cioe": "cioè",
    "pero": "però",
    "puo": "può",
    "piu": "più",
    "gia": "già",
    "verra": "verrà",
    "qualita": "qualità",
    "attivita": "attività",
    "necessita": "necessità",
    "similarita": "similarità",
    "unita": "unità",
    "profondita": "profondità",
}

FORMAL_REGISTER = re.compile(r"\b(?:Lei|La|Le|Voi|Vi|Vostro|Vostra|Vostri|Vostre)\b")


@dataclass(frozen=True)
class ProofreadingFinding:
    line: int
    check: str
    original: str
    suggestion: str


def references_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "references"


def loaded_reference_names(ref_dir: Path | None = None) -> list[str]:
    ref_dir = ref_dir or references_dir()
    if not ref_dir.exists():
        return []
    return sorted(path.name for path in ref_dir.glob("*.md"))


def mask_code(line: str) -> str:
    if line.startswith("```"):
        return ""
    line = re.sub(r"`[^`]*`", " ", line)
    line = re.sub(r"https?://\S+", " ", line)
    return line


def iter_visible_lines(text: str) -> Iterable[tuple[int, str]]:
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield number, mask_code(line)


def proofread_text(text: str, ref_dir: Path | None = None) -> dict:
    findings: list[ProofreadingFinding] = []
    for line_no, line in iter_visible_lines(text):
        for wrong, correct in ACCENT_RULES.items():
            if re.search(rf"\b{wrong}\b", line, flags=re.IGNORECASE):
                findings.append(
                    ProofreadingFinding(
                        line=line_no,
                        check="accenti",
                        original=wrong,
                        suggestion=correct,
                    )
                )
        formal = FORMAL_REGISTER.search(line)
        if formal:
            findings.append(
                ProofreadingFinding(
                    line=line_no,
                    check="registro",
                    original=formal.group(0),
                    suggestion="usa tu/impersonale coerente; evita Lei/Voi se non è una citazione",
                )
            )
    return {
        "status": "WARN" if findings else "PASS",
        "references": loaded_reference_names(ref_dir),
        "checks": ["accenti", "registro", "testo visibile", "nessuna modifica non-linguistica"],
        "findings": [finding.__dict__ for finding in findings],
    }


def markdown_section(qa: dict) -> str:
    lines = [
        "",
        "## Italian Proofreader QA",
        f"- Status: **{qa['status']}**",
        f"- Reference caricate: {', '.join(qa['references']) if qa['references'] else 'nessuna'}",
        f"- Check applicati: {', '.join(qa['checks'])}",
    ]
    if qa["findings"]:
        lines.append("- Finding:")
        for finding in qa["findings"][:30]:
            lines.append(
                f"  - Riga {finding['line']} ({finding['check']}): "
                f"`{finding['original']}` -> `{finding['suggestion']}`"
            )
        if len(qa["findings"]) > 30:
            lines.append(f"  - ... altri {len(qa['findings']) - 30} finding")
    else:
        lines.append("- Nessun problema linguistico deterministico rilevato nell'output.")
    return "\n".join(lines)


def append_markdown_qa(content: str, ref_dir: Path | None = None) -> tuple[str, dict]:
    qa = proofread_text(content, ref_dir)
    return content.rstrip() + markdown_section(qa) + "\n", qa


def emit_stderr_summary(label: str, text: str, ref_dir: Path | None = None) -> dict:
    qa = proofread_text(text, ref_dir)
    print(f"\n[italian-proofreader] {label}: {qa['status']}", file=sys.stderr)
    print(
        "[italian-proofreader] references: "
        + (", ".join(qa["references"]) if qa["references"] else "nessuna"),
        file=sys.stderr,
    )
    for finding in qa["findings"][:10]:
        print(
            f"[italian-proofreader] line {finding['line']} {finding['check']}: "
            f"{finding['original']} -> {finding['suggestion']}",
            file=sys.stderr,
        )
    if len(qa["findings"]) > 10:
        print(f"[italian-proofreader] ... altri {len(qa['findings']) - 10} finding", file=sys.stderr)
    return qa
