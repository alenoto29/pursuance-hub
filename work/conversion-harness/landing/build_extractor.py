#!/usr/bin/env python3
"""Inietta landing/extract_pdf_text.js in switch-funnel.html tra i marker
/*SWF_EXTRACTOR_START*/ e /*SWF_EXTRACTOR_END*/. Idempotente (stesso pattern
di build_catalog.py). Blocca se il modulo contiene il carattere dollar
(vincolo costanti WP: mai dollar nel bundle)."""
from pathlib import Path
import sys

HERE = Path(__file__).parent
MODULE = HERE / "extract_pdf_text.js"
BUNDLE = HERE / "switch-funnel.html"
START = "/*SWF_EXTRACTOR_START*/"
END = "/*SWF_EXTRACTOR_END*/"


def main() -> int:
    module = MODULE.read_text(encoding="utf-8").strip()
    if "$" in module:
        print("FAIL: extract_pdf_text.js contiene il carattere dollar — vietato nel bundle")
        return 1
    html = BUNDLE.read_text(encoding="utf-8")
    start_i = html.find(START)
    end_i = html.find(END)
    if start_i < 0 or end_i < 0 or end_i < start_i:
        print("FAIL: marker SWF_EXTRACTOR_START/END non trovati in switch-funnel.html")
        return 1
    new_html = html[: start_i + len(START)] + "\n" + module + "\n" + html[end_i:]
    BUNDLE.write_text(new_html, encoding="utf-8")
    if "$" in new_html:
        print("FAIL: il bundle contiene il carattere dollar dopo l'iniezione")
        return 1
    print(f"OK: estrattore iniettato ({len(module)} char), bundle senza dollar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
