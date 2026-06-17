#!/usr/bin/env python3
"""Light validation for Papernest provider review-summary HTML blocks."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Path to the finished review-summary HTML file")
    args = parser.parse_args()

    path = args.path
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 2

    html = path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []

    if "{{" in html or "}}" in html:
        fail("placeholder non sostituiti trovati", errors)

    if "TODO" in html:
        fail("marker TODO ancora presenti nel file finale", errors)

    forbidden_phrases = [
        "valutazione di Papernest",
        "valutazione Papernest",
        "la nostra valutazione",
        "riassunto della pagina",
        "riassunto di quella pagina",
    ]
    for phrase in forbidden_phrases:
        if phrase.lower() in html.lower():
            fail(f"frase vietata o fuori template trovata: {phrase}", errors)

    if "trustpilot" in html.lower():
        warnings.append("Trustpilot rilevato: ok solo se fa parte di un commento reale o se richiesto")

    after_style = html.split("</style>", 1)[1] if "</style>" in html else html
    first_wrapper = re.search(r'<div class="ppn-[^"]+-review-brief"', after_style)
    if first_wrapper:
        pre_wrapper = after_style[: first_wrapper.start()]
        if re.search(r"<p[\s>]", pre_wrapper):
            fail("trovato testo/paragrafo prima del box principale", errors)

    if "analisi dei commenti raccolti sui social" not in html:
        fail("manca la method note linkata ai commenti social", errors)

    method_links = re.findall(
        r"<a\s+href=\"([^\"]+)\"\s*>analisi dei commenti raccolti sui social</a>",
        html,
        flags=re.IGNORECASE,
    )
    if not method_links:
        fail("la method note deve linkare esattamente la frase 'analisi dei commenti raccolti sui social'", errors)
    for href in method_links:
        if "#" in href:
            fail("la method note deve linkare la pagina recensioni senza anchor #", errors)

    if "classifica-recensioni-fornitori" not in html:
        fail("manca la CTA finale alla classifica fornitori", errors)

    if "pn-more-card-link" not in html or "is-more" not in html:
        fail("manca la card oscurata cliccabile", errors)

    if "#cluster-" not in html:
        fail("la card oscurata non sembra puntare a un anchor cluster", errors)

    if "is-mobile-hidden" not in html:
        fail("manca .is-mobile-hidden per nascondere il terzo commento su mobile", errors)

    if "pn-comments-nav is-prev" not in html or "pn-comments-nav is-next" not in html:
        fail("mancano frecce del carosello commenti", errors)

    platforms = set(re.findall(r'pn-source\s+([a-z]+)', html))
    social_platforms = platforms.intersection({"youtube", "facebook", "reddit", "x"})
    if len(social_platforms) < 2:
        warnings.append("meno di 2 piattaforme social rilevate; ok solo se il sorgente non offre alternative")

    toggles = re.findall(r'class="pn-modal-toggle"[^>]*id="([^"]+)"', html)
    more_for = re.findall(r'class="pn-more"[^>]*for="([^"]+)"', html)
    if len(set(toggles)) != len(toggles):
        fail("ID pn-modal-toggle duplicati", errors)

    missing_toggle = sorted(set(more_for) - set(toggles))
    if missing_toggle:
        fail("pn-more punta a ID inesistenti: " + ", ".join(missing_toggle), errors)

    if more_for and "pn-comment-modal" not in html:
        fail("esiste Scopri di più ma manca pn-comment-modal", errors)

    article_classes = re.findall(r'<article\s+class="([^"]*)"', html)
    real_cards = sum(
        1
        for classes in article_classes
        if "pn-comment" in classes.split()
        and "is-more" not in classes.split()
        and "pn-comment-expanded" not in classes.split()
    )
    if real_cards < 3:
        fail("servono almeno 3 card commento reali desktop", errors)

    if errors:
        print("FAIL")
        for item in errors:
            print(f"- {item}")
        for item in warnings:
            print(f"- warning: {item}")
        return 1

    print("PASS")
    for item in warnings:
        print(f"- warning: {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
