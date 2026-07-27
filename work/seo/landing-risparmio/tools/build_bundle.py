#!/usr/bin/env python3
"""Build multi-variante del comparatore da un'unica sorgente (comparator.template.html).

Legge comparator.template.html, applica lo stripping dei blocchi marcati per variante,
inietta tools/.tmp/comparator_data.json tra i marker <script id="cmp-data" ...>...</script>
e scrive un file per variante. Guardie (exit 1 su violazione), applicate a OGNI variante:
  - zero caratteri '$' dentro <script>/<style> (vincolo WP papernest — costanti $...$ corrompono il JS)
  - nel markup fuori da script/style è ammesso SOLO il placeholder whitelisted $IT_xxx$
    (CTA ppn-cta-block-double, refine-comparator-ux); qualunque altro '$' blocca
  - JSON parsabile
  - dimensione < 500KB
  - marker dati presente nel template
  - zero riferimenti interni "O&R"/"Ops" nel testo visibile

Marker di variante nel template (task 3.1, D7):
  <!-- CMP:V:lead:START -->...<!-- CMP:V:lead:END -->      solo lead + headless
  <!-- CMP:V:switch:START -->...<!-- CMP:V:switch:END -->  solo switch
  /* CMP:V:lead:START */...*/ /* CMP:V:lead:END */         stessa cosa, dentro <script>
  /* CMP:V:switch:START */...*/ /* CMP:V:switch:END */
  <!-- CMP:HEADLESS:STRIP:START -->...<!-- CMP:HEADLESS:STRIP:END -->  rimosso solo in headless (H1/sub)

Idempotente: rilanciare dopo ogni refresh del dataset o del template.

Uso: python3 tools/build_bundle.py
Vedi openspec/changes/update-comparator-v2/design.md § D7/D8.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / ".tmp" / "comparator_data.json"
TEMPLATE = HERE.parent / "comparator.template.html"
MAX_BYTES = 500_000

VARIANT_TARGETS = {
    "lead": HERE.parent / "comparator.html",
    "switch": HERE.parent / "comparator-switch.html",
    "headless": HERE.parent / "comparator-headless.html",
}

DATA_MARKER_RE = re.compile(
    r'(<script id="cmp-data" type="application/json">).*?(</script>)',
    re.DOTALL,
)
VARIANT_BLOCK_RE = re.compile(
    r'(?:<!--|/\*)\s*CMP:V:(\w+):START\s*(?:-->|\*/)(.*?)(?:<!--|/\*)\s*CMP:V:\1:END\s*(?:-->|\*/)',
    re.DOTALL,
)
HEADLESS_STRIP_RE = re.compile(
    r'(?:<!--|/\*)\s*CMP:HEADLESS:STRIP:START\s*(?:-->|\*/)(.*?)(?:<!--|/\*)\s*CMP:HEADLESS:STRIP:END\s*(?:-->|\*/)',
    re.DOTALL,
)
SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
IT_PLACEHOLDER_RE = re.compile(r"\$IT_[A-Za-z_]+\$")


def check_dollars(html: str, label: str) -> None:
    """Guard '$' per contesto: assoluto in script/style, whitelist $IT_*$ nel markup.

    I commenti HTML vanno rimossi prima del matching: un letterale '<script>' citato
    in un commento aprirebbe un finto blocco e farebbe scattare la guard sul markup.
    """
    html = HTML_COMMENT_RE.sub("", html)
    for m in SCRIPT_STYLE_RE.finditer(html):
        if "$" in m.group(0):
            sys.exit(f"ERROR: {label} contiene '$' dentro <{m.group(1).lower()}> — vietato assoluto (vincolo WP)")
    markup = SCRIPT_STYLE_RE.sub("", html)
    if "$" in IT_PLACEHOLDER_RE.sub("", markup):
        sys.exit(f"ERROR: {label} contiene '$' nel markup fuori dai placeholder whitelisted $IT_xxx$ — vietato (vincolo WP)")


def load_dataset(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        d = json.load(fh)
    d.pop("_run_log", None)  # debug-only, non va nel bundle
    return d


def apply_variant(html: str, variant: str) -> str:
    """Strip i blocchi marcati non pertinenti alla variante richiesta (D7)."""
    def repl(m: re.Match) -> str:
        block_variant, content = m.group(1), m.group(2)
        keep = block_variant == "lead" if variant == "headless" else block_variant == variant
        return content if keep else ""

    html = VARIANT_BLOCK_RE.sub(repl, html)
    if variant == "headless":
        html = HEADLESS_STRIP_RE.sub("", html)
    else:
        html = HEADLESS_STRIP_RE.sub(lambda m: m.group(1), html)
    return html


def inject(html: str, payload: dict, label: str) -> tuple[str, int]:
    if not DATA_MARKER_RE.search(html):
        sys.exit(f"ERROR: marker <script id=\"cmp-data\" ...> non trovato in {label}")
    payload_js = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    # il templating costanti WP papernest interpreta le coppie $...$ e corrompe il bundle
    if "$" in payload_js:
        sys.exit(f"ERROR: il dataset contiene il carattere '$' — vietato nel bundle WP ({label})")
    new_html = DATA_MARKER_RE.sub(lambda m: m.group(1) + payload_js + m.group(2), html, count=1)
    # Lo stripping dei marker variante può lasciare spazi su righe altrimenti vuote.
    # Normalizzarli qui mantiene puliti tutti gli artefatti generati.
    new_html = "\n".join(line.rstrip() for line in new_html.splitlines()) + ("\n" if new_html.endswith("\n") else "")
    # guardia '$' per contesto (template + dataset iniettato)
    check_dollars(new_html, label)
    size = len(new_html.encode("utf-8"))
    if size >= MAX_BYTES:
        sys.exit(f"ERROR: {label} è {size} byte (>= {MAX_BYTES}) — supera il limite bundle")
    # guardia wording interno: zero riferimenti a fonti/processi interni in pagina
    for banned in ("O&R", "Ops"):
        if banned in new_html:
            sys.exit(f"ERROR: {label} contiene '{banned}' — riferimento interno vietato in pagina")
    # guardia JSON parsabile
    m = DATA_MARKER_RE.search(new_html)
    json.loads(m.group(0)[len('<script id="cmp-data" type="application/json">'):-len("</script>")])
    return new_html, size


def main() -> None:
    if not SOURCE.exists():
        sys.exit(f"ERROR: dataset sorgente mancante: {SOURCE} — lancia prima build_comparator_data.py")
    if not TEMPLATE.exists():
        sys.exit(f"ERROR: template sorgente mancante: {TEMPLATE}")
    payload = load_dataset(SOURCE)
    template_html = TEMPLATE.read_text(encoding="utf-8")

    for variant, target in VARIANT_TARGETS.items():
        variant_html = apply_variant(template_html, variant)
        new_html, size = inject(variant_html, payload, target.name)
        target.write_text(new_html, encoding="utf-8")
        print(f"Iniettato {SOURCE.name} in {target.name} ({size} byte, variante={variant}, "
              f"{len(payload.get('offers', []))} offerte, {len(payload.get('providers', []))} fornitori)")


if __name__ == "__main__":
    main()
