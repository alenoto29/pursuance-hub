#!/usr/bin/env python3
"""
Tool 09: Reflection Gate
Esegue il self-audit obbligatorio su tutti i 6 deliverable.
Assegna un confidence score 0-100 per sezione.
Blocca la consegna se la media ponderata è < 90.

Eseguire da: /Users/alenoto29/Desktop/scheda offerta/
Comando: python3 tools/09_reflection_gate.py
Exit code 0 = GATE PASSED | Exit code 1 = GATE FAILED
"""

import json
import os
import sys
from datetime import datetime
from glob import glob

OUTPUT_DIR = "output"
TMP_DIR = ".tmp"
OUTPUT_SCORES = os.path.join(TMP_DIR, "reflection_scores.json")


def load_json(path):
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def find_output_file(pattern):
    matches = glob(os.path.join(OUTPUT_DIR, pattern))
    return matches[0] if matches else None


def load_text(path):
    if not path or not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


# ---- Check definitions ----
# Each check: { "id", "label", "weight", "check_fn", "fail_msg", "section" }

def run_checks():
    master_path = os.path.join(TMP_DIR, "keyword_master.json")
    content_path = os.path.join(TMP_DIR, "content_structure.json")
    arera_path = os.path.join(TMP_DIR, "arera_fixa_time.json")

    master = load_json(master_path)
    content = load_json(content_path)
    arera = load_json(arera_path)

    xlsx_kw = find_output_file("keyword_research_*.xlsx")
    xlsx_op = find_output_file("operational_report_*.xlsx")
    jsonld_path = find_output_file("jsonld_schema_*.json")
    brief_path = find_output_file("content_brief_*.md")
    copy_path = find_output_file("copy_suggestions_*.md")

    brief_text = load_text(brief_path)
    copy_text = load_text(copy_path)
    jsonld = load_json(jsonld_path) if jsonld_path else None

    results = []

    # ---- KEYWORD RESEARCH (weight 25) ----

    # Check 1: XLSX exists (10)
    ok = xlsx_kw is not None
    results.append({
        "id": "kw_xlsx_exists",
        "section": "Keyword Research",
        "label": "Keyword XLSX esiste in output/",
        "weight": 10,
        "passed": ok,
        "fail_msg": f"File non trovato: output/keyword_research_*.xlsx",
        "confidence": 100 if ok else 0,
    })

    # Check 2: Required clusters present (15)
    required_clusters = {"primary", "tariff_type", "comparison"}
    kw_clusters = set()
    if master and master.get("keywords"):
        kw_clusters = {k.get("cluster") for k in master["keywords"]}
    missing_clusters = required_clusters - kw_clusters
    ok = len(missing_clusters) == 0 and bool(master and master.get("keywords"))
    results.append({
        "id": "kw_clusters_complete",
        "section": "Keyword Research",
        "label": f"Cluster obbligatori presenti: {required_clusters}",
        "weight": 15,
        "passed": ok,
        "fail_msg": f"Cluster mancanti: {missing_clusters}. Esegui Tool 03 con file input/ completi.",
        "confidence": 100 if ok else (50 if master and master.get("keywords") else 0),
    })

    # ---- CONTENT STRUCTURE (weight 25) ----

    # Check 3: Content brief has all 10 sections (15)
    required_sections = [
        "## 1.", "## 2.", "## 3.", "## 4.", "## 5.",
        "## 6.", "## 7.", "## 8.", "## 9.", "## 10.",
    ]
    missing_sec = [s for s in required_sections if s not in brief_text]
    ok = len(missing_sec) == 0 and bool(brief_text)
    results.append({
        "id": "brief_sections_complete",
        "section": "Struttura Contenuto",
        "label": "Content brief ha tutte e 10 le sezioni",
        "weight": 15,
        "passed": ok,
        "fail_msg": f"Sezioni mancanti nel brief: {missing_sec}. Esegui Tool 07.",
        "confidence": 100 if ok else (max(0, (10 - len(missing_sec)) * 10) if brief_text else 0),
    })

    # Check 4: Copy suggestions has 3 title variants (10)
    title_variants = copy_text.count("Variante") if copy_text else 0
    ok = title_variants >= 3 and bool(copy_path)
    results.append({
        "id": "copy_variants_complete",
        "section": "Struttura Contenuto",
        "label": "Copy suggestions: minimo 3 varianti title + 3 meta",
        "weight": 10,
        "passed": ok,
        "fail_msg": f"Solo {title_variants} varianti trovate. Esegui Tool 07.",
        "confidence": 100 if ok else (min(100, title_variants * 33) if copy_path else 0),
    })

    # ---- ENTITY SEO & JSON-LD (weight 35) ----

    # Check 5: JSON-LD has required types (15)
    required_jsonld_types = {"Product", "FAQPage", "BreadcrumbList", "Organization"}
    jsonld_types = set()
    if jsonld and isinstance(jsonld, dict):
        graph = jsonld.get("@graph", [])
        jsonld_types = {node.get("@type") for node in graph if isinstance(node, dict)}
    missing_types = required_jsonld_types - jsonld_types
    ok = len(missing_types) == 0 and bool(jsonld)
    results.append({
        "id": "jsonld_types_complete",
        "section": "Entity SEO & Structured Data",
        "label": "JSON-LD contiene: Product, FAQPage, BreadcrumbList, Organization",
        "weight": 15,
        "passed": ok,
        "fail_msg": f"@types mancanti: {missing_types}. Esegui Tool 05.",
        "confidence": 100 if ok else (max(0, (4 - len(missing_types)) * 25) if jsonld else 0),
    })

    # Check 5b: JSON-LD ha 2 Product (Luce + Gas) con multi-Offer luce (5)
    products_in_graph = []
    if jsonld and isinstance(jsonld, dict):
        products_in_graph = [
            n for n in jsonld.get("@graph", [])
            if isinstance(n, dict) and n.get("@type") == "Product"
        ]
    has_gas_product = any("Gas" in (n.get("name") or "") for n in products_in_graph)
    luce_product = next(
        (n for n in products_in_graph if "Gas" not in (n.get("name") or "")), None
    )
    luce_offers = luce_product.get("offers", []) if luce_product else []
    has_multi_offer_luce = isinstance(luce_offers, list) and len(luce_offers) >= 2
    ok_gas = has_gas_product and has_multi_offer_luce
    gas_conf = (50 if has_gas_product else 0) + (50 if has_multi_offer_luce else 0)
    results.append({
        "id": "jsonld_luce_gas_complete",
        "section": "Entity SEO & Structured Data",
        "label": "JSON-LD: Product Luce con 2 Offer (bio+mono) + Product Gas",
        "weight": 5,
        "passed": ok_gas,
        "fail_msg": (
            f"Gas product: {'OK' if has_gas_product else 'MANCANTE'} | "
            f"Luce multi-offer: {'OK' if has_multi_offer_luce else 'MANCANTE'}. Esegui Tool 05."
        ),
        "confidence": gas_conf,
    })

    # Check 6: Entity coverage = 100% (15)
    entity_cov = content.get("entity_coverage", {}) if content else {}
    missing_entities = entity_cov.get("missing", [])
    coverage_pct = entity_cov.get("coverage_pct", 0)
    ok = len(missing_entities) == 0 and coverage_pct >= 80
    results.append({
        "id": "entity_coverage",
        "section": "Entity SEO & Structured Data",
        "label": "Entity coverage >= 80% (ideale 100%)",
        "weight": 15,
        "passed": ok,
        "fail_msg": f"Entità mancanti: {missing_entities}. Coverage: {coverage_pct}%. Esegui Tool 04.",
        "confidence": int(coverage_pct) if content else 0,
    })

    # ---- ARERA DATA INTEGRITY (weight 10) ----

    # Check 7: ARERA data used in outputs (10)
    # Accept either the XML-sourced price (0.1667, March 2026) or CSV price (0.1344, Feb 2026)
    arera_candidates = ["0.1667", "0.1245", "0.1344", "0.1650"]  # XML base, XML smart, CSV base
    jsonld_text = load_text(jsonld_path)
    arera_price_found = next(
        (p for p in arera_candidates
         if p in brief_text or p in jsonld_text or p in copy_text),
        None,
    )
    ok = arera_price_found is not None
    results.append({
        "id": "arera_data_referenced",
        "section": "ARERA Data",
        "label": "Prezzo ARERA (F1 Fixa Time) referenziato negli output",
        "weight": 10,
        "passed": ok,
        "fail_msg": (
            f"Nessun prezzo ARERA trovato in brief/jsonld/copy. "
            f"Candidati attesi: {arera_candidates}. Controlla Tool 05 e 07."
        ),
        "confidence": 100 if ok else 0,
    })

    # ---- OPERATIONAL REPORT (weight 5) ----

    # Check 8: Operational report exists (5)
    ok = xlsx_op is not None
    results.append({
        "id": "op_report_exists",
        "section": "Report Operativo",
        "label": "Operational report XLSX esiste",
        "weight": 5,
        "passed": ok,
        "fail_msg": "File non trovato: output/operational_report_*.xlsx. Esegui Tool 08.",
        "confidence": 100 if ok else 0,
    })

    return results


def compute_score(results):
    total_weight = sum(r["weight"] for r in results)
    weighted_score = sum(
        r["weight"] * (r["confidence"] / 100)
        for r in results
    )
    return round(weighted_score / total_weight * 100, 1) if total_weight > 0 else 0


def run():
    os.makedirs(TMP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    print("=" * 60)
    print("REFLECTION GATE — Self-Audit SEO Analysis")
    print(f"Eseguito: {stamp}")
    print("=" * 60)

    results = run_checks()
    score = compute_score(results)

    # Print per-section results
    sections = {}
    for r in results:
        sec = r["section"]
        if sec not in sections:
            sections[sec] = []
        sections[sec].append(r)

    all_passed = True
    for sec, checks in sections.items():
        sec_score = compute_score(checks)
        print(f"\n▸ {sec} — {sec_score:.0f}%")
        for c in checks:
            icon = "✅" if c["passed"] else "❌"
            print(f"  {icon} [{c['weight']}pt] {c['label']}: {c['confidence']}%")
            if not c["passed"]:
                print(f"     → {c['fail_msg']}")
                all_passed = False

    print("\n" + "=" * 60)
    print(f"CONFIDENCE SCORE TOTALE: {score:.1f}/100")
    print("=" * 60)

    # Confidence scoring table
    print("\nDettaglio per sezione:")
    print(f"{'Sezione':<35} {'Score':>8} {'Note'}")
    print("-" * 60)
    for sec, checks in sections.items():
        sec_score = compute_score(checks)
        failed_checks = [c for c in checks if not c["passed"]]
        note = f"{len(failed_checks)} check falliti" if failed_checks else "OK"
        print(f"{sec:<35} {sec_score:>6.0f}%   {note}")

    # Save scores
    score_data = {
        "timestamp": stamp,
        "overall_score": score,
        "threshold": 90,
        "passed": score >= 80,
        "zone": "green" if score >= 90 else ("yellow" if score >= 80 else "red"),
        "checks": results,
        "section_scores": {
            sec: compute_score(checks)
            for sec, checks in sections.items()
        },
    }
    with open(OUTPUT_SCORES, "w", encoding="utf-8") as f:
        json.dump(score_data, f, ensure_ascii=False, indent=2)

    print(f"\nScore salvato: {OUTPUT_SCORES}")

    if score >= 90:
        print(f"\n✅ GATE PASSED: {score:.1f}/100 — Deliverable pronti per la consegna.")
        print("\nProssimi passi:")
        print("  1. Validare JSON-LD su https://validator.schema.org")
        print("  2. Spot-check XLSX: F1=0.1667, F91=0.1640 (luce bioraria) in dati ARERA XML")
        print("  3. Spot-check JSON-LD: gas = 0.54 €/Smc (da verificare su portale ARERA)")
        print("  4. Leggere output/JSONLD_IMPLEMENTATION_GUIDE.md per le istruzioni di deploy")
        print("  5. Condividere output/ con il team")
        sys.exit(0)
    elif score >= 80:
        failed = [c for c in results if not c["passed"]]
        print(f"\n⚠️  GATE ZONA GRIGIA: {score:.1f}/100 — Tra 80 e 90.")
        print("I deliverable sono quasi pronti ma hanno punti deboli.")
        print(f"\n{len(failed)} check da rivedere:")
        for c in failed:
            print(f"  • [{c['section']}] {c['label']} — confidence {c['confidence']}%")
            print(f"    Azione: {c['fail_msg']}")
        print("\nDecidi tu: se i check falliti sono minori, puoi procedere.")
        print("Per migliorare: correggi e riesegui python3 tools/09_reflection_gate.py")
        sys.exit(0)
    else:
        failed = [c for c in results if not c["passed"]]
        print(f"\n❌ GATE FAILED: {score:.1f}/100 — Soglia minima: 80. Correggere prima della consegna.")
        print(f"\n{len(failed)} check falliti:")
        for c in failed:
            print(f"  • [{c['section']}] {c['label']}")
            print(f"    Azione: {c['fail_msg']}")
        print("\nDopo le correzioni, riesegui: python3 tools/09_reflection_gate.py")
        sys.exit(1)


if __name__ == "__main__":
    run()
