#!/usr/bin/env python3
"""Embed existing Ops catalog prices in the standalone WordPress fragment."""
import csv
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlparse

PROJECT = Path(__file__).resolve().parent
SOURCE = PROJECT.parent / "conversion-harness/fixtures/offer_catalog.from_ops.csv"
TARGET = PROJECT / "testo.html"
START = "  // PEC_CATALOG_START\n"
END = "  // PEC_CATALOG_END"


def build():
    offers = []
    with SOURCE.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["service_type"] not in {"luce", "gas"}:
                continue
            if row["market_segment"] != "B2C" or row["is_currently_available"] != "Yes":
                continue
            price = float(row["unit_price_effective_eur"])
            fee = float(row["monthly_fee_eur"])
            index = float(row["pun_assumption_eur_kwh"] if row["service_type"] == "luce" else row["psv_assumption_eur_smc"])
            if not all(math.isfinite(value) and value >= 0 for value in (price, fee, index)):
                raise ValueError("Invalid price in " + row["offer_id"])
            if row["pricing_type"] not in {"fisso", "variabile"}:
                raise ValueError("Unsupported pricing type")
            url = urlparse(row["cta_url"])
            if url.scheme != "https" or url.netloc != "www.papernest.it" or url.username or url.password:
                raise ValueError("Unexpected CTA destination")
            expected = round(price * float(row["annual_consumption_assumption"]) + fee * 12, 2)
            if abs(expected - float(row["estimated_annual_cost_eur"])) > 0.01:
                raise ValueError("Catalog cost mismatch: " + row["offer_id"])
            offers.append({
                "id": row["offer_id"], "supplier": row["supplier"], "name": row["offer_name"],
                "service": row["service_type"], "pricing": row["pricing_type"],
                "unitPrice": price, "monthlyFee": fee,
                "spread": round(price - index, 5) if row["pricing_type"] == "variabile" else 0,
                "partner": row["is_partner"].lower() == "true", "cta": row["cta_url"],
                "sourceRow": int(row["source_row"]),
            })
    if not offers or len({offer["id"] for offer in offers}) != len(offers):
        raise ValueError("Missing offers or duplicate IDs")
    payload = json.dumps(offers, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    if chr(36) in payload:
        raise ValueError("WordPress constant delimiter in catalog")
    html = TARGET.read_text(encoding="utf-8")
    if html.count(START) != 1 or html.count(END) != 1:
        raise ValueError("Catalog markers missing or repeated")
    before, rest = html.split(START)
    _, after = rest.split(END)
    TARGET.write_text(before + START + "  var catalog = " + payload + ";\n" + END + after, encoding="utf-8")
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    print(f"Embedded {len(offers)} offers; source sha256 {digest}")


if __name__ == "__main__":
    build()
