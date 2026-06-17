#!/usr/bin/env python3
"""Extract visible text and quick Italian QA metrics from an HTML file or URL."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


SKIP_TAGS = {
    "script",
    "style",
    "noscript",
    "template",
    "svg",
    "canvas",
    "iframe",
}

VISIBLE_ATTRS = {"alt", "title", "aria-label", "placeholder"}
VALUE_ATTR_TAGS = {"button", "input"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}

ACCENT_RULES = {
    "perche": "perché",
    "perchè": "perché",
    "poiche": "poiché",
    "poichè": "poiché",
    "benche": "benché",
    "benchè": "benché",
    "affinche": "affinché",
    "affinchè": "affinché",
    "finche": "finché",
    "finchè": "finché",
    "cioe": "cioè",
    "pero": "però",
    "puo": "può",
    "piu": "più",
    "gia": "già",
    "verra": "verrà",
    "qualita": "qualità",
    "possibilita": "possibilità",
    "attivita": "attività",
}

AI_PHRASES = [
    "è importante sottolineare",
    "nell'attuale panorama",
    "nel panorama energetico",
    "in questo contesto",
    "gioca un ruolo fondamentale",
    "gioca un ruolo cruciale",
    "è fondamentale tenere presente",
    "è essenziale considerare",
    "a 360 gradi",
    "al fine di",
    "per quanto riguarda",
    "a tal proposito",
]

CONNECTORS = [
    "perché",
    "quindi",
    "infatti",
    "inoltre",
    "soprattutto",
    "comunque",
    "tuttavia",
    "rispetto a",
    "dunque",
    "anche se",
    "cioè",
    "ossia",
    "nonostante",
    "per esempio",
    "in particolare",
]

FORMAL_REGISTER_RE = re.compile(
    r"\b(?:Lei|Sua|Sue|Suo|Suoi|Voi|Vi|Vostro|Vostra|Vostri|Vostre)\b"
)
WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:['’][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)?")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


@dataclass(frozen=True)
class TextChunk:
    line: int
    source: str
    text: str


@dataclass(frozen=True)
class Finding:
    line: int
    severity: str
    check: str
    original: str
    suggestion: str


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.skip_depth = 0
        self.chunks: list[TextChunk] = []
        self.heading_stack: list[dict[str, object]] = []
        self.headings: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        self.stack.append(tag)
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return

        line, _ = self.getpos()
        if tag in HEADING_TAGS:
            self.heading_stack.append({"tag": tag, "line": line, "parts": []})

        attr_map = {name.lower(): value for name, value in attrs if value}
        for attr in VISIBLE_ATTRS:
            value = attr_map.get(attr)
            if value:
                self._add_chunk(line, f"{tag}[{attr}]", value)

        if tag in VALUE_ATTR_TAGS:
            value = attr_map.get("value")
            input_type = (attr_map.get("type") or "").lower()
            if value and (tag == "button" or input_type in {"button", "submit", "reset"}):
                self._add_chunk(line, f"{tag}[value]", value)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1

        if tag in HEADING_TAGS and self.heading_stack:
            current = self.heading_stack.pop()
            text = normalize_text(" ".join(current["parts"]))
            if text:
                self.headings.append(
                    {"line": current["line"], "tag": current["tag"], "text": text}
                )

        if self.stack:
            self.stack.pop()

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        line, _ = self.getpos()
        tag = self.stack[-1] if self.stack else "text"
        self._add_chunk(line, tag, data)

    def handle_entityref(self, name: str) -> None:
        self.handle_data(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.handle_data(f"&#{name};")

    def _add_chunk(self, line: int, source: str, raw_text: str) -> None:
        text = normalize_text(html.unescape(raw_text))
        if not text:
            return
        if self.heading_stack:
            self.heading_stack[-1]["parts"].append(text)
        self.chunks.append(TextChunk(line=line, source=source, text=text))


def normalize_text(text: str) -> str:
    text = text.replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)


def sentences(text: str) -> list[str]:
    candidates = SENTENCE_SPLIT_RE.split(text.strip())
    return [candidate.strip() for candidate in candidates if len(words(candidate)) >= 3]


def sentence_bucket(count: int) -> str:
    if count <= 12:
        return "short"
    if count <= 20:
        return "medium"
    if count <= 30:
        return "long"
    return "very_long"


def analyze(chunks: list[TextChunk], headings: list[dict[str, object]]) -> dict[str, object]:
    full_text = " ".join(chunk.text for chunk in chunks)
    all_words = words(full_text)
    all_sentences = sentences(full_text)
    sentence_lengths = [len(words(sentence)) for sentence in all_sentences]
    buckets = {"short": 0, "medium": 0, "long": 0, "very_long": 0}
    for length in sentence_lengths:
        buckets[sentence_bucket(length)] += 1

    lower_text = full_text.lower()
    connector_counts = {
        connector: len(re.findall(rf"\b{re.escape(connector)}\b", lower_text))
        for connector in CONNECTORS
    }

    punctuation = {
        ",": full_text.count(","),
        ":": full_text.count(":"),
        ";": full_text.count(";"),
        "?": full_text.count("?"),
        "!": full_text.count("!"),
    }

    findings: list[Finding] = []
    for chunk in chunks:
        lower = chunk.text.lower()
        for wrong, correct in ACCENT_RULES.items():
            if re.search(rf"\b{re.escape(wrong)}\b", lower):
                findings.append(
                    Finding(
                        line=chunk.line,
                        severity="critico",
                        check="accenti",
                        original=wrong,
                        suggestion=correct,
                    )
                )

        if "qual'è" in lower:
            findings.append(
                Finding(
                    line=chunk.line,
                    severity="critico",
                    check="apostrofo",
                    original="qual'è",
                    suggestion="qual è",
                )
            )

        formal = FORMAL_REGISTER_RE.search(chunk.text)
        if formal:
            findings.append(
                Finding(
                    line=chunk.line,
                    severity="medio",
                    check="registro",
                    original=formal.group(0),
                    suggestion="verifica coerenza con registro in tu",
                )
            )

        for phrase in AI_PHRASES:
            if phrase in lower:
                findings.append(
                    Finding(
                        line=chunk.line,
                        severity="medio",
                        check="segnale-ai",
                        original=phrase,
                        suggestion="sostituisci con informazione concreta e specifica",
                    )
                )

        for sentence in sentences(chunk.text):
            length = len(words(sentence))
            if length > 38:
                findings.append(
                    Finding(
                        line=chunk.line,
                        severity="medio",
                        check="frase-lunga",
                        original=f"{length} parole",
                        suggestion="valuta split o riscrittura più lineare",
                    )
                )

    return {
        "word_count": len(all_words),
        "sentence_count": len(all_sentences),
        "average_words_per_sentence": round(
            sum(sentence_lengths) / len(sentence_lengths), 1
        )
        if sentence_lengths
        else 0,
        "sentence_buckets": buckets,
        "connector_counts": {k: v for k, v in connector_counts.items() if v},
        "punctuation": punctuation,
        "heading_count": len(headings),
        "findings": [asdict(finding) for finding in findings],
    }


def is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def fetch_url(url: str) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (compatible; papernest-italian-final-check/1.0)"
            )
        },
    )
    try:
        with urlopen(request, timeout=20) as response:
            raw = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
    except HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} while fetching URL: {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not fetch URL {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError(f"Timeout while fetching URL: {url}") from exc
    return raw.decode(charset, errors="replace")


def load_html_source(source: str) -> tuple[str, str]:
    if is_url(source):
        return source, fetch_url(source)

    path = Path(source).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Not a file: {path}")
    return str(path), path.read_text(encoding="utf-8", errors="replace")


def parse_html_text(
    text: str,
) -> tuple[list[TextChunk], list[dict[str, object]], dict[str, object]]:
    parser = VisibleTextParser()
    parser.feed(text)
    parser.close()
    metrics = analyze(parser.chunks, parser.headings)
    return parser.chunks, parser.headings, metrics


def parse_html_source(
    source: str,
) -> tuple[str, list[TextChunk], list[dict[str, object]], dict[str, object]]:
    label, text = load_html_source(source)
    chunks, headings, metrics = parse_html_text(text)
    return label, chunks, headings, metrics


def markdown_report(
    source_label: str,
    chunks: list[TextChunk],
    headings: list[dict[str, object]],
    metrics: dict[str, object],
) -> str:
    lines = [
        f"# Visible Text Report: {source_label}",
        "",
        "## Metriche rapide",
        "",
        f"- Parole: {metrics['word_count']}",
        f"- Frasi: {metrics['sentence_count']}",
        f"- Media parole/frase: {metrics['average_words_per_sentence']}",
        f"- Distribuzione frasi: {metrics['sentence_buckets']}",
        f"- Punteggiatura: {metrics['punctuation']}",
        f"- Connettori rilevati: {metrics['connector_counts'] or 'nessuno'}",
        "",
        "## Heading",
        "",
    ]
    if headings:
        for heading in headings:
            lines.append(f"- Riga {heading['line']} `{heading['tag']}`: {heading['text']}")
    else:
        lines.append("- Nessun heading rilevato.")

    lines.extend(["", "## Finding deterministici", ""])
    findings = metrics["findings"]
    if findings:
        for finding in findings:
            lines.append(
                "- Riga {line} [{severity}/{check}]: `{original}` -> {suggestion}".format(
                    **finding
                )
            )
    else:
        lines.append("- Nessun finding deterministico rilevato.")

    lines.extend(["", "## Testo visibile con righe", ""])
    for chunk in chunks:
        lines.append(f"- Riga {chunk.line} `{chunk.source}`: {chunk.text}")
    return "\n".join(lines) + "\n"


def shorten(text: str, limit: int = 220) -> str:
    text = normalize_text(text)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def merge_line_chunks(chunks: list[TextChunk]) -> list[TextChunk]:
    merged: list[TextChunk] = []
    current_line: int | None = None
    current_sources: list[str] = []
    current_parts: list[str] = []

    for chunk in chunks:
        if current_line is not None and chunk.line != current_line:
            source = current_sources[0] if len(set(current_sources)) == 1 else "mixed"
            merged.append(
                TextChunk(
                    line=current_line,
                    source=source,
                    text=normalize_text(" ".join(current_parts)),
                )
            )
            current_sources = []
            current_parts = []

        current_line = chunk.line
        current_sources.append(chunk.source)
        current_parts.append(chunk.text)

    if current_line is not None:
        source = current_sources[0] if len(set(current_sources)) == 1 else "mixed"
        merged.append(
            TextChunk(
                line=current_line,
                source=source,
                text=normalize_text(" ".join(current_parts)),
            )
        )

    return merged


def is_compact_noise(chunk: TextChunk) -> bool:
    source = chunk.source.lower()
    text = chunk.text.strip()
    if source in HEADING_TAGS:
        return True
    if source.startswith(("nav", "img[", "button", "input")):
        return True
    if source == "title":
        return True
    return len(words(text)) < 3


def compact_report(
    source_label: str,
    chunks: list[TextChunk],
    headings: list[dict[str, object]],
    metrics: dict[str, object],
) -> str:
    """Emit a compact first-pass report for token-efficient analysis."""
    lines = [
        f"# Compact Visible Text Report: {source_label}",
        "",
        "## Metriche",
        "",
        f"- Parole: {metrics['word_count']}",
        f"- Frasi: {metrics['sentence_count']}",
        f"- Media parole/frase: {metrics['average_words_per_sentence']}",
        f"- Distribuzione frasi: {metrics['sentence_buckets']}",
        f"- Heading: {metrics['heading_count']}",
        f"- Finding: {len(metrics['findings'])}",
        "",
        "## Heading Map",
        "",
    ]

    if headings:
        for heading in headings:
            lines.append(f"- L{heading['line']} `{heading['tag']}` {heading['text']}")
    else:
        lines.append("- Nessun heading rilevato.")

    lines.extend(["", "## Finding Sintetici", ""])
    findings = metrics["findings"]
    if findings:
        for finding in findings:
            lines.append(
                "- L{line} [{severity}/{check}] `{original}` -> {suggestion}".format(
                    **finding
                )
            )
    else:
        lines.append("- Nessun finding deterministico.")

    h2s = [heading for heading in headings if heading["tag"] == "h2"]
    h1s = [heading for heading in headings if heading["tag"] == "h1"]
    intro_start = int(h1s[0]["line"]) if h1s else 0
    first_h2_line = int(h2s[0]["line"]) if h2s else None
    intro_chunks = merge_line_chunks(
        [
            chunk
            for chunk in chunks
            if intro_start < chunk.line
            and (first_h2_line is None or chunk.line < first_h2_line)
            and not is_compact_noise(chunk)
        ]
    )[:4]

    lines.extend(["", "## Intro / Prima Schermata", ""])
    if intro_chunks:
        for chunk in intro_chunks:
            lines.append(f"- L{chunk.line} `{chunk.source}` {shorten(chunk.text)}")
    else:
        lines.append("- Nessun blocco intro isolato.")

    lines.extend(["", "## H2 Compact Map", ""])
    if not h2s:
        lines.append("- Nessun H2 rilevato.")
    else:
        for index, heading in enumerate(h2s):
            start = int(heading["line"])
            end = int(h2s[index + 1]["line"]) if index + 1 < len(h2s) else 10**9
            section_chunks = [
                chunk
                for chunk in chunks
                if start < chunk.line < end and not is_compact_noise(chunk)
            ]
            section_line_chunks = merge_line_chunks(section_chunks)
            section_text = " ".join(chunk.text for chunk in section_chunks)
            section_words = len(words(section_text))
            section_sentences = sentences(section_text)
            long_sentences = sum(
                1 for sentence in section_sentences if len(words(sentence)) > 30
            )
            section_findings = [
                finding
                for finding in findings
                if start <= int(finding["line"]) < end
            ]
            flags: list[str] = []
            if section_words > 450:
                flags.append("sezione-lunga")
            if long_sentences:
                flags.append(f"frasi-lunghe:{long_sentences}")
            if section_findings:
                flags.append(f"finding:{len(section_findings)}")
            opening = section_line_chunks[:2]

            lines.append(
                f"- L{start} `{heading['text']}` | parole:{section_words} | "
                f"frasi:{len(section_sentences)} | flag:{', '.join(flags) or 'nessuno'}"
            )
            for chunk in opening:
                lines.append(f"  - apertura L{chunk.line}: {shorten(chunk.text)}")

    lines.extend(
        [
            "",
            "## Uso",
            "",
            "- Usa questo report per analisi preliminare e scelta riferimenti.",
            "- Per riscrivere, consulta il report completo o il file sorgente sui soli blocchi da modificare.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract visible text from HTML file or URL and emit quick Italian QA metrics."
    )
    parser.add_argument("html_source", help="Path or HTTP(S) URL to inspect")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--compact", action="store_true", help="Emit compact Markdown report")
    parser.add_argument("--markdown", action="store_true", help="Emit Markdown report")
    args = parser.parse_args()

    try:
        source_label, chunks, headings, metrics = parse_html_source(args.html_source)
    except (FileNotFoundError, IsADirectoryError, RuntimeError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.json:
        payload = {
            "source": source_label,
            "headings": headings,
            "chunks": [asdict(chunk) for chunk in chunks],
            "metrics": metrics,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if args.compact:
        print(compact_report(source_label, chunks, headings, metrics))
        return 0

    print(markdown_report(source_label, chunks, headings, metrics))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
