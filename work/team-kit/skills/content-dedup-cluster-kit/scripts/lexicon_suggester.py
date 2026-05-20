#!/usr/bin/env python3
"""Lexicon suggester: detect 4-gram duplicati cross-pagina e propone alternative dal DB.

Threshold (deciso 2026-05-19, vedi ADR):
- 4-gram, 3+ occorrenze totali cross-pagina (almeno 2 pagine distinte).

Output Contract:
- JSON array `lexicon_suggestions[]` con: ngram, occurrences, pages[], alternatives[], source.
- `source` formato `<lexicon-file>:<line>` se l'N-gram matcha una entry nel DB.
- Markdown section: top-3 per pagina + counter aggregato.

DB caricato in memoria dagli script, NON da Claude. File markdown:
- references/lexicon-common.md
- sub-skills/{xy,pvo}/lexicon-{xy,pvo}.md (delta per cluster)

Whitelist (no suggerimenti): nomi propri Fornitori + sigle ARERA (PUN, PSV, CCV, F1, ...).
CTA constants (`$IT_NRJ_*$`) skipped a monte.
"""

from __future__ import annotations

import html
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


THIS = Path(__file__).resolve()
KIT = THIS.parents[1]

NGRAM_SIZE = 4
MIN_OCCURRENCES = 3
MIN_DISTINCT_PAGES = 2

# Pattern da skippare (CTA, constants, formule pricing, codici)
SKIP_PATTERNS = (
    re.compile(r"\$IT_NRJ_[^$]+\$"),
    re.compile(r"\b(?:PUN|PSV|CCV|PCV|F0|F1)\b"),
    re.compile(r"€/\s?(?:kWh|Smc|mese|anno)"),
    re.compile(r"tel:\s?\d+"),
    re.compile(r"\d{3,}"),
)

# Stop-word italiane molto comuni: 4-gram fatti solo da queste = noise
STOP_WORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una",
    "di", "a", "da", "in", "con", "su", "per", "tra", "fra",
    "e", "o", "ma", "se", "che", "non", "è", "si", "ci", "ne",
    "del", "della", "dei", "delle", "dello", "degli",
    "al", "alla", "ai", "alle", "allo", "agli",
    "nel", "nella", "nei", "nelle", "nello", "negli",
    "sul", "sulla", "sui", "sulle", "sullo", "sugli",
    "questo", "questa", "questi", "queste", "quello", "quella", "quelli", "quelle",
}


@dataclass(frozen=True)
class LexiconEntry:
    term: str
    alternatives: list[str]
    source_file: str
    source_line: int


def _strip_html(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"<(style|script|noscript)\b[^>]*>.*?</\1>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'\sstyle\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\sstyle\s*=\s*'[^']*'", " ", text, flags=re.IGNORECASE)
    text = re.sub(r'\sclass\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    text = re.sub(r'\s(?:href|src|alt|title|role|data-[a-z-]+|aria-[a-z-]+)\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _tokenize(text: str) -> list[str]:
    return [tok for tok in re.findall(r"[a-zA-ZàèéìòùÀÈÉÌÒÙ0-9'’]+", text.lower())]


def _is_noise_ngram(tokens: tuple[str, ...]) -> bool:
    if all(tok in STOP_WORDS for tok in tokens):
        return True
    joined = " ".join(tokens)
    for pattern in SKIP_PATTERNS:
        if pattern.search(joined):
            return True
    return False


def load_lexicon(paths: list[Path]) -> dict[str, LexiconEntry]:
    """Load lexicon entries from MD files. Format: `term -> alt1, alt2, alt3`.

    Returns dict keyed by normalized term (lowercase) → entry.
    """
    lexicon: dict[str, LexiconEntry] = {}
    for path in paths:
        if not path.exists():
            continue
        for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("#") or "->" not in line:
                continue
            term_part, alt_part = line.split("->", 1)
            term = term_part.strip().lower()
            alternatives = [a.strip() for a in alt_part.split(",") if a.strip()]
            if not term or not alternatives:
                continue
            lexicon[term] = LexiconEntry(
                term=term,
                alternatives=alternatives,
                source_file=str(path.relative_to(KIT)),
                source_line=line_no,
            )
    return lexicon


def extract_ngrams(text: str, n: int = NGRAM_SIZE) -> list[tuple[str, ...]]:
    tokens = _tokenize(_strip_html(text))
    if len(tokens) < n:
        return []
    return [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def collect_cross_page_ngrams(
    pages: dict[str, str], n: int = NGRAM_SIZE
) -> dict[tuple[str, ...], list[str]]:
    """Return {ngram: [page_path, ...]} (page paths can repeat for multiple occurrences)."""
    index: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for page_path, content in pages.items():
        for ngram in extract_ngrams(content, n):
            if _is_noise_ngram(ngram):
                continue
            index[ngram].append(page_path)
    return index


def _match_lexicon(ngram_tokens: tuple[str, ...], lexicon: dict[str, LexiconEntry]) -> LexiconEntry | None:
    joined = " ".join(ngram_tokens)
    for length in range(len(ngram_tokens), 0, -1):
        for start in range(0, len(ngram_tokens) - length + 1):
            sub = " ".join(ngram_tokens[start : start + length])
            if sub in lexicon:
                return lexicon[sub]
    if joined in lexicon:
        return lexicon[joined]
    return None


def suggest(
    pages: dict[str, str],
    lexicon: dict[str, LexiconEntry],
    n: int = NGRAM_SIZE,
    min_occurrences: int = MIN_OCCURRENCES,
    min_distinct_pages: int = MIN_DISTINCT_PAGES,
) -> list[dict[str, Any]]:
    index = collect_cross_page_ngrams(pages, n=n)
    suggestions: list[dict[str, Any]] = []
    for ngram, page_paths in index.items():
        if len(page_paths) < min_occurrences:
            continue
        distinct = sorted(set(page_paths))
        if len(distinct) < min_distinct_pages:
            continue
        entry = _match_lexicon(ngram, lexicon)
        alternatives = entry.alternatives if entry else []
        source = f"{entry.source_file}:{entry.source_line}" if entry else None
        page_counter = Counter(page_paths)
        suggestions.append(
            {
                "ngram": " ".join(ngram),
                "occurrences": len(page_paths),
                "pages": [{"path": p, "count": page_counter[p]} for p in distinct],
                "alternatives": alternatives,
                "source": source,
            }
        )
    suggestions.sort(key=lambda s: s["occurrences"], reverse=True)
    return suggestions


def markdown_section(suggestions: list[dict[str, Any]], top_n: int = 3) -> str:
    lines = ["", "## Lexicon Suggestions"]
    if not suggestions:
        lines.append("- Nessun N-gram ripetuto sopra threshold (4-gram, 3+ cross-pagina).")
        return "\n".join(lines) + "\n"
    lines.append(
        f"- Threshold: 4-gram, ≥{MIN_OCCURRENCES} occorrenze su ≥{MIN_DISTINCT_PAGES} pagine distinte."
    )
    lines.append(f"- N-gram problematici totali: **{len(suggestions)}**")
    lines.append(f"- Top {min(top_n, len(suggestions))} per occorrenze:")
    for sugg in suggestions[:top_n]:
        pages_str = ", ".join(
            f"`{p['path']}`×{p['count']}" for p in sugg["pages"][:4]
        )
        if len(sugg["pages"]) > 4:
            pages_str += f", +{len(sugg['pages']) - 4} altre"
        alt_str = (
            ", ".join(f"`{alt}`" for alt in sugg["alternatives"][:4])
            if sugg["alternatives"]
            else "*nessuna alternativa in DB (aggiungi a lexicon)*"
        )
        source_str = f" — fonte `{sugg['source']}`" if sugg["source"] else ""
        lines.append(
            f"  - `{sugg['ngram']}` ({sugg['occurrences']}× su {len(sugg['pages'])} pagine: {pages_str})"
        )
        lines.append(f"    - Alternative: {alt_str}{source_str}")
    remaining = len(suggestions) - top_n
    if remaining > 0:
        lines.append(f"  - ... altri {remaining} N-gram nel JSON completo")
    return "\n".join(lines) + "\n"


def default_lexicon_paths(cluster: str) -> list[Path]:
    base = [KIT / "references" / "lexicon-common.md"]
    if cluster == "xy":
        base.append(KIT / "sub-skills" / "xy" / "lexicon-xy.md")
    elif cluster == "pvo":
        base.append(KIT / "sub-skills" / "pvo" / "lexicon-pvo.md")
    return base


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=("xy", "pvo", "site"), default="site")
    parser.add_argument("--pages-json", required=True, help="JSON file: {page_path: content_string}")
    args = parser.parse_args()

    pages = json.loads(Path(args.pages_json).read_text(encoding="utf-8"))
    lexicon = load_lexicon(default_lexicon_paths(args.cluster))
    suggestions = suggest(pages, lexicon)
    print(json.dumps(suggestions, ensure_ascii=False, indent=2))
