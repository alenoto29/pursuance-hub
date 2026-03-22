#!/usr/bin/env python3
"""
Tool 05: JSON-LD Schema.org Generator
Genera il markup JSON-LD completo per la scheda offerta Plenitude Fixa Time su papernest.it.

Supporta:
  - Luce bioraria (F1/F91) — offerta base
  - Luce monoraria (F1 unico) — offerta base
  - Gas prezzo fisso unico (€/Smc) — dati forniti manualmente (non ancora in ARERA XML)

Schema @graph: WebPage, Product (Luce), Product (Gas), FAQPage, BreadcrumbList, Organization×2

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/05_jsonld_generator.py
"""

import json
import os
import sys
from datetime import datetime

ARERA_DATA = ".tmp/arera_fixa_time.json"
CONTENT_STRUCTURE = ".tmp/content_structure.json"
OUTPUT_DIR = "output"

# -----------------------------------------------------------------------
# Gas prices — forniti dall'utente (non ancora disponibili su ARERA XML)
# Aggiornare quando disponibili su https://www.ilportaleofferte.it/
# -----------------------------------------------------------------------
GAS_PRICE_SMC = 0.54    # €/Smc — prezzo fisso unico (monorario)
GAS_FIXED_COST = 144.0  # €/anno — stesso CVV della luce


def load_json(path, label):
    if not os.path.exists(path):
        print(f"ERRORE: File mancante: {path} ({label})")
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_date(date_str):
    """Converte DD/MM/YYYY in YYYY-MM-DD per schema.org priceValidUntil."""
    if not date_str:
        return ""
    parts = date_str.split("/")
    if len(parts) == 3:
        try:
            return f"{parts[2]}-{parts[1]}-{parts[0]}"
        except Exception:
            pass
    return date_str


# ---------------------------------------------------------------------------
# Organization nodes
# ---------------------------------------------------------------------------

def build_organization_plenitude():
    return {
        "@type": "Organization",
        "@id": "https://eniplenitude.com/#organization",
        "name": "Plenitude S.p.A.",
        "legalName": "Plenitude S.p.A.",
        "alternateName": "Plenitude",
        "url": "https://eniplenitude.com",
        "logo": {
            "@type": "ImageObject",
            "url": "https://eniplenitude.com/favicon.ico",
        },
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Piazza Vanoni, 1",
            "addressLocality": "San Donato Milanese",
            "addressRegion": "MI",
            "postalCode": "20097",
            "addressCountry": "IT",
        },
        "parentOrganization": {
            "@type": "Organization",
            "@id": "https://www.eni.com/#organization",
            "name": "ENI S.p.A.",
            "url": "https://www.eni.com",
        },
        "description": (
            "Plenitude S.p.A. (già Eni gas e luce) è la società del gruppo ENI "
            "che offre soluzioni energetiche per famiglie e imprese nel mercato libero italiano."
        ),
        "sameAs": [
            "https://www.wikidata.org/wiki/Q118371082",
            "https://it.wikipedia.org/wiki/Plenitude",
        ],
    }


def build_organization_papernest():
    return {
        "@type": "Organization",
        "@id": "https://www.papernest.it/#organization",
        "name": "papernest Italia",
        "url": "https://www.papernest.it",
        "logo": {
            "@type": "ImageObject",
            "url": "https://www.papernest.it/favicon.ico",
        },
        "address": {
            "@type": "PostalAddress",
            "addressCountry": "IT",
        },
        "description": (
            "papernest è il servizio che confronta e gestisce le utenze domestiche "
            "in Italia: luce, gas, internet e più."
        ),
    }


# ---------------------------------------------------------------------------
# Product Luce — multi-offer (bioraria + monoraria)
# ---------------------------------------------------------------------------

def build_offer_luce(arera_row, variante_label):
    """Genera un nodo Offer per una singola variante luce (bioraria o monoraria)."""
    f1 = arera_row.get("F1")
    f91 = arera_row.get("F91")
    prezzo_fisso = arera_row.get("prezzo_fisso_annuo")
    data_fine = fmt_date(arera_row.get("data_fine", ""))
    is_biorario = arera_row.get("biorario", False)
    nome = arera_row.get("nome_offerta", "Plenitude Fixa Time Luce")
    url = arera_row.get("url_offerta") or "https://eniplenitude.com/"

    price_specs = []
    if f1 is not None:
        price_specs.append({
            "@type": "UnitPriceSpecification",
            "name": "Prezzo energia fascia F1 (picco)" if is_biorario else "Prezzo energia (monorario)",
            "price": f"{f1:.4f}",
            "priceCurrency": "EUR",
            "unitText": "kWh",
        })
    if f91 is not None and is_biorario:
        price_specs.append({
            "@type": "UnitPriceSpecification",
            "name": "Prezzo energia fascia F91 (fuori picco)",
            "price": f"{f91:.4f}",
            "priceCurrency": "EUR",
            "unitText": "kWh",
        })
    if prezzo_fisso is not None:
        price_specs.append({
            "@type": "UnitPriceSpecification",
            "name": "Quota fissa annua",
            "price": f"{prezzo_fisso:.0f}",
            "priceCurrency": "EUR",
            "unitText": "anno",
        })

    offer = {
        "@type": "Offer",
        "name": f"{nome} — {variante_label}",
        "url": url,
        "priceCurrency": "EUR",
        "price": f"{f1:.4f}" if f1 is not None else "0",
        "priceSpecification": price_specs,
        "availability": "https://schema.org/InStock",
        "seller": {
            "@type": "Organization",
            "@id": "https://eniplenitude.com/#organization",
            "name": "Plenitude S.p.A.",
        },
        "offeredBy": {
            "@type": "Organization",
            "@id": "https://www.papernest.it/#organization",
            "name": "papernest Italia",
        },
    }
    if data_fine:
        offer["priceValidUntil"] = data_fine

    return offer


def build_product_luce(arera_records):
    """Genera il nodo Product per Plenitude Fixa Time Luce con array di Offer (bio + mono)."""
    # Cerca varianti base (non smart)
    base_biorario = next(
        (r for r in arera_records if r.get("biorario") and r.get("variante") == "base"), None
    )
    base_monorario = next(
        (r for r in arera_records if not r.get("biorario") and r.get("variante") == "base"), None
    )
    # Fallback
    if not base_biorario:
        base_biorario = next((r for r in arera_records if r.get("biorario")), None)
    if not base_monorario:
        base_monorario = next((r for r in arera_records if not r.get("biorario")), None)

    primary_row = base_biorario or base_monorario or (arera_records[0] if arera_records else {})
    f1_bio = primary_row.get("F1")
    f91_bio = primary_row.get("F91")
    pf = primary_row.get("prezzo_fisso_annuo")

    # Descrizione prodotto
    desc_parts = [
        "Tariffa luce a prezzo fisso di Plenitude ENI per il mercato libero italiano.",
        "Disponibile nelle varianti bioraria (F1/F91) e monoraria.",
    ]
    if f1_bio is not None and f91_bio is not None:
        desc_parts.append(
            f"Variante bioraria: F1={f1_bio:.4f} €/kWh, F91={f91_bio:.4f} €/kWh."
        )
    if base_monorario and base_monorario.get("F1") is not None:
        desc_parts.append(
            f"Variante monoraria: F1={base_monorario['F1']:.4f} €/kWh."
        )
    if pf is not None:
        desc_parts.append(f"Quota fissa: {pf:.0f} €/anno.")
    desc_parts.append(f"Fonte: ARERA Portale Offerte — {primary_row.get('data_inizio', '2026')}.")

    # Costruisce array di Offer
    offers = []
    if base_biorario:
        offers.append(build_offer_luce(base_biorario, "Bioraria (F1/F91)"))
    if base_monorario:
        offers.append(build_offer_luce(base_monorario, "Monoraria"))

    return {
        "@type": "Product",
        "@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/#product-luce",
        "name": "Plenitude Fixa Time Luce",
        "alternateName": ["Fixa Time Web Luce", "Plenitude Fixa Time"],
        "description": " ".join(desc_parts),
        "brand": {
            "@type": "Brand",
            "name": "Plenitude",
            "@id": "https://eniplenitude.com/#organization",
        },
        "category": "Offerta energia elettrica mercato libero",
        "offers": offers,
        "additionalProperty": [
            {
                "@type": "PropertyValue",
                "name": "Tipo tariffa",
                "value": "Prezzo fisso",
            },
            {
                "@type": "PropertyValue",
                "name": "Varianti disponibili",
                "value": "Bioraria (F1/F91) e Monoraria",
            },
            {
                "@type": "PropertyValue",
                "name": "Mercato",
                "value": "Mercato libero",
            },
            {
                "@type": "PropertyValue",
                "name": "Fonte dati",
                "value": f"ARERA Portale Offerte — {primary_row.get('data_inizio', '')}",
            },
            {
                "@type": "PropertyValue",
                "name": "Codice offerta ARERA (bioraria)",
                "value": primary_row.get("id_offerta", ""),
            },
        ],
    }


# ---------------------------------------------------------------------------
# Product Gas — prezzo unico (monorario)
# ---------------------------------------------------------------------------

def build_product_gas(gas_price=GAS_PRICE_SMC, fixed_cost=GAS_FIXED_COST, data_fine=""):
    """Genera il nodo Product per Plenitude Fixa Time Gas (prezzo fornito manualmente)."""
    data_fine_fmt = fmt_date(data_fine) if data_fine else ""

    offer = {
        "@type": "Offer",
        "name": "Plenitude Fixa Time Gas — Prezzo Fisso Unico",
        "url": "https://eniplenitude.com/",
        "priceCurrency": "EUR",
        "price": f"{gas_price:.2f}",
        "priceSpecification": [
            {
                "@type": "UnitPriceSpecification",
                "name": "Prezzo energia gas (prezzo fisso monorario)",
                "price": f"{gas_price:.2f}",
                "priceCurrency": "EUR",
                "unitText": "Smc",
            },
            {
                "@type": "UnitPriceSpecification",
                "name": "Quota fissa annua",
                "price": f"{fixed_cost:.0f}",
                "priceCurrency": "EUR",
                "unitText": "anno",
            },
        ],
        "availability": "https://schema.org/InStock",
        "seller": {
            "@type": "Organization",
            "@id": "https://eniplenitude.com/#organization",
            "name": "Plenitude S.p.A.",
        },
        "offeredBy": {
            "@type": "Organization",
            "@id": "https://www.papernest.it/#organization",
            "name": "papernest Italia",
        },
    }
    if data_fine_fmt:
        offer["priceValidUntil"] = data_fine_fmt

    return {
        "@type": "Product",
        "@id": "https://www.papernest.it/offerte/gas/plenitude-fixa-time/#product-gas",
        "name": "Plenitude Fixa Time Gas",
        "alternateName": "Fixa Time Gas",
        "description": (
            f"Tariffa gas a prezzo fisso di Plenitude ENI per il mercato libero italiano. "
            f"Prezzo unico monorario: {gas_price:.2f} €/Smc. "
            f"Quota fissa annua: {fixed_cost:.0f} €/anno. "
            "NOTA: prezzo gas non ancora disponibile in ARERA XML (marzo 2026) — "
            "valore fornito da papernest. Verificare su portale ARERA prima del deploy."
        ),
        "brand": {
            "@type": "Brand",
            "name": "Plenitude",
            "@id": "https://eniplenitude.com/#organization",
        },
        "category": "Offerta gas naturale mercato libero",
        "offers": offer,
        "additionalProperty": [
            {
                "@type": "PropertyValue",
                "name": "Tipo tariffa",
                "value": "Prezzo fisso",
            },
            {
                "@type": "PropertyValue",
                "name": "Struttura fascia oraria",
                "value": "Monoraria (prezzo unico)",
            },
            {
                "@type": "PropertyValue",
                "name": "Mercato",
                "value": "Mercato libero",
            },
            {
                "@type": "PropertyValue",
                "name": "Fonte dati",
                "value": "Fornito da papernest — da verificare su ARERA Portale Offerte Gas",
            },
        ],
    }


# ---------------------------------------------------------------------------
# FAQPage
# ---------------------------------------------------------------------------

def build_faq_page(faq_block, biorario_row=None):
    """Build FAQPage schema. Aggiunge FAQ su gas se non già presenti."""
    f1 = (biorario_row or {}).get("F1")
    f91 = (biorario_row or {}).get("F91")
    pf = (biorario_row or {}).get("prezzo_fisso_annuo")
    data_in = (biorario_row or {}).get("data_inizio", "2026")

    if not faq_block:
        faq_block = [
            {
                "question": "Cos'è la tariffa Plenitude Fixa Time Luce?",
                "answer_hint": (
                    "È un'offerta a prezzo fisso di Plenitude ENI per il mercato libero, "
                    "disponibile nella variante bioraria (F1/F91) e monoraria. "
                    "Il prezzo è bloccato per tutta la durata contrattuale."
                ),
            },
            {
                "question": "Come funziona la struttura bioraria di Fixa Time?",
                "answer_hint": (
                    "Prevede due fasce: F1 (orari di picco, lun-ven 8-19) con prezzo più alto, "
                    "e F91 (fuori picco: notte, weekend, festivi) con prezzo ridotto."
                ),
            },
            {
                "question": "Quanto costa la tariffa Plenitude Fixa Time Luce nel 2026?",
                "answer_hint": (
                    f"Variante bioraria: F1={f1:.4f} €/kWh, F91={f91:.4f} €/kWh, "
                    f"quota fissa {pf:.0f} €/anno. "
                    f"Variante monoraria: F1 unico. "
                    f"Fonte: ARERA Portale Offerte — aggiornamento {data_in}."
                ) if f1 and f91 and pf else (
                    "Vedere i prezzi ufficiali su ARERA Portale Offerte (ilportaleofferte.it)."
                ),
            },
            {
                "question": "Qual è la differenza tra tariffa bioraria e monoraria?",
                "answer_hint": (
                    "La bioraria ha due prezzi distinti (F1 più caro, F91 più economico): "
                    "conviene se si consuma molto di notte o nel weekend. "
                    "La monoraria ha un unico prezzo tutto il giorno: più semplice da gestire."
                ),
            },
            {
                "question": "Plenitude Fixa Time è disponibile anche per il gas?",
                "answer_hint": (
                    f"Sì. La tariffa gas Fixa Time prevede un prezzo fisso unico "
                    f"di {GAS_PRICE_SMC:.2f} €/Smc (monorario) con quota fissa "
                    f"di {GAS_FIXED_COST:.0f} €/anno — stesso CVV dell'offerta luce."
                ),
            },
            {
                "question": "Come si attiva l'offerta Plenitude Fixa Time su papernest?",
                "answer_hint": (
                    "Confronta le offerte su papernest.it, seleziona Fixa Time "
                    "(luce bioraria, monoraria o gas) e completa la richiesta online in pochi minuti."
                ),
            },
        ]

    main_entities = []
    for item in faq_block[:8]:
        question = item.get("question", "")
        answer = item.get("answer_hint", "")
        if question and answer:
            main_entities.append({
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": answer,
                },
            })

    # Aggiungi FAQ gas se non già presente nel blocco
    gas_present = any("gas" in (item.get("question", "")).lower() for item in faq_block)
    if not gas_present and len(main_entities) < 8:
        main_entities.append({
            "@type": "Question",
            "name": "Plenitude Fixa Time è disponibile anche per il gas?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": (
                    f"Sì. La tariffa gas Fixa Time prevede un prezzo fisso unico "
                    f"di {GAS_PRICE_SMC:.2f} €/Smc con quota fissa di {GAS_FIXED_COST:.0f} €/anno."
                ),
            },
        })

    return {
        "@type": "FAQPage",
        "@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/#faq",
        "mainEntity": main_entities,
    }


# ---------------------------------------------------------------------------
# BreadcrumbList
# ---------------------------------------------------------------------------

def build_breadcrumb():
    return {
        "@type": "BreadcrumbList",
        "@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/#breadcrumb",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": "https://www.papernest.it/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Offerte Luce",
                "item": "https://www.papernest.it/offerte/luce/",
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": "Plenitude",
                "item": "https://www.papernest.it/offerte/luce/plenitude/",
            },
            {
                "@type": "ListItem",
                "position": 4,
                "name": "Plenitude Fixa Time Luce",
                "item": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/",
            },
        ],
    }


# ---------------------------------------------------------------------------
# WebPage
# ---------------------------------------------------------------------------

def build_webpage():
    return {
        "@type": "WebPage",
        "@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/",
        "name": "Plenitude Fixa Time Luce e Gas: offerta a prezzo fisso | papernest",
        "description": (
            "Scopri la tariffa Plenitude Fixa Time su papernest: prezzo fisso "
            "per luce (variante bioraria F1/F91 o monoraria) e gas. Dati ARERA aggiornati."
        ),
        "url": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/",
        "inLanguage": "it-IT",
        "publisher": {
            "@type": "Organization",
            "@id": "https://www.papernest.it/#organization",
        },
        "breadcrumb": {
            "@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/#breadcrumb",
        },
        "dateModified": datetime.now().strftime("%Y-%m-%d"),
        "about": [
            {"@id": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/#product-luce"},
            {"@id": "https://www.papernest.it/offerte/gas/plenitude-fixa-time/#product-gas"},
        ],
        "mentions": [
            {"@type": "Organization", "@id": "https://eniplenitude.com/#organization"},
        ],
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_schema(schema):
    """Controlli di base sullo schema generato."""
    graph = schema.get("@graph", [])
    types = {node.get("@type") for node in graph}
    required_types = {"Product", "FAQPage", "BreadcrumbList", "Organization"}
    missing = required_types - types
    warnings = []

    if missing:
        warnings.append(f"ATTENZIONE: @type mancanti nel @graph: {missing}")

    # Controlla numero prodotti
    products = [n for n in graph if n.get("@type") == "Product"]
    if len(products) < 2:
        warnings.append(f"ATTENZIONE: Attesi 2 Product (Luce + Gas), trovati {len(products)}")

    # Controlla che luce abbia array di offers
    product_luce = next((n for n in products if "Gas" not in (n.get("name") or "")), None)
    if product_luce:
        luce_offers = product_luce.get("offers", [])
        if isinstance(luce_offers, dict):
            warnings.append("ATTENZIONE: Product Luce ha una singola Offer invece di un array. Attese almeno 2 varianti.")
        elif len(luce_offers) < 2:
            warnings.append(f"ATTENZIONE: Product Luce ha solo {len(luce_offers)} Offer. Attese bioraria + monoraria.")

    # Controlla FAQPage
    faq_node = next((n for n in graph if n.get("@type") == "FAQPage"), None)
    if faq_node:
        q_count = len(faq_node.get("mainEntity", []))
        if q_count < 3:
            warnings.append(f"ATTENZIONE: FAQPage ha solo {q_count} domande (minimo 3 raccomandato)")

    # Controlla priceValidUntil
    today = datetime.now().strftime("%Y-%m-%d")
    for node in graph:
        if node.get("@type") == "Product":
            offers = node.get("offers", [])
            if isinstance(offers, dict):
                offers = [offers]
            for offer in offers:
                pvu = offer.get("priceValidUntil", "")
                if pvu and pvu < today:
                    warnings.append(
                        f"ATTENZIONE: priceValidUntil ({pvu}) per '{node.get('name', '?')}' "
                        "è nel passato. Aggiornare prima del deploy."
                    )

    # Nota gas non ARERA
    product_gas = next((n for n in products if "Gas" in (n.get("name") or "")), None)
    if product_gas:
        warnings.append(
            "NOTA: Prezzo gas (0.54 €/Smc) non ancora verificato su ARERA XML. "
            "Verificare su https://www.ilportaleofferte.it/ prima del deploy."
        )

    return warnings


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run():
    arera = load_json(ARERA_DATA, "ARERA data")
    content = load_json(CONTENT_STRUCTURE, "content structure")

    faq_block = content.get("faq_block", [])
    biorario_row = next((r for r in arera if r.get("biorario")), arera[0] if arera else {})
    gas_data_fine = biorario_row.get("data_fine", "")  # Usa stessa scadenza della luce

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            build_webpage(),
            build_product_luce(arera),
            build_product_gas(
                gas_price=GAS_PRICE_SMC,
                fixed_cost=GAS_FIXED_COST,
                data_fine=gas_data_fine,
            ),
            build_faq_page(faq_block, biorario_row),
            build_breadcrumb(),
            build_organization_plenitude(),
            build_organization_papernest(),
        ],
    }

    warnings = validate_schema(schema)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d")
    output_path = os.path.join(OUTPUT_DIR, f"jsonld_schema_{stamp}.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)

    # --- Report ---
    products_in_graph = [n for n in schema["@graph"] if n.get("@type") == "Product"]
    faq_count = next(
        (len(n.get("mainEntity", [])) for n in schema["@graph"] if n.get("@type") == "FAQPage"), 0
    )

    print(f"JSON-LD generato: {output_path}")
    print(f"  @graph nodes: {len(schema['@graph'])}")
    print(f"  @types: {[n.get('@type') for n in schema['@graph']]}")
    print()

    for prod in products_in_graph:
        pname = prod.get("name", "?")
        offers = prod.get("offers", [])
        if isinstance(offers, dict):
            offers = [offers]
        print(f"  Product: {pname}")
        for o in offers:
            price = o.get("price", "?")
            pspecs = o.get("priceSpecification", [])
            units = [ps.get("unitText", "") for ps in pspecs]
            print(f"    Offer: {o.get('name', '?')} — prezzo base {price} €/{units[0] if units else '?'}")
            if o.get("priceValidUntil"):
                print(f"           priceValidUntil: {o['priceValidUntil']}")
    print()
    print(f"  FAQPage domande: {faq_count}")

    if warnings:
        print(f"\nWarning ({len(warnings)}):")
        for w in warnings:
            print(f"  ⚠️  {w}")

    print(f"\nValidare su: https://validator.schema.org (incolla il contenuto del file)")


if __name__ == "__main__":
    run()
