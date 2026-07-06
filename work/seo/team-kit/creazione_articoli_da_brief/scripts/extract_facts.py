#!/usr/bin/env python3
"""
extract_facts.py — estrazione deterministica dei fatti dal brief CSV (Step 1).

PERCHE': lo Step 1 (gate coerenza fornitore) e' per meta' meccanico. Numeri verdi, PEC,
email, URL, P.IVA si estraggono da M:N con regex senza far rileggere all'LLM tutto il CSV
grezzo. Guadagno doppio: meno token in contesto E un gate piu' affidabile (una regex non si
perde un numero a riga 90, un modello distratto si'). L'LLM giudica solo l'ATTRIBUZIONE al
fornitore in input, non deve estrarre.

USO:
  python extract_facts.py brief.csv [--cols M,N] [--supplier "AGN Energia"]

OUTPUT (stdout): tabella markdown dei fatti (tipo | valore | riga | cella) +,
se passato --supplier, un flag euristico sui fatti che NON contengono il nome del fornitore
(candidati a fornitore-residuo, da confermare a giudizio dell'LLM nello Step 1).
"""

import argparse
import csv
import re
import sys
from pathlib import Path

# Pattern fattuali. Volutamente larghi: meglio un falso positivo che un numero perso.
PATTERNS = {
    "numero_verde": re.compile(r"\b80[0-9][\s.\-]?\d{3}[\s.\-]?\d{2,4}([\s.\-]?\d{2,3})?\b"),
    "telefono": re.compile(r"\b0\d{1,3}[\s.\-/]?\d{3,4}[\s.\-]?\d{3,4}\b"),
    "cellulare": re.compile(r"\b3\d{2}[\s.\-]?\d{3}[\s.\-]?\d{3,4}\b"),
    "pec": re.compile(r"\b[\w.\-]+@(?:pec\.|legalmail\.|[\w.\-]*pec[\w.\-]*\.)[\w.\-]+\b", re.I),
    "email": re.compile(r"\b[\w.\-]+@[\w.\-]+\.[a-z]{2,}\b", re.I),
    "url": re.compile(r"\bhttps?://[^\s)>\"']+", re.I),
    "piva": re.compile(r"\bP\.?\s?IVA[:\s]*\d{11}\b|\b\d{11}\b"),
    "cap_citta": re.compile(r"\b\d{5}\s+[A-Z][a-zA-Z'\s]+\([A-Z]{2}\)"),
}

COL_INDEX = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}


def main():
    ap = argparse.ArgumentParser(description="Estrae fatti dal brief CSV (Step 1).")
    ap.add_argument("csv_path", help="Path al brief CSV.")
    ap.add_argument("--cols", default="M,N",
                    help="Colonne da scansionare (lettere separate da virgola). Default M,N.")
    ap.add_argument("--supplier", default=None,
                    help="Nome fornitore in input: i fatti che non lo contengono vengono flaggati.")
    ap.add_argument("--delimiter", default=None, help="Delimitatore CSV (auto-detect se omesso).")
    args = ap.parse_args()

    path = Path(args.csv_path)
    if not path.exists():
        sys.exit(f"ERRORE: CSV non trovato: {path}")

    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    delim = args.delimiter or (";" if raw.count(";") > raw.count(",") else ",")
    rows = list(csv.reader(raw.splitlines(), delimiter=delim))

    target_cols = [COL_INDEX[c.strip().upper()] for c in args.cols.split(",") if c.strip()]
    supplier_tokens = set(re.findall(r"\w+", args.supplier.lower())) if args.supplier else set()

    facts = []  # (tipo, valore, riga, cella)
    for r, row in enumerate(rows, start=1):
        for ci in target_cols:
            if ci >= len(row):
                continue
            cell = row[ci]
            if not cell or not cell.strip():
                continue
            col_letter = next(k for k, v in COL_INDEX.items() if v == ci)
            seen = set()
            for kind, rx in PATTERNS.items():
                for m in rx.finditer(cell):
                    val = m.group(0).strip()
                    if val in seen:
                        continue
                    seen.add(val)
                    facts.append((kind, val, r, f"{col_letter}{r}"))

    if not facts:
        print("Nessun fatto estratto dalle colonne richieste. Verifica --cols e il delimitatore.")
        return

    # email contiene anche le pec: togli i duplicati email che sono gia' pec
    pec_vals = {v for k, v, *_ in facts if k == "pec"}
    facts = [f for f in facts if not (f[0] == "email" and f[1] in pec_vals)]

    print(f"# Fatti estratti dal brief ({len(facts)}) — colonne {args.cols}\n")
    print("| Tipo | Valore | Cella | Flag |")
    print("|---|---|---|---|")
    for kind, val, r, cell in facts:
        flag = ""
        if supplier_tokens and kind in ("email", "pec", "url"):
            low = val.lower()
            if not any(tok in low for tok in supplier_tokens if len(tok) >= 4):
                flag = "verifica attribuzione"
        print(f"| {kind} | `{val}` | {cell} | {flag} |")

    if supplier_tokens:
        print(f"\n<!-- Flag = il valore non contiene il nome fornitore '{args.supplier}'. "
              f"NON e' un blocco automatico: l'LLM conferma nello Step 1 se e' fornitore-residuo "
              f"o un canale legittimo (es. dominio terzo del distributore). -->")


if __name__ == "__main__":
    main()
