#!/usr/bin/env python3
"""Inietta il catalogo offerte B2C nel bundle switch-funnel.html.

Legge fixtures/offer_catalog.from_ops.csv (output di scripts/normalize_ops_offers.py),
filtra B2C + is_currently_available=Yes, ed emette JSON compatto tra i marker
/*SWF_CATALOG_START*/ ... /*SWF_CATALOG_END*/ dentro landing/switch-funnel.html.
Idempotente: rilanciare dopo ogni refresh del CSV Ops.
"""
import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parent / "fixtures" / "offer_catalog.from_ops.csv"
DEFAULT_TARGET = HERE / "switch-funnel.html"

START = "/*SWF_CATALOG_START*/"
END = "/*SWF_CATALOG_END*/"


def load_offers(source: Path) -> list[dict]:
    with source.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    offers = []
    for r in rows:
        if r["market_segment"] != "B2C" or r["is_currently_available"] != "Yes":
            continue
        offers.append({
            "id": r["offer_id"],
            "supplier": r["supplier"],
            "name": r["offer_name"],
            "type": r["service_type"],           # luce | gas | dual
            "pricing": r["pricing_type"],        # fisso | variabile
            "unit": float(r["unit_price_effective_eur"]) if r["unit_price_effective_eur"] else None,
            "fee": float(r["monthly_fee_eur"]) if r["monthly_fee_eur"] else 0.0,
            "partner": r["is_partner"] == "true",
            "url": r["cta_url"],
        })
    return offers


def inject(target: Path, offers: list[dict], snapshot: str) -> None:
    payload = {"snapshot": snapshot, "offers": offers}
    payload_js = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    if "$" in payload_js:
        # il templating costanti WP papernest interpreta le coppie $...$ e corrompe il bundle
        sys.exit("ERROR: il catalogo contiene il carattere '$' — vietato nel bundle WP")
    block = (
        f"{START}\n"
        f"window.SWF_CATALOG = {payload_js};\n"
        f"{END}"
    )
    html = target.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(html):
        sys.exit(f"ERROR: marker {START} non trovato in {target}")
    target.write_text(pattern.sub(lambda _: block, html, count=1), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    ap.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    ap.add_argument("--snapshot", default=date.today().isoformat())
    args = ap.parse_args()

    offers = load_offers(args.source)
    if not offers:
        sys.exit("ERROR: nessuna offerta B2C disponibile nel catalogo sorgente")
    inject(args.target, offers, args.snapshot)
    kinds = {}
    for o in offers:
        kinds[o["type"]] = kinds.get(o["type"], 0) + 1
    print(f"Iniettate {len(offers)} offerte ({kinds}) in {args.target} — snapshot {args.snapshot}")


if __name__ == "__main__":
    main()
