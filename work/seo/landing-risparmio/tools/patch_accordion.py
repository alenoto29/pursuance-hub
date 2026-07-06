"""Patch the accordion .rv-pc and .rv-q sections in codice_testo.html.

Reads .tmp/provider_reviews.json and surgically replaces the review
content for each provider — preserving layout, offers, and all other HTML.

Usage:
    python3 tools/patch_accordion.py                  # dry run (preview diff)
    python3 tools/patch_accordion.py --apply          # write changes
    python3 tools/patch_accordion.py --provider enel  # single provider
"""

import json
import re
import argparse
import logging
from pathlib import Path
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

HTML_FILE = Path(__file__).parent.parent / "codice_testo.html"
REVIEWS_FILE = Path(__file__).parent.parent / ".tmp" / "provider_reviews.json"

PLATFORM_STYLE = {
    "x":       ("background:#000", "&#120143;"),
    "reddit":  ("background:#ff4500", "r/"),
    "youtube": ("background:#ff0000", "YT"),
}

# Maps provider slug → anchor comment in HTML
PROVIDER_ANCHORS = {
    "enel-energia":   "<!-- ENEL -->",
    "iren-luce-gas":  "<!-- IREN -->",
    "acea-energia":   "<!-- ACEA -->",
    "eni-plenitude":  "<!-- ENI PLENITUDE -->",
    "a2a-energia":    "<!-- A2A -->",
    "edison-energia": "<!-- EDISON -->",
    "sorgenia":       "<!-- SORGENIA -->",
    "illumia":        "<!-- ILLUMIA -->",
}


def badge(platform: str) -> str:
    style, label = PLATFORM_STYLE.get(platform, ("background:#888", platform))
    return f'<span class="rv-plt" style="{style}">{label}</span>'


def build_rv_pc(pros: list[str], cons: list[str]) -> str:
    pros_html = "".join(f"<li>{p}</li>" for p in pros[:3])
    cons_html = "".join(f"<li>{c}</li>" for c in cons[:2])
    return (
        f'<div class="rv-pc"><div><div class="lb plb">Pro</div>'
        f'<ul class="ps">{pros_html}</ul></div>'
        f'<div><div class="lb clb">Contro</div>'
        f'<ul class="cs">{cons_html}</ul></div></div>'
    )


def build_rv_q(quotes: list[dict]) -> str:
    if not quotes:
        return ""
    q1 = quotes[0]
    lines = [
        '<div class="rv-q">',
        '<div class="rv-cmt">',
        badge(q1["platform"]),
        f'"{q1["text"]}"',
        f'<div class="au">&mdash; {q1["author"]}</div>',
        "</div>",
    ]
    if len(quotes) > 1:
        q2 = quotes[1]
        lines += [
            '<details class="rv-more">',
            "<summary>Altra opinione &#9662;</summary>",
            '<div class="rv-cmt">',
            badge(q2["platform"]),
            f'"{q2["text"]}"',
            f'<div class="au">&mdash; {q2["author"]}</div>',
            "</div>",
            "</details>",
        ]
    lines.append("</div>")
    return "\n".join(lines)


def replace_rv_block(html: str, provider_slug: str, data: dict) -> tuple[str, bool]:
    """Replace .rv-pc and .rv-q inside the provider's <details> block.

    Returns (new_html, changed).
    """
    anchor = PROVIDER_ANCHORS.get(provider_slug)
    if not anchor:
        logger.warning(f"Nessun anchor trovato per {provider_slug}")
        return html, False

    # Find the provider's <details> block starting from anchor
    anchor_pos = html.find(anchor)
    if anchor_pos == -1:
        logger.warning(f"Anchor '{anchor}' non trovato nel file")
        return html, False

    # Find the <details> open tag after anchor
    details_start = html.find("<details>", anchor_pos)
    if details_start == -1:
        logger.warning(f"<details> non trovato dopo anchor per {provider_slug}")
        return html, False

    # Find matching </details>
    depth = 0
    pos = details_start
    while pos < len(html):
        open_tag = html.find("<details", pos)
        close_tag = html.find("</details>", pos)
        if open_tag == -1:
            open_tag = len(html)
        if close_tag == -1:
            logger.error(f"</details> non trovato per {provider_slug}")
            return html, False
        if open_tag < close_tag:
            depth += 1
            pos = open_tag + 1
        else:
            depth -= 1
            if depth == 0:
                details_end = close_tag + len("</details>")
                break
            pos = close_tag + 1

    block = html[details_start:details_end]

    # Replace .rv-pc block
    new_rv_pc = build_rv_pc(data["pro"], data["con"])
    block_new = re.sub(
        r'<div class="rv-pc">.*?</div>\s*</div>',  # ends with the outer rv-pc closing divs
        lambda m: new_rv_pc + m.group(0)[m.group(0).rfind("</div>") - len("</div>"):],
        block,
        count=1,
        flags=re.DOTALL,
    )

    # Simpler approach: find rv-pc and rv-q boundaries precisely
    rv_pc_start = block.find('<div class="rv-pc">')
    rv_q_start = block.find('<div class="rv-q">')
    # Find end of rv-q (before acc-offers)
    acc_offers_start = block.find('<div class="acc-offers">')

    if rv_pc_start == -1 or rv_q_start == -1 or acc_offers_start == -1:
        logger.warning(f"Struttura .rv non trovata per {provider_slug} — skip patch")
        return html, False

    new_rv_pc = build_rv_pc(data["pro"], data["con"])
    new_rv_q = build_rv_q(data.get("quotes", []))

    # Replace from rv-pc start to acc-offers start
    new_block = (
        block[:rv_pc_start]
        + new_rv_pc
        + "\n"
        + new_rv_q
        + "\n"
        + block[acc_offers_start:]
    )

    # Inject generation comment before the block
    gen_comment = (
        f"<!-- reviewed {datetime.now(timezone.utc).strftime('%Y-%m-%d')} "
        f"— {data['total_comments']} commenti reali -->\n"
    )

    new_html = html[:details_start] + gen_comment + new_block + html[details_end:]
    return new_html, True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Applica le modifiche (default: dry run)")
    parser.add_argument("--provider", help="Slug fornitore specifico")
    args = parser.parse_args()

    if not REVIEWS_FILE.exists():
        raise FileNotFoundError(f"File reviews non trovato: {REVIEWS_FILE}\nEsegui prima review_processor.py")

    reviews = json.loads(REVIEWS_FILE.read_text(encoding="utf-8"))
    html = HTML_FILE.read_text(encoding="utf-8")

    providers = [args.provider] if args.provider else list(PROVIDER_ANCHORS.keys())
    changes = 0

    for provider in providers:
        if provider not in reviews:
            logger.info(f"{provider}: nessuna review disponibile, salto")
            continue
        html, changed = replace_rv_block(html, provider, reviews[provider])
        if changed:
            changes += 1
            logger.info(f"✓ {provider} — review aggiornata")
        else:
            logger.warning(f"✗ {provider} — nessuna modifica applicata")

    if changes == 0:
        logger.info("Nessuna modifica da applicare.")
        return

    if args.apply:
        # Backup first
        backup = HTML_FILE.with_suffix(f".bak_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.html")
        HTML_FILE.rename(backup)
        logger.info(f"Backup salvato: {backup.name}")
        HTML_FILE.write_text(html, encoding="utf-8")
        logger.info(f"✓ {changes} provider aggiornati in {HTML_FILE.name}")
    else:
        preview_file = HTML_FILE.parent / ".tmp" / "codice_testo_preview.html"
        preview_file.parent.mkdir(parents=True, exist_ok=True)
        preview_file.write_text(html, encoding="utf-8")
        logger.info(f"\nDRY RUN — {changes} modifiche previste.")
        logger.info(f"Preview salvata: {preview_file}")
        logger.info("Esegui con --apply per applicare.")


if __name__ == "__main__":
    main()
