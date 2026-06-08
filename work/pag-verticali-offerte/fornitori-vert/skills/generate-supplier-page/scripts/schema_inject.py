#!/usr/bin/env python3
"""B5 — schema_inject.py.

Take chosen schema variant (A or B) from `{fornitore}/schemas/{axis}_option_{V}.json`
+ FAQ from `metadata.json` + offerte from `offerte_extracted.json` →
inject populated JSON-LD `<script type="application/ld+json">` block at end of
`codice_testo.html`. Update `metadata.json` with final `schema_jsonld` content.

Each Offer node is fully populated: name, description (codice ARERA + tipo +
durata), category, price (€/kWh or €/Smc), priceCurrency, priceSpecification
(UnitPriceSpecification + sconto if present), validFrom/validThrough (durata
blocco), url (sito fornitore), availability, areaServed, seller, itemOffered.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

PRICE_UNIT_CODE = {"luce": "KWH", "gas": "MTQ"}  # UN/CEFACT (MTQ = m³ ≈ Smc)
PRICE_UNIT_LABEL = {"luce": "€/kWh", "gas": "€/Smc"}
INDEX_LABEL = {"luce": "PUN", "gas": "PSV"}


def _iso_date(d):
    if not d:
        return None
    try:
        return datetime.strptime(d, "%Y-%m-%d").date().isoformat()
    except (ValueError, TypeError):
        return d


def _add_months(date_str, months):
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        y = d.year + (d.month - 1 + months) // 12
        m = (d.month - 1 + months) % 12 + 1
        return f"{y}-{m:02d}-{d.day:02d}"
    except (ValueError, TypeError):
        return None


def _f(v):
    try:
        return float(str(v).replace(",", ".")) if v not in (None, "—", "") else None
    except (ValueError, TypeError):
        return None


def _build_offer_node(o, axis, master, build_date):
    """Full Offer node with description, price, validity, sconto, itemOffered."""
    is_commodity = axis in ("luce", "gas")
    price_axis = axis if is_commodity else o.get("commodity", "luce")
    f1 = _f(o.get("F1"))
    ccv = _f(o.get("CCV"))
    durata = o.get("durata_mesi")
    cod = o.get("cod_offerta")
    tipo = (o.get("tipo") or "").lower()
    is_var = tipo in {"variabile", "variabile_indicizzato"}
    nome = (o.get("nome") or "").title()

    # Description = tipo + durata + codice ARERA
    desc_parts = []
    if is_var:
        desc_parts.append(f"Tariffa indicizzata {INDEX_LABEL.get(price_axis, 'PUN')} con spread {f1 if f1 is not None else '—'} {PRICE_UNIT_LABEL.get(price_axis, '€/kWh')}")
    else:
        desc_parts.append(f"Prezzo fisso bloccato {durata or '12'} mesi a {f1 if f1 is not None else '—'} {PRICE_UNIT_LABEL.get(price_axis, '€/kWh')}")
    if ccv is not None:
        desc_parts.append(f"CCV {ccv:.2f} €/anno")
    if cod and cod != "—":
        desc_parts.append(f"Codice ARERA {cod}")
    description = ". ".join(desc_parts) + "."

    # Validity
    valid_from = _iso_date(build_date)
    valid_through = None
    if durata and str(durata).isdigit():
        valid_through = _add_months(valid_from, int(durata))

    offer = {
        "@type": "Offer",
        "name": nome,
        "description": description,
        "category": "Tariffa fissa" if not is_var else f"Tariffa variabile indicizzata {INDEX_LABEL.get(price_axis, 'PUN')}",
        "priceCurrency": "EUR",
        "areaServed": {"@type": "Country", "name": "Italia"},
        "availability": "https://schema.org/InStock",
        "seller": {"@id": f"{master['sito_web']}#org"},
        "url": master["url_offerte_ufficiale"],
        "itemOffered": {"@id": f"{master['sito_web']}#service-{price_axis}"},
    }
    if cod and cod != "—":
        offer["sku"] = cod
    if valid_from:
        offer["validFrom"] = valid_from
    if valid_through:
        offer["validThrough"] = valid_through

    # Unit price (€/kWh or €/Smc) via priceSpecification
    if f1 is not None:
        offer["price"] = f"{f1:.4f}"
        offer["priceSpecification"] = {
            "@type": "UnitPriceSpecification",
            "price": f"{f1:.4f}",
            "priceCurrency": "EUR",
            "unitCode": PRICE_UNIT_CODE.get(price_axis, "KWH"),
            "referenceQuantity": {
                "@type": "QuantitativeValue",
                "value": "1",
                "unitCode": PRICE_UNIT_CODE.get(price_axis, "KWH"),
            },
        }

    # Sconti — addOn/discount
    sconti = o.get("sconti") or []
    if sconti:
        addons = []
        for s in sconti:
            for p in s.get("prezzi", []):
                pz = _f(p.get("prezzo"))
                if pz is not None:
                    addons.append({
                        "@type": "PriceSpecification",
                        "price": f"-{pz:.2f}",
                        "priceCurrency": "EUR",
                        "description": f"Sconto: {s.get('nome') or s.get('descrizione') or 'bonus'}",
                    })
        if addons:
            offer["addOn"] = addons
    return offer


def populate_schema(schema, metadata, offerte_filtered, master, italy_my, axis):
    """Fill placeholders in schema variant with real values + enriched Offer nodes."""
    base_url = metadata["url"]
    h1 = metadata["h1"]
    build_date = metadata["build_date"]
    is_commodity = axis in ("luce", "gas")

    for node in schema.get("@graph", []):
        ntype = node.get("@type")
        if ntype == "Organization":
            node.setdefault("name", master["nome_legale"])
            node["legalName"] = master["nome_legale"]
            node["url"] = master["sito_web"]
            if master.get("logo_url"):
                node["logo"] = {"@type": "ImageObject", "url": master["logo_url"]}
            if master.get("anno_fondazione"):
                node["foundingDate"] = str(master["anno_fondazione"])
            cps = []
            for label, num in [
                ("customer service", master.get("numero_verde_clienti")),
                ("sales", master.get("numero_verde_nuovi")),
                ("technical support", master.get("numero_guasti")),
            ]:
                if num and num != "—":
                    cps.append({
                        "@type": "ContactPoint",
                        "telephone": "+39" + num.replace(" ", ""),
                        "contactType": label,
                        "availableLanguage": "Italian",
                        "areaServed": "IT",
                    })
            if cps:
                node["contactPoint"] = cps
            node["areaServed"] = {"@type": "Country", "name": "Italia"}
        elif ntype == "WebPage":
            node["name"] = h1
            node.setdefault("description", metadata["meta_description"])
            node["datePublished"] = build_date
            node["inLanguage"] = "it-IT"
        elif ntype == "Article":
            node["headline"] = h1
            node["datePublished"] = build_date
            node["dateModified"] = build_date
            node["inLanguage"] = "it-IT"
            node.setdefault("author", {"@type": "Organization", "name": "papernest"})
            node.setdefault("publisher", {
                "@type": "Organization",
                "name": "Papernest Italia",
                "url": "https://www.papernest.it",
            })
        elif ntype == "ItemList":
            elements = []
            for i, o in enumerate(offerte_filtered, 1):
                offer_node = _build_offer_node(o, axis, master, build_date)
                elements.append({"@type": "ListItem", "position": i, "item": offer_node})
            node["itemListElement"] = elements
            node["numberOfItems"] = len(elements)
            node["itemListOrder"] = "https://schema.org/ItemListOrderAscending"
        elif ntype == "AggregateOffer":
            prices = []
            for o in offerte_filtered:
                f1 = _f(o.get("F1"))
                if f1 is not None:
                    prices.append(f1)
            if prices and is_commodity:
                node["lowPrice"] = f"{min(prices):.4f}"
                node["highPrice"] = f"{max(prices):.4f}"
            elif not is_commodity:
                node.pop("lowPrice", None)
                node.pop("highPrice", None)
            node["offerCount"] = str(len(offerte_filtered))
            node["availability"] = "https://schema.org/InStock"
            node["validFrom"] = build_date
            node["areaServed"] = {"@type": "Country", "name": "Italia"}
            node["itemOffered"] = {"@id": f"{master['sito_web']}#service-{axis if is_commodity else 'luce'}"}
            if is_commodity:
                node["priceSpecification"] = {
                    "@type": "UnitPriceSpecification",
                    "priceCurrency": "EUR",
                    "unitCode": PRICE_UNIT_CODE.get(axis, "KWH"),
                    "minPrice": f"{min(prices):.4f}" if prices else "0",
                    "maxPrice": f"{max(prices):.4f}" if prices else "0",
                }
            else:
                node.pop("priceSpecification", None)
        elif ntype == "Service":
            node["name"] = f"Fornitura {axis if is_commodity else 'energia'} {master['nome_brand']}"
            node["areaServed"] = {"@type": "Country", "name": "Italia"}
            node.setdefault("description", metadata["meta_description"])
            node["category"] = "Energia elettrica" if axis == "luce" else ("Gas naturale" if axis == "gas" else "Energia elettrica e gas")
            node["brand"] = {"@id": f"{master['sito_web']}#org"}
        elif ntype == "FAQPage":
            faq_items = []
            for f in metadata.get("faq", []):
                faq_items.append({
                    "@type": "Question",
                    "name": f.get("domanda"),
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f.get("risposta_html", "").replace("<p>", "").replace("</p>", "").strip(),
                    },
                })
            node["mainEntity"] = faq_items
        elif ntype == "BreadcrumbList":
            crumbs = [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.papernest.it/"},
                {"@type": "ListItem", "position": 2, "name": "Luce e gas", "item": "https://www.papernest.it/luce-gas/"},
                {"@type": "ListItem", "position": 3, "name": "Fornitori energia", "item": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"},
                {"@type": "ListItem", "position": 4, "name": master["nome_brand"], "item": f"https://www.papernest.it{master['url_papernest_brand_hub']}"},
                {"@type": "ListItem", "position": 5, "name": h1, "item": base_url},
            ]
            node["itemListElement"] = crumbs
    return schema


def inject_into_html(html, schema_obj):
    schema_compact = json.dumps(schema_obj, ensure_ascii=False, separators=(",", ":"))
    block = f'<script type="application/ld+json">{schema_compact}</script>'
    return html.rstrip() + "\n" + block + "\n"


def main():
    ap = argparse.ArgumentParser(description="B5 schema_inject — populate + inject JSON-LD")
    ap.add_argument("--build-dir", required=True, help="Path a2a/builds/luce/")
    ap.add_argument("--schema-variant", required=True, choices=["A", "B"])
    ap.add_argument("--schemas-dir", required=True, help="Path a2a/schemas/")
    ap.add_argument("--axis", required=True)
    ap.add_argument("--offerte", required=True)
    ap.add_argument("--master", required=True)
    ap.add_argument("--fornitore", required=True)
    args = ap.parse_args()

    build = Path(args.build_dir)
    metadata_path = build / "metadata.json"
    testo_path = build / "codice_testo.html"
    metadata = json.loads(metadata_path.read_text())
    schema_path = Path(args.schemas_dir) / f"{args.axis}_option_{args.schema_variant}.json"
    schema = json.loads(schema_path.read_text())
    offerte_data = json.loads(Path(args.offerte).read_text())
    master = json.loads(Path(args.master).read_text())[args.fornitore]

    offerte_filtered = [
        o for o in offerte_data.get("offerte", [])
        if "PLACET" not in (o.get("categoria") or "").upper()
        and (not o.get("tipo_cliente") or o.get("tipo_cliente") == "domestico")
        and (o.get("F1") or "—") not in ("—", "", None)
        and (
            (args.axis in ("luce", "gas") and (o.get("commodity") or "").lower() == args.axis)
            or (args.axis == "prezzo-fisso" and (o.get("tipo") or "").lower() == "fisso")
            or (args.axis == "prezzo-variabile" and (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"})
        )
    ]
    populated = populate_schema(schema, metadata, offerte_filtered, master, metadata.get("italy_mese_anno", "—"), args.axis)

    testo = testo_path.read_text()
    testo_with_schema = inject_into_html(testo, populated)
    testo_path.write_text(testo_with_schema)

    metadata["schema_jsonld"] = populated
    metadata["schema_variant_picked"] = args.schema_variant
    metadata["schema_jsonld_path"] = "schema_full.json"
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False))

    print(f"Schema variant {args.schema_variant} injected into {testo_path}")
    print(f"  - @graph nodes: {len(populated.get('@graph', []))}")
    print(f"  - Offer items in ItemList: {sum(1 for n in populated['@graph'] if n.get('@type')=='ItemList' and 'itemListElement' in n for _ in n.get('itemListElement',[]))}")


if __name__ == "__main__":
    main()
