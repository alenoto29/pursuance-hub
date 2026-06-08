#!/usr/bin/env python3
"""02_write_csv.py — dedup + QA gates + scrittura CSV finale.

Input : <run-dir>/.tmp/enriched.json
Output: <run-dir>/OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv

QA gates (exit 1 su violazione, CSV non scritto):
  - email != not_found  =>  email_source_url non vuoto (consistenza, anti-hallucination)
  - articolo_prova presente per ogni riga
  - nessun duplicato author_name+publisher
  - market in {IT, ES, FR}
"""
import argparse
import csv
import json
import sys
from pathlib import Path

VALID_MARKETS = {"IT", "ES", "FR"}
COLUMNS = ["giornalista", "publisher", "email", "email_source_url",
           "articolo_prova", "topic", "angolo", "market", "note"]


def dedup_journalists(rows):
    """Pura: 1 riga per author_name+publisher (tiene la prima occorrenza)."""
    seen = set()
    out = []
    for r in rows:
        key = (r["author_name"].strip().lower(), r["publisher"].strip().lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def qa_gates(rows, market):
    """Pura: (ok, errors). Non scrive niente."""
    errors = []
    if market not in VALID_MARKETS:
        errors.append(f"market invalido: {market}")
    seen = set()
    for r in rows:
        who = f"{r.get('author_name')}@{r.get('publisher')}"
        if r.get("email", "not_found") != "not_found" and not r.get("email_source_url"):
            errors.append(f"{who}: email senza email_source_url (anti-hallucination)")
        if not r.get("article_url"):
            errors.append(f"{who}: articolo_prova mancante")
        key = (str(r.get("author_name")).lower(), str(r.get("publisher")).lower())
        if key in seen:
            errors.append(f"{who}: duplicato")
        seen.add(key)
    return (len(errors) == 0, errors)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--angle", required=True)
    ap.add_argument("--market", required=True)
    ap.add_argument("--date", required=True, help="YYYY-MM-DD per nome file (riproducibile)")
    args = ap.parse_args()
    run = Path(args.run_dir)
    rows = json.loads((run / ".tmp" / "enriched.json").read_text())
    rows = dedup_journalists(rows)

    ok, errors = qa_gates(rows, args.market)
    if not ok:
        print("QA FAIL:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    out_dir = run / "OUTPUT"
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_topic = args.topic.lower().replace(" ", "-")
    path = out_dir / f"journalists_{args.market}_{safe_topic}_{args.date}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([
                r.get("author_name", ""), r.get("publisher", ""),
                r.get("email", "not_found"), r.get("email_source_url", ""),
                r.get("article_url", ""), args.topic, args.angle, args.market,
                r.get("note", ""),
            ])
    real = sum(1 for r in rows if r.get("email", "not_found") != "not_found")
    print(f"QA PASS. {len(rows)} righe ({real} con email reale) -> {path}")


if __name__ == "__main__":
    main()
