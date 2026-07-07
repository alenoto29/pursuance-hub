#!/usr/bin/env python3
"""Inietta tools/.tmp/comparator_data.json nel bundle comparator.html.

Sostituisce il contenuto tra i marker <script id="cmp-data" type="application/json">
...</script> con il JSON compatto del dataset. Guardie (exit 1 su violazione):
  - zero caratteri '$' nel file finale (vincolo WP papernest — costanti $...$)
  - JSON parsabile
  - dimensione < 500KB
  - marker presente nel template

Idempotente: rilanciare dopo ogni refresh del dataset. Il dataset sorgente ha
una chiave '_run_log' di debug che viene rimossa dal bundle (non serve a runtime).

Uso: python3 tools/build_bundle.py
Vedi openspec/changes/add-verivox-comparator/implementation-guide.md § Vincoli bundle.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / ".tmp" / "comparator_data.json"
TARGET = HERE.parent / "comparator.html"
MAX_BYTES = 500_000

MARKER_RE = re.compile(
    r'(<script id="cmp-data" type="application/json">).*?(</script>)',
    re.DOTALL,
)


def load_dataset(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        d = json.load(fh)
    d.pop("_run_log", None)  # debug-only, non va nel bundle
    return d


def inject(target: Path, payload: dict) -> str:
    html = target.read_text(encoding="utf-8")
    if not MARKER_RE.search(html):
        sys.exit("ERROR: marker <script id=\"cmp-data\" ...> non trovato in comparator.html")
    payload_js = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    # il templating costanti WP papernest interpreta le coppie $...$ e corrompe il bundle
    if "$" in payload_js:
        sys.exit("ERROR: il dataset contiene il carattere '$' — vietato nel bundle WP")
    new_html = MARKER_RE.sub(lambda m: m.group(1) + payload_js + m.group(2), html, count=1)
    # guardia su tutto il file (template + dataset iniettato): zero '$'
    if "$" in new_html:
        sys.exit("ERROR: comparator.html contiene il carattere '$' dopo l'iniezione — vietato (vincolo WP)")
    size = len(new_html.encode("utf-8"))
    if size >= MAX_BYTES:
        sys.exit(f"ERROR: comparator.html è {size} byte (>= {MAX_BYTES}) — supera il limite bundle")
    # guardia JSON parsabile
    m = MARKER_RE.search(new_html)
    json.loads(m.group(0)[len('<script id="cmp-data" type="application/json">'):-len("</script>")])
    target.write_text(new_html, encoding="utf-8")
    return size


def main() -> None:
    if not SOURCE.exists():
        sys.exit(f"ERROR: dataset sorgente mancante: {SOURCE} — lancia prima build_comparator_data.py")
    payload = load_dataset(SOURCE)
    size = inject(TARGET, payload)
    print(f"Iniettato {SOURCE.name} in {TARGET.name} ({size} byte, "
          f"{len(payload.get('offers', []))} offerte, {len(payload.get('providers', []))} fornitori)")


if __name__ == "__main__":
    main()