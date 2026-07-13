#!/usr/bin/env python3
"""Invarianti bloccanti del modello warehouse a 4 oggetti (ADR 2026-07-10).

Scansiona i 6 MD flow + attribution-a-to-z.md + attribution-flows.html.
Exit 1 su violazione. Invarianti (dall'ADR):
  I1  nessun record SKAN contiene appsflyer_id/CUID/user id
      → proxy: nessuna riga BQ user-level con tipo contenente "SKAN"
  I2  nessuna riga user-level con media_source_normalized NULL/vuoto
      (le righe esempio nei doc mostrano la colonna normalized; il RAW
      può essere vuoto — report organici — e va preservato, mai falsificato)
  I3  nessuna campagna modellata assegnata a una persona
      → proxy: nessuna riga BQ user-level con tipo "skan_modeled"
  I5  spiegazioni CUID: mai "scollegati per sempre" (il bridge retro-collega)
  I4  (grain dichiarato su output modellati) non automatizzabile → review manuale.
Info non bloccante: conteggio marker [DA VERIFICARE].
"""

import re
import sys
from pathlib import Path

FLOWS_DIR = Path(__file__).parent
FILES = sorted(FLOWS_DIR.glob("0*.md")) + [FLOWS_DIR / "attribution-flows.html",
                                           FLOWS_DIR.parent / "attribution-a-to-z.md"]
# Companion HTML: scan testuale leggero (struttura <table>, non i parser BQ) — anti-regressione modello.
COMPANION = [FLOWS_DIR / "flussi-per-manager.html", FLOWS_DIR.parent / "attribution-flow-map.html"]

BQ_MD_RE = re.compile(r"`([^`\n|]+\|[^`\n]+\|[^`\n]+\|[^`\n]+\|[^`\n]+\|[^`\n]+\|[^`\n]+)`")
BQ_JS_RE = re.compile(r'\{\s*"af":\s*"[^"]*",\s*"u":\s*"[^"]*",\s*"ms":\s*"([^"]*)",\s*"camp":\s*"[^"]*",\s*"os":\s*"[^"]*",\s*"v":\s*"[^"]*",\s*"t":\s*"([^"]*)"')
DV_RE = re.compile(r"\[?DA VERIFICARE", re.IGNORECASE)
DV_MARKER_RE = re.compile(r"\[DA VERIFICARE[^\]]*\]")  # marker completo (solo MD)


def bq_rows(path, text):
    """(media_source, tipo) per ogni riga BQ user-level trovata nel file."""
    rows = []
    if path.suffix == ".html":
        for m in BQ_JS_RE.finditer(text):
            rows.append((m.group(1), m.group(2)))
    else:
        for m in BQ_MD_RE.finditer(text):
            f = [c.strip() for c in m.group(1).split("|")]
            if len(f) == 7 and f[0].startswith("af-"):
                rows.append((f[2], f[6]))
    return rows


def malformed_markers(path, text):
    """Marker [DA VERIFICARE ...] senza formato completo (motivo+fonte+owner+trigger).
    Solo file .md (nell'HTML i marker sono trasformati in chip senza bracket)."""
    if path.suffix != ".md":
        return []
    out = []
    for m in DV_MARKER_RE.findall(text):
        low = m.lower()
        has_trigger = "trigger:" in low or "rivedere" in low
        if not ("fonte:" in low and "owner:" in low and has_trigger):
            out.append(m[:90])
    return out


def main():
    fails, warns, dv_total = [], [], 0
    for path in FILES:
        if not path.exists():
            fails.append(f"{path.name}: file mancante")
            continue
        text = path.read_text(encoding="utf-8")
        dv_total += len(DV_RE.findall(text))
        for ms, tipo in bq_rows(path, text):
            if "SKAN" in tipo:
                fails.append(f"{path.name}: I1 — riga user-level con tipo SKAN ({ms} | {tipo})")
            if ms.strip("*") in ("NULL", ""):
                fails.append(f"{path.name}: I2 — riga user-level con media_source_normalized NULL/vuoto (tipo {tipo})")
            if "skan_modeled" in tipo:
                fails.append(f"{path.name}: I3 — skan_modeled assegnato a una persona")
        for i, line in enumerate(text.splitlines(), 1):
            if "scollegat" in line and "per sempre" in line:
                fails.append(f"{path.name}:{i}: I5 — 'scollegati per sempre' (il bridge retro-collega, vedi ADR)")
        for mk in malformed_markers(path, text):
            warns.append(f"{path.name}: marker sotto-specificato (manca fonte/owner/trigger) → {mk}…")

    # Companion HTML: scan testuale anti-regressione (table cell NULL person-row + mito CUID)
    for path in COMPANION:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r">\s*NULL\s*</td>", text):
            fails.append(f"{path.name}: I2 — cella tabella media_source/campaign = NULL (mostrare la colonna normalized: 'organic'/'—')")
        for i, line in enumerate(text.splitlines(), 1):
            if "scollegat" in line and "per sempre" in line:
                fails.append(f"{path.name}:{i}: I5 — 'scollegati per sempre' (il bridge retro-collega, vedi ADR)")

    print(f"[info] marker DA VERIFICARE totali: {dv_total}")
    if warns:
        print(f"\nWARN — {len(warns)} marker non conformi (regola: motivo+fonte+owner+trigger):")
        for w in warns:
            print("  ⚠", w)
    if fails:
        print(f"\nFAIL — {len(fails)} violazioni invarianti (ADR 2026-07-10):")
        for f in fails:
            print("  ✗", f)
        return 1
    print("\nOK: nessuna violazione invarianti" + (" (con WARN sopra)" if warns else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
