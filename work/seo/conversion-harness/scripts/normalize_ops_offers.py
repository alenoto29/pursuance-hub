#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

DEFAULT_SOURCE = (
    Path(__file__).resolve().parents[2]
    / "landing-risparmio"
    / "Italy O&R __ Ops offers overview - Energy.csv"
)
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "fixtures" / "offer_catalog.from_ops.csv"

# allineati alle pagine compara/best_offers (aggiornamento 2026-07-06)
PUN_EUR_KWH = 0.1195
PSV_EUR_SMC = 0.5018
ANNUAL_KWH = 2600
ANNUAL_SMC = 1400

OUTPUT_FIELDS = [
    "offer_id",
    "supplier",
    "offer_name",
    "service_type",
    "pricing_type",
    "estimated_annual_cost_eur",
    "commercial_priority",
    "is_partner",
    "cta_url",
    "compliance_note",
    "source_row",
    "source_vertical",
    "market_segment",
    "is_currently_available",
    "unit_price_raw",
    "unit_price_effective_eur",
    "monthly_fee_eur",
    "annual_consumption_assumption",
    "pun_assumption_eur_kwh",
    "psv_assumption_eur_smc",
]

CTA_BY_SUPPLIER = {
    "iren": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/",
    "engie": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/",
    "magis": "https://www.papernest.it/luce-gas/compara/",
}


def slugify(value):
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def parse_decimal(value):
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    cleaned = cleaned.replace("€", "").replace("%", "").replace(",", ".")
    cleaned = re.sub(r"[^0-9.+-]", "", cleaned)
    if not cleaned:
        return None
    return float(cleaned)


def parse_price(raw, service_type):
    normalized = raw.strip().upper().replace(",", ".")
    if not normalized:
        raise ValueError("Missing unit price")

    if service_type == "luce":
        base_marker = "PUN"
        base_value = PUN_EUR_KWH
    elif service_type == "gas":
        base_marker = "PSV"
        base_value = PSV_EUR_SMC
    else:
        raise ValueError(f"Unsupported service type: {service_type}")

    if base_marker in normalized:
        numbers = re.findall(r"[0-9]+(?:\.[0-9]+)?", normalized)
        spread = float(numbers[0]) if numbers else 0.0
        return "variabile", spread, base_value + spread

    unit_price = parse_decimal(normalized)
    if unit_price is None:
        raise ValueError(f"Cannot parse unit price: {raw}")
    return "fisso", unit_price, unit_price


def map_service_type(vertical):
    if vertical == "Electricity":
        return "luce"
    if vertical == "Gas":
        return "gas"
    raise ValueError(f"Unsupported vertical: {vertical}")


def commercial_priority(row):
    overall_score = parse_decimal(row.get("Overall Score", ""))
    if overall_score is not None:
        return round(overall_score * 20, 2)

    scores = [
        parse_decimal(row.get("Commissioning competitiveness", "")),
        parse_decimal(row.get("Brand awareness", "")),
        parse_decimal(row.get("Competitiveness in the market", "")),
    ]
    scores = [score for score in scores if score is not None]
    if not scores:
        return 50.0
    return round((sum(scores) / len(scores)) * 20, 2)


def cta_url(supplier):
    return CTA_BY_SUPPLIER.get(supplier.strip().lower(), "https://www.papernest.it/luce-gas/compara/")


def normalize_row(row, source_row):
    service_type = map_service_type(row["Vertical"].strip())
    pricing_type, unit_raw_value, unit_effective = parse_price(row["Cost per KwH/Smc"], service_type)
    monthly_fee = parse_decimal(row["Costi di commercializzazione"]) or 0.0
    consumption = ANNUAL_KWH if service_type == "luce" else ANNUAL_SMC
    estimated_annual_cost = round((unit_effective * consumption) + (monthly_fee * 12), 2)
    supplier = row["Provider"].strip()
    offer_name = row["Offer name"].strip()

    return {
        "offer_id": f"{slugify(supplier)}-{slugify(offer_name)}-{service_type}",
        "supplier": supplier,
        "offer_name": offer_name,
        "service_type": service_type,
        "pricing_type": pricing_type,
        "estimated_annual_cost_eur": f"{estimated_annual_cost:.2f}",
        "commercial_priority": f"{commercial_priority(row):.2f}",
        "is_partner": "true",
        "cta_url": cta_url(supplier),
        "compliance_note": "Stima indicativa basata su assunzioni standard; servizio papernest gratuito.",
        "source_row": str(source_row),
        "source_vertical": row["Vertical"].strip(),
        "market_segment": row["B2C/B2B"].strip(),
        "is_currently_available": row["The offer is currently available"].strip(),
        "unit_price_raw": row["Cost per KwH/Smc"].strip(),
        "unit_price_effective_eur": f"{unit_effective:.5f}",
        "monthly_fee_eur": f"{monthly_fee:.2f}",
        "annual_consumption_assumption": str(consumption),
        "pun_assumption_eur_kwh": f"{PUN_EUR_KWH:.4f}",
        "psv_assumption_eur_smc": f"{PSV_EUR_SMC:.4f}",
    }


def read_ops_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))

    header_index = None
    for index, row in enumerate(rows):
        if "Vertical" in row and "Offer name" in row:
            header_index = index
            break
    if header_index is None:
        raise ValueError("Cannot find Ops CSV header row")

    headers = rows[header_index]
    records = []
    for source_row, values in enumerate(rows[header_index + 1:], start=header_index + 2):
        padded = values + [""] * (len(headers) - len(values))
        record = dict(zip(headers, padded))
        if record.get("Vertical", "").strip() in ("Electricity", "Gas"):
            records.append((source_row, record))
    return records


def build_dual_offers(offers):
    by_supplier = {}
    for offer in offers:
        by_supplier.setdefault(offer["supplier"], {}).setdefault(offer["service_type"], []).append(offer)

    dual_offers = []
    for supplier, grouped in by_supplier.items():
        luce = sorted(grouped.get("luce", []), key=lambda row: float(row["estimated_annual_cost_eur"]))
        gas = sorted(grouped.get("gas", []), key=lambda row: float(row["estimated_annual_cost_eur"]))
        if not luce or not gas:
            continue
        luce_offer = luce[0]
        gas_offer = gas[0]
        annual_cost = float(luce_offer["estimated_annual_cost_eur"]) + float(gas_offer["estimated_annual_cost_eur"])
        priority = (float(luce_offer["commercial_priority"]) + float(gas_offer["commercial_priority"])) / 2
        pricing_types = {luce_offer["pricing_type"], gas_offer["pricing_type"]}
        pricing_type = pricing_types.pop() if len(pricing_types) == 1 else "misto"
        dual_offers.append({
            "offer_id": f"{slugify(supplier)}-dual-best-b2c",
            "supplier": supplier,
            "offer_name": f"{luce_offer['offer_name']} + {gas_offer['offer_name']}",
            "service_type": "dual",
            "pricing_type": pricing_type,
            "estimated_annual_cost_eur": f"{annual_cost:.2f}",
            "commercial_priority": f"{priority:.2f}",
            "is_partner": "true",
            "cta_url": cta_url(supplier),
            "compliance_note": "Combinazione deterministica della migliore offerta luce e gas B2C attiva; servizio papernest gratuito.",
            "source_row": f"{luce_offer['source_row']}+{gas_offer['source_row']}",
            "source_vertical": "Synthetic dual",
            "market_segment": "B2C",
            "is_currently_available": "Yes",
            "unit_price_raw": f"{luce_offer['unit_price_raw']} | {gas_offer['unit_price_raw']}",
            "unit_price_effective_eur": "",
            "monthly_fee_eur": f"{float(luce_offer['monthly_fee_eur']) + float(gas_offer['monthly_fee_eur']):.2f}",
            "annual_consumption_assumption": f"{ANNUAL_KWH} kWh + {ANNUAL_SMC} Smc",
            "pun_assumption_eur_kwh": f"{PUN_EUR_KWH:.4f}",
            "psv_assumption_eur_smc": f"{PSV_EUR_SMC:.4f}",
        })
    return dual_offers


def normalize_ops_offers(source_path, include_dual=True):
    normalized = []
    for source_row, row in read_ops_rows(source_path):
        if row["B2C/B2B"].strip() != "B2C":
            continue
        if row["The offer is currently available"].strip().lower() != "yes":
            continue
        if "(only" in row["Offer name"].strip().lower() or "(bundle" in row["Offer name"].strip().lower():
            # nota vincolo Ops nel nome ("only in bundle", "only for pertinenze",
            # "bundle e-bike", ...): offerta non proponibile al profilo casa generico
            continue
        normalized.append(normalize_row(row, source_row))

    normalized.sort(key=lambda row: (row["supplier"], row["service_type"], row["estimated_annual_cost_eur"]))
    if include_dual:
        normalized.extend(build_dual_offers(normalized))
    return normalized


def write_catalog(path, rows):
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--no-dual", action="store_true")
    args = parser.parse_args()

    rows = normalize_ops_offers(args.source, include_dual=not args.no_dual)
    write_catalog(args.out, rows)
    print(f"Wrote {len(rows)} offers to {args.out}")


if __name__ == "__main__":
    main()
