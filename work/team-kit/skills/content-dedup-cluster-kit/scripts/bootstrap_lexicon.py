#!/usr/bin/env python3
"""Bootstrap iniziale dei file lexicon-*.md estraendo termini frequenti.

Fonte:
1. Corpus Paisa: `work/team-kit/skills/page-checker/references/italian-exemplars.md`
2. Output reali in `work/x or Y/` e `work/pag-verticali-offerte/`

Output: append a `references/lexicon-common.md` + `sub-skills/{xy,pvo}/lexicon-*.md`
con sezione `## Bootstrap suggestions YYYY-MM-DD` contenente termini frequenti
SENZA alternative (l'editor decide se e quali aggiungere).

NON sovrascrive entry esistenti. È additivo: l'editor cura manualmente le proposte.

Run one-shot: `python3 scripts/bootstrap_lexicon.py`. Re-run idempotente
(skippa sezioni già aggiunte con stessa data).
"""

from __future__ import annotations

import datetime as dt
import html
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable


THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
REPO_ROOT = next(
    (p for p in THIS.parents if (p / "CLAUDE.md").exists() and (p / "work").exists()),
    KIT.parents[3],
)

PAISA_EXEMPLARS = REPO_ROOT / "work" / "team-kit" / "skills" / "page-checker" / "references" / "italian-exemplars.md"
SCAN_TARGETS = {
    "common": [
        REPO_ROOT / "work" / "team-kit" / "skills" / "page-checker" / "references" / "italian-exemplars.md",
    ],
    "xy": [REPO_ROOT / "work" / "x or Y"],
    "pvo": [
        REPO_ROOT / "work" / "pag-verticali-offerte" / "offerte-vert",
        REPO_ROOT / "work" / "pag-verticali-offerte" / "fornitori-vert",
    ],
}

LEXICON_PATHS = {
    "common": KIT / "references" / "lexicon-common.md",
    "xy": KIT / "sub-skills" / "xy" / "lexicon-xy.md",
    "pvo": KIT / "sub-skills" / "pvo" / "lexicon-pvo.md",
}

# Ignoriamo stop-word + rumore HTML
STOP_WORDS = {
    # Italiano comune
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una",
    "di", "a", "da", "in", "con", "su", "per", "tra", "fra",
    "e", "o", "ma", "se", "che", "non", "è", "si", "ci", "ne",
    "del", "della", "dei", "delle", "dello", "degli",
    "al", "alla", "ai", "alle", "allo", "agli",
    "nel", "nella", "nei", "nelle", "nello", "negli",
    "sul", "sulla", "sui", "sulle", "sullo", "sugli",
    "questo", "questa", "questi", "queste",
    "quello", "quella", "quelli", "quelle",
    "loro", "anche", "come", "molto", "tutto", "tutti", "tutte", "tutta",
    "essere", "avere", "fare", "stare", "andare",
    "sono", "sei", "siamo", "siete", "ho", "hai", "ha", "abbiamo", "avete", "hanno",
    "più", "meno", "solo", "ancora", "già", "qui", "qua", "lì", "là",
    "dove", "quando", "perché", "cosa", "chi",
    "wp", "br", "div", "span", "class", "href", "src", "data",
    # CSS properties / values
    "border", "color", "margin", "padding", "background", "width", "height",
    "display", "weight", "primary", "radius", "align", "solid", "center",
    "bottom", "position", "important", "family", "inter", "serif", "block",
    "items", "table", "content", "template", "container", "columns",
    "flex", "grid", "absolute", "relative", "static", "fixed", "hidden",
    "auto", "none", "inline", "left", "right", "top", "middle",
    "wrap", "nowrap", "between", "evenly", "around", "stretch",
    "transparent", "currentcolor", "inherit", "initial", "unset",
    "rgba", "rgb", "hsla", "hsl", "calc", "var",
    "media", "screen", "print", "hover", "focus", "active", "visited",
    "before", "after", "first", "last", "child", "type",
    "transform", "rotate", "scale", "translate", "translatey", "translatex",
    "transition", "duration", "ease", "linear",
    # HTML/web tech
    "https", "http", "www", "html", "head", "body", "title", "link", "meta",
    "script", "style", "noscript", "header", "footer", "section", "article",
    "nav", "main", "aside", "figure", "figcaption", "picture", "source",
    "image", "img", "alt", "rel", "role", "aria", "tabindex",
    "button", "input", "label", "select", "option", "textarea", "form",
    "review", "carousel", "deals", "chart", "radar", "review", "expert",
    "methodology", "slides", "card", "wrapper", "pricecurrency", "compare",
    "viewbox", "stroke", "fill", "path", "circle", "rect", "polygon",
}
MIN_LEN = 5
TOP_N = 40


def _strip_html(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    # Rimuovi blocchi <style>, <script>, <noscript> + contenuto
    text = re.sub(r"<(style|script|noscript)\b[^>]*>.*?</\1>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    # Rimuovi attributi style="..." inline (CSS noise residuo)
    text = re.sub(r'\sstyle\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\sstyle\s*=\s*'[^']*'", " ", text, flags=re.IGNORECASE)
    # Rimuovi attributi class="..."
    text = re.sub(r'\sclass\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    # Rimuovi attributi data-*, aria-*, src, href (mantieni testo visibile)
    text = re.sub(r'\s(?:data|aria)-[a-z]+\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    text = re.sub(r'\s(?:href|src|alt|title|role)\s*=\s*"[^"]*"', " ", text, flags=re.IGNORECASE)
    # Rimuovi resto dei tag HTML
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-ZàèéìòùÀÈÉÌÒÙ]+", text.lower())


def _scan_files(roots: Iterable[Path], extensions: tuple[str, ...] = (".html", ".md", ".rtf", ".txt")) -> list[Path]:
    files: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            files.append(root)
            continue
        for ext in extensions:
            files.extend(root.rglob(f"*{ext}"))
    return files


def _frequent_terms(files: list[Path], top_n: int = TOP_N) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    for file_path in files:
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for token in _tokenize(_strip_html(content)):
            if len(token) < MIN_LEN or token in STOP_WORDS:
                continue
            counter[token] += 1
    return counter.most_common(top_n)


def _existing_terms(lexicon_path: Path) -> set[str]:
    if not lexicon_path.exists():
        return set()
    terms: set[str] = set()
    for line in lexicon_path.read_text(encoding="utf-8").splitlines():
        if "->" in line:
            term = line.split("->", 1)[0].strip().lower()
            if term:
                terms.add(term)
    return terms


def _append_bootstrap_section(lexicon_path: Path, terms: list[tuple[str, int]]) -> None:
    if not terms:
        return
    today = dt.date.today().isoformat()
    marker = f"## Bootstrap suggestions {today}"
    if lexicon_path.exists() and marker in lexicon_path.read_text(encoding="utf-8"):
        print(f"[bootstrap] skip {lexicon_path.name}: section already present for {today}")
        return
    existing = _existing_terms(lexicon_path)
    new_terms = [(t, c) for t, c in terms if t not in existing]
    if not new_terms:
        print(f"[bootstrap] skip {lexicon_path.name}: no new terms")
        return
    lines = [
        "",
        marker,
        "",
        "Termini frequenti estratti automaticamente. Aggiungi le alternative manualmente sotto "
        "(formato `termine -> alt1, alt2, alt3`) e sposta le righe nelle sezioni tematiche.",
        "",
    ]
    for term, count in new_terms:
        lines.append(f"- {term} ({count} occorrenze) -> ")
    lines.append("")
    with lexicon_path.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"[bootstrap] appended {len(new_terms)} terms to {lexicon_path.name}")


def main() -> int:
    for cluster, targets in SCAN_TARGETS.items():
        files = _scan_files(targets)
        if not files:
            print(f"[bootstrap] {cluster}: no source files found", file=sys.stderr)
            continue
        terms = _frequent_terms(files)
        print(f"[bootstrap] {cluster}: scanned {len(files)} files, top {len(terms)} terms")
        _append_bootstrap_section(LEXICON_PATHS[cluster], terms)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
