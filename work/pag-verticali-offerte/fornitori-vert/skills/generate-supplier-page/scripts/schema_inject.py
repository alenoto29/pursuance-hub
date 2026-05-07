#!/usr/bin/env python3
"""B5 — schema_inject.py.

Take chosen schema variant (A or B) from `{fornitore}/schemas/{axis}_option_{V}.json`
+ FAQ from `metadata.json` + offerte from `offerte_extracted.json` →
inject populated JSON-LD `<script type="application/ld+json">` block at end of
`codice_testo.html`. Update `metadata.json` with final `schema_jsonld` content.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def populate_schema(schema, metadata, offerte_filtered, master, italy_my):
    """Fill placeholders in schema variant with real values."""
    base_url = metadata["url"]
    h1 = metadata["h1"]

    for node in schema.get("@graph", []):
        ntype = node.get("@type")
        if ntype == "WebPage":
            node["name"] = h1
            node.setdefault("description", metadata["meta_description"])
            node["datePublished"] = metadata["build_date"]
        elif ntype == "Article":
            node["headline"] = h1
            node["datePublished"] = metadata["build_date"]
            node["dateModified"] = metadata["build_date"]
            node.setdefault("author", {"@type": "Organization", "name": "papernest"})
        elif ntype == "ItemList":
            elements = []
            for i, o in enumerate(offerte_filtered, 1):
                elements.append({
                    "@type": "ListItem",
                    "position": i,
                    "item": {
                        "@type": "Offer",
                        "name": o.get("nome"),
                        "category": o.get("tipo"),
                        "areaServed": "IT",
                        "seller": {"@id": f"{master['sito_web']}#org"},
                    }
                })
            node["itemListElement"] = elements
            node["numberOfItems"] = len(elements)
        elif ntype == "AggregateOffer":
            prices = []
            for o in offerte_filtered:
                f1 = o.get("F1")
                if f1 and f1 != "—":
                    try:
                        prices.append(float(str(f1).replace(",", ".")))
                    except ValueError:
                        pass
            if prices:
                node["lowPrice"] = f"{min(prices):.4f}"
                node["highPrice"] = f"{max(prices):.4f}"
            node["offerCount"] = str(len(offerte_filtered))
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
        if (args.axis in ("luce", "gas") and (o.get("commodity") or "").lower() == args.axis)
        or (args.axis == "prezzo-fisso" and (o.get("tipo") or "").lower() == "fisso")
        or (args.axis == "prezzo-variabile" and (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"})
    ]
    populated = populate_schema(schema, metadata, offerte_filtered, master, metadata.get("italy_mese_anno", "—"))

    testo = testo_path.read_text()
    testo_with_schema = inject_into_html(testo, populated)
    testo_path.write_text(testo_with_schema)

    metadata["schema_jsonld"] = populated
    metadata["schema_variant_picked"] = args.schema_variant
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False))

    print(f"Schema variant {args.schema_variant} injected into {testo_path}")
    print(f"  - @graph nodes: {len(populated.get('@graph', []))}")
    print(f"  - Offer items in ItemList: {sum(1 for n in populated['@graph'] if n.get('@type')=='ItemList' and 'itemListElement' in n for _ in n.get('itemListElement',[]))}")


if __name__ == "__main__":
    main()
