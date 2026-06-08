#!/usr/bin/env python3
"""P4 — propose_schemas.py.

Produce 2 JSON-LD `@graph` schema variants per fornitore × axis:
  - Variant A (entity-rich): Organization + WebSite + WebPage + Article + ItemList
    + AggregateOffer + Service + FAQPage + BreadcrumbList (9 nodes)
  - Variant B (focused): Organization + LocalBusiness + WebPage + FAQPage
    + BreadcrumbList (5 nodes)

User picks A or B per axis after seeing both. Variant chosen feeds B5 schema_inject.

NO scraping. Skeleton only — Offer×N actual data filled later by B5.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PAPERNEST_BASE = "https://www.papernest.it"


def _page_url(master, axis):
    slug = master.get("page_slug", master["slug"])
    return f"{PAPERNEST_BASE}/luce-gas/fornitori-energia-elettrica/{slug}/offerte/{axis}/"


def variant_A(master, axis, entities):
    base = _page_url(master, axis)
    org_id = f"{master['sito_web']}#org"
    site_id = f"{PAPERNEST_BASE}#website"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": org_id,
                "name": master["nome_legale"],
                "url": master["sito_web"],
                "address": {"@type": "PostalAddress", "addressLocality": master["sede"]},
            },
            {
                "@type": "WebSite",
                "@id": site_id,
                "url": PAPERNEST_BASE,
                "name": "Papernest Italia",
            },
            {
                "@type": "WebPage",
                "@id": f"{base}#webpage",
                "url": base,
                "name": f"Migliori offerte {axis} {master['nome_brand']}",
                "isPartOf": {"@id": site_id},
            },
            {
                "@type": "Article",
                "@id": f"{base}#article",
                "headline": f"Migliori offerte {axis} {master['nome_brand']}",
                "mainEntityOfPage": {"@id": f"{base}#webpage"},
                "about": {"@id": org_id},
            },
            {
                "@type": "ItemList",
                "@id": f"{base}#itemlist",
                "itemListElement": [],
            },
            {
                "@type": "AggregateOffer",
                "@id": f"{base}#aggoffer",
                "offerCount": "PLACEHOLDER",
                "lowPrice": "PLACEHOLDER",
                "highPrice": "PLACEHOLDER",
                "priceCurrency": "EUR",
                "seller": {"@id": org_id},
            },
            {
                "@type": "Service",
                "@id": f"{master['sito_web']}#service-{axis}",
                "serviceType": "Fornitura energia",
                "provider": {"@id": org_id},
            },
            {
                "@type": "FAQPage",
                "@id": f"{base}#faq",
                "mainEntity": [],
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{base}#breadcrumb",
                "itemListElement": [],
            },
        ],
        "_meta": {
            "variant": "A",
            "axis": axis,
            "fornitore": master["slug"],
            "entities_used": entities.get(axis, []),
            "description": "Entity-rich — full coverage Organization + AggregateOffer + Service for E-A-T signal",
        },
    }


def variant_B(master, axis, entities):
    base = _page_url(master, axis)
    org_id = f"{master['sito_web']}#org"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": org_id,
                "name": master["nome_legale"],
                "url": master["sito_web"],
            },
            {
                "@type": "LocalBusiness",
                "@id": f"{master['sito_web']}#localbiz",
                "name": master["nome_legale"],
                "address": {"@type": "PostalAddress", "addressLocality": master["sede"]},
            },
            {
                "@type": "WebPage",
                "@id": f"{base}#webpage",
                "url": base,
                "name": f"Migliori offerte {axis} {master['nome_brand']}",
            },
            {
                "@type": "FAQPage",
                "@id": f"{base}#faq",
                "mainEntity": [],
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{base}#breadcrumb",
                "itemListElement": [],
            },
        ],
        "_meta": {
            "variant": "B",
            "axis": axis,
            "fornitore": master["slug"],
            "entities_used": entities.get(axis, [])[:3],
            "description": "Focused — minimal nodes, faster Google parse, lower risk of validation errors",
        },
    }


def main():
    ap = argparse.ArgumentParser(description="P4 propose_schemas — 2 JSON-LD variants per fornitore × axis")
    ap.add_argument("--fornitore", required=True, help="Slug fornitore (key in master.json)")
    ap.add_argument("--axis", required=True, choices=["luce", "gas", "prezzo-fisso", "prezzo-variabile"])
    ap.add_argument("--master", required=True, help="Path fornitori-master.json")
    ap.add_argument("--entities", required=True, help="Path entities.json (P2b output)")
    ap.add_argument("--out-dir", required=True, help="Output dir for schema variants")
    args = ap.parse_args()

    master_path = Path(args.master)
    if not master_path.is_file():
        print(f"ERROR: master not found: {master_path}", file=sys.stderr)
        sys.exit(1)

    master_data = json.loads(master_path.read_text())
    if args.fornitore not in master_data:
        print(f"ERROR: fornitore '{args.fornitore}' not in master file. Available: {list(master_data.keys())}", file=sys.stderr)
        sys.exit(1)
    master = master_data[args.fornitore]

    entities_path = Path(args.entities)
    if entities_path.is_file():
        entities = json.loads(entities_path.read_text()).get("entities_per_axis", {})
    else:
        print(f"WARN: entities file not found, using empty: {entities_path}", file=sys.stderr)
        entities = {}

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    a_path = out / f"{args.axis}_option_A.json"
    b_path = out / f"{args.axis}_option_B.json"
    a_path.write_text(json.dumps(variant_A(master, args.axis, entities), indent=2, ensure_ascii=False))
    b_path.write_text(json.dumps(variant_B(master, args.axis, entities), indent=2, ensure_ascii=False))
    print(f"Proposed 2 schema variants for {args.fornitore}/{args.axis}:")
    print(f"  → {a_path}")
    print(f"  → {b_path}")


if __name__ == "__main__":
    main()
