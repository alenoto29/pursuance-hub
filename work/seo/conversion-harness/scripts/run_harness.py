#!/usr/bin/env python3
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

CONFIDENCE_THRESHOLD = 0.90
REQUIRED_LEAD_FIELDS = ("first_name", "last_name", "email", "phone")
DISCLAIMER = (
    "Le stime sono indicative e basate sui dati disponibili nella bolletta. "
    "Il servizio papernest e gratuito e non comporta obbligo di attivazione."
)


def load_json(path):
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def load_offers(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return [normalize_offer(row) for row in rows]


def normalize_offer(row):
    return {
        "offer_id": row["offer_id"],
        "supplier": row["supplier"],
        "offer_name": row["offer_name"],
        "service_type": row["service_type"],
        "pricing_type": row["pricing_type"],
        "estimated_annual_cost_eur": float(row["estimated_annual_cost_eur"]),
        "commercial_priority": float(row["commercial_priority"]),
        "is_partner": row["is_partner"].strip().lower() == "true",
        "cta_url": row["cta_url"],
        "compliance_note": row.get("compliance_note", ""),
    }


def confidence_gate(bill):
    reasons = []
    confidence = bill.get("extraction_confidence", {}).get("overall", 0)
    if confidence < CONFIDENCE_THRESHOLD:
        reasons.append(f"overall confidence {confidence:.2f} below {CONFIDENCE_THRESHOLD:.2f}")

    service_type = bill.get("service_type")
    if service_type in ("luce", "dual") and bill.get("annual_kwh") is None:
        reasons.append("missing annual_kwh")
    if service_type in ("gas", "dual") and bill.get("annual_smc") is None:
        reasons.append("missing annual_smc")
    if bill.get("annual_spend_eur") is None:
        reasons.append("missing annual_spend_eur")

    return reasons


def compatible_offer(bill_service_type, offer_service_type):
    if bill_service_type == offer_service_type:
        return True
    if bill_service_type in ("luce", "gas") and offer_service_type == "dual":
        return True
    return False


def rank_offers(bill, offers):
    annual_spend = float(bill["annual_spend_eur"])
    candidates = [
        offer for offer in offers
        if offer["is_partner"] and compatible_offer(bill["service_type"], offer["service_type"])
    ]
    for offer in candidates:
        saving = annual_spend - offer["estimated_annual_cost_eur"]
        offer["estimated_annual_saving_eur"] = round(saving, 2)
        offer["score"] = round((saving * 0.8) + offer["commercial_priority"], 2)

    return sorted(candidates, key=lambda offer: offer["score"], reverse=True)


def build_commercial_summary(primary_offer, saving):
    if not primary_offer:
        return "Non abbiamo abbastanza dati per mostrare una raccomandazione affidabile."
    if saving and saving > 0:
        return (
            f"Con {primary_offer['supplier']} {primary_offer['offer_name']} potresti ridurre "
            "la spesa annua stimata rispetto alla bolletta caricata."
        )
    return (
        f"{primary_offer['supplier']} {primary_offer['offer_name']} e la proposta piu coerente "
        "con i dati disponibili, ma il risparmio stimato non e positivo."
    )


def build_recommendation(bill, offers):
    fallback_reasons = confidence_gate(bill)
    if fallback_reasons:
        return {
            "status": "fallback_required",
            "bill_id": bill["bill_id"],
            "primary_offer": None,
            "locked_offers": [],
            "analysis": {
                "estimated_annual_saving_eur": None,
                "pain_points": bill.get("detected_pain_points", []),
                "commercial_summary": build_commercial_summary(None, None),
                "fallback_reasons": fallback_reasons,
            },
            "disclaimer": DISCLAIMER,
        }

    ranked = rank_offers(bill, offers)
    primary = ranked[0] if ranked else None
    locked = ranked[1:4]
    saving = primary["estimated_annual_saving_eur"] if primary else None

    return {
        "status": "ready",
        "bill_id": bill["bill_id"],
        "primary_offer": primary,
        "locked_offers": locked,
        "analysis": {
            "estimated_annual_saving_eur": saving,
            "pain_points": bill.get("detected_pain_points", []),
            "commercial_summary": build_commercial_summary(primary, saving),
            "fallback_reasons": [],
        },
        "disclaimer": DISCLAIMER,
    }


def validate_lead(lead):
    missing = [field for field in REQUIRED_LEAD_FIELDS if not lead.get(field)]
    if missing:
        raise ValueError(f"Missing lead fields: {', '.join(missing)}")


def write_lead_export(path, lead, bill, recommendation):
    validate_lead(lead)
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "first_name": lead["first_name"],
        "last_name": lead["last_name"],
        "email": lead["email"],
        "phone": lead["phone"],
        "source": lead.get("source", ""),
        "service_type": bill.get("service_type", ""),
        "recommended_offer_id": (
            recommendation["primary_offer"]["offer_id"]
            if recommendation.get("primary_offer") else ""
        ),
        "consent_status": lead.get("consent_status", ""),
    }
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row.keys()))
        writer.writeheader()
        writer.writerow(row)


def write_json(path, payload):
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=True, indent=2)
        handle.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bill", required=True)
    parser.add_argument("--offers", required=True)
    parser.add_argument("--lead", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--lead-out", required=True)
    args = parser.parse_args()

    bill = load_json(args.bill)
    offers = load_offers(args.offers)
    lead = load_json(args.lead)
    recommendation = build_recommendation(bill, offers)

    write_json(args.out, recommendation)
    write_lead_export(args.lead_out, lead, bill, recommendation)


if __name__ == "__main__":
    main()
