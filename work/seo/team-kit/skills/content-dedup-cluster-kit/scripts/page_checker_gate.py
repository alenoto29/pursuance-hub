#!/usr/bin/env python3
"""Final page-checker gate for content dedup reports."""

from __future__ import annotations

import html
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from proofread_output import proofread_text


AI_FILLER = (
    "nell'attuale panorama",
    "è fondamentale sottolineare",
    "è importante notare",
    "in conclusione",
    "passiamo ora",
    "vediamo quindi",
)


class PageTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.skip_depth = 0
        self.parts: list[str] = []
        self.heading_tag: str | None = None
        self.heading_buf: list[str] = []
        self.headings: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        tag = tag.lower()
        if tag in {"style", "script", "noscript", "svg", "template"}:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag in {"h1", "h2", "h3", "h4"}:
            self.heading_tag = tag
            self.heading_buf = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"style", "script", "noscript", "svg", "template"} and self.skip_depth:
            self.skip_depth -= 1
            return
        if self.skip_depth:
            return
        if self.heading_tag == tag:
            text = clean_text(" ".join(self.heading_buf))
            if text:
                self.headings.append((tag, text))
            self.heading_tag = None
            self.heading_buf = []

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        self.parts.append(data)
        if self.heading_tag:
            self.heading_buf.append(data)


@dataclass(frozen=True)
class PageCheckResult:
    url: str
    status: str
    notes: list[str]


def references_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "references"


def clean_text(text: str) -> str:
    text = html.unescape(text).replace("’", "'")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def fetch_url(url: str, timeout: int = 20) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "content-dedup-cluster-kit/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="ignore")


def check_heading_quality(headings: list[tuple[str, str]]) -> list[str]:
    notes: list[str] = []
    h1 = [text for tag, text in headings if tag == "h1"]
    h2 = [text for tag, text in headings if tag == "h2"]
    if not h1:
        notes.append("CRITICO: H1 assente.")
    elif len(h1) > 1:
        notes.append(f"MEDIO: trovati {len(h1)} H1.")
    elif not 30 <= len(h1[0]) <= 90:
        notes.append(f"BASSO: lunghezza H1 fuori range consigliato ({len(h1[0])} caratteri).")
    starts = [re.sub(r"[^a-zàèéìòù0-9 ]+", "", item.lower()).split(" ")[0] for item in h2 if item.split()]
    if len(starts) >= 4 and len(set(starts)) <= 2:
        notes.append("MEDIO: H2 con aperture ripetitive, possibile pattern AI/template.")
    if any(len(item) > 110 for item in h2):
        notes.append("BASSO: almeno un H2 supera 110 caratteri.")
    return notes


def check_ai_filler(text: str) -> list[str]:
    low = text.lower()
    found = [phrase for phrase in AI_FILLER if phrase in low]
    if not found:
        return []
    return [f"MEDIO: possibili filler AI nel testo: {', '.join(found[:6])}."]


def check_claim_risk(text: str) -> list[str]:
    notes: list[str] = []
    phones = re.findall(r"\b(?:800|803|02|06)\s?[0-9 ]{5,}\b", text)
    if phones:
        notes.append(f"DA VERIFICARE: trovati {len(phones)} possibili numeri di telefono/contatto.")
    prices = re.findall(r"(?:€|euro)\s?[0-9]+|[0-9]+[,.][0-9]+\s?€", text, flags=re.IGNORECASE)
    if prices:
        notes.append(f"DA VERIFICARE: trovati {len(prices)} possibili claim prezzo/costo.")
    return notes


def check_live_page(url: str) -> PageCheckResult:
    try:
        raw = fetch_url(url)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return PageCheckResult(url=url, status="FAIL", notes=[f"CRITICO: fetch fallito ({exc})."])
    parser = PageTextParser()
    parser.feed(raw)
    text = clean_text(" ".join(parser.parts))
    notes = []
    notes.extend(check_heading_quality(parser.headings))
    notes.extend(check_ai_filler(text))
    notes.extend(check_claim_risk(text))
    italian = proofread_text(text, references_dir())
    if italian["findings"]:
        notes.append(f"MEDIO: Italian Proofreader ha trovato {len(italian['findings'])} finding.")
    if not notes:
        notes.append("PASS: nessun problema deterministico rilevato dal gate page-checker.")
    status = "FAIL" if any(note.startswith("CRITICO") for note in notes) else "WARN" if any(
        note.startswith(("MEDIO", "DA VERIFICARE")) for note in notes
    ) else "PASS"
    return PageCheckResult(url=url, status=status, notes=notes)


def check_report_handoff(report_text: str) -> list[str]:
    notes: list[str] = []
    required = ("## Sintesi", "## Regola editoriale comune", "## Italian Proofreader QA")
    for section in required:
        if section not in report_text:
            notes.append(f"MEDIO: sezione report mancante: {section}.")
    if "Non toccare prezzi" not in report_text:
        notes.append("MEDIO: manca guardrail esplicito su prezzi/CTA/fonti.")
    return notes


def markdown_section(report_text: str, urls: list[str]) -> str:
    lines = [
        "",
        "## Page Checker Gate",
        "- Reference applicata: page-checker.md",
        "- Pilastri: heading quality, fact-check risk, qualità italiano.",
    ]
    report_notes = check_report_handoff(report_text)
    if report_notes:
        lines.append("- Stato report: **WARN**")
        for note in report_notes:
            lines.append(f"  - {note}")
    else:
        lines.append("- Stato report: **PASS**")
    if not urls:
        lines.extend([
            "- Stato pagine live: **MANUAL_REQUIRED**",
            "- Nessun URL passato a `--page-check-url`: prima di consegnare una pagina pubblicabile, eseguire page-checker sull'URL finale.",
        ])
        return "\n".join(lines) + "\n"
    lines.append("")
    lines.append("### URL controllati")
    for result in (check_live_page(url) for url in urls):
        lines.append(f"- `{result.url}`: **{result.status}**")
        for note in result.notes:
            lines.append(f"  - {note}")
    return "\n".join(lines) + "\n"

