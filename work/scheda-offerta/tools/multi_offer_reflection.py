#!/usr/bin/env python3
"""
Multi-offer reflection gate.

Runs the same 8-check QA audit as tools/09_reflection_gate.py but on a
per-offer folder (uses offer_config.json for entity coverage and prices to
detect). Threshold: 90/100 to pass, exit code 0.

Usage:
  python3 tools/multi_offer_reflection.py --offer "acea fix"
  python3 tools/multi_offer_reflection.py --offer "octopus 12 m"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib.offer_loader import add_offer_arg, load_offer


def count_words_md(md_path: Path) -> int:
    if not md_path.exists():
        return 0
    text = md_path.read_text(encoding="utf-8")
    text = re.sub(r"```[\s\S]*?```", " ", text)
    words = re.findall(r"\b\w+\b", text)
    return len(words)


def run_checks(config: dict, paths) -> tuple[list[dict], int]:
    checks = []
    output = paths.output_dir
    slug = config["offer_slug"]

    # 1. Keyword XLSX exists
    kw_xlsx = list(output.glob(f"keyword_research_{slug}_*.xlsx"))
    checks.append({
        "name": "Keyword research XLSX",
        "weight": 10,
        "pass": len(kw_xlsx) > 0,
        "detail": f"found {len(kw_xlsx)} file(s)",
    })

    # 2. Operational report XLSX exists
    ops_xlsx = list(output.glob(f"operational_report_{slug}_*.xlsx"))
    checks.append({
        "name": "Operational report XLSX",
        "weight": 5,
        "pass": len(ops_xlsx) > 0,
        "detail": f"found {len(ops_xlsx)} file(s)",
    })

    # 3. Content brief exists and has >= min_brief_word_count
    brief_files = list(output.glob(f"content_brief_{slug}_*.md"))
    brief_ok = False
    brief_words = 0
    if brief_files:
        brief_words = count_words_md(brief_files[0])
        brief_ok = brief_words >= config["reflection_gate"]["min_brief_word_count"]
    checks.append({
        "name": f"Content brief >= {config['reflection_gate']['min_brief_word_count']} words",
        "weight": 15,
        "pass": brief_ok,
        "detail": f"{brief_words} words" if brief_files else "file missing",
    })

    # 4. Content brief has required sections (## 1. ... ## 10. or more)
    section_ok = False
    if brief_files:
        brief_text = brief_files[0].read_text(encoding="utf-8")
        sections = re.findall(r"^##\s+\d+\.", brief_text, re.MULTILINE)
        section_ok = len(sections) >= 9  # allow 9+ (structural parity with fixa time 11-section brief)
        section_detail = f"{len(sections)} numbered sections"
    else:
        section_detail = "brief missing"
    checks.append({
        "name": "Content brief has >=9 numbered sections",
        "weight": 10,
        "pass": section_ok,
        "detail": section_detail,
    })

    # 5. Copy suggestions has 3+ variants
    copy_files = list(output.glob(f"copy_suggestions_{slug}_*.md"))
    copy_ok = False
    copy_detail = "file missing"
    if copy_files:
        copy_text = copy_files[0].read_text(encoding="utf-8")
        variants = re.findall(r"[Vv]ariante\s*\d|[Oo]pzione\s*\d|Title\s*\d|##\s*Titolo\s*\d", copy_text)
        copy_ok = len(variants) >= 3
        copy_detail = f"{len(variants)} variant markers"
    checks.append({
        "name": "Copy suggestions has 3+ variants",
        "weight": 5,
        "pass": copy_ok,
        "detail": copy_detail,
    })

    # 6. JSON-LD @graph exists with required types
    jsonld_files = list(output.glob(f"jsonld_schema_{slug}_*.json"))
    jsonld_ok = False
    jsonld_detail = "file missing"
    if jsonld_files:
        try:
            data = json.loads(jsonld_files[0].read_text(encoding="utf-8"))
            graph = data.get("@graph", [])
            types_found = {node.get("@type") for node in graph if isinstance(node, dict)}
            required = set(config["reflection_gate"]["required_jsonld_types"])
            missing = required - types_found
            jsonld_ok = (not missing) and len(graph) >= config["reflection_gate"]["min_jsonld_nodes"]
            jsonld_detail = f"{len(graph)} nodes, types: {sorted(types_found)}"
            if missing:
                jsonld_detail += f", MISSING: {sorted(missing)}"
        except json.JSONDecodeError as e:
            jsonld_detail = f"invalid JSON: {e}"
    checks.append({
        "name": "JSON-LD @graph complete",
        "weight": 15,
        "pass": jsonld_ok,
        "detail": jsonld_detail,
    })

    # 7. Entity coverage in brief >= required_entities_min_coverage
    entity_ok = False
    entity_detail = "brief missing"
    if brief_files:
        brief_text_lower = brief_files[0].read_text(encoding="utf-8").lower()
        entities = config["seo"]["entity_coverage"]
        found = [e for e in entities if e.lower() in brief_text_lower]
        coverage = len(found) / len(entities) if entities else 0
        threshold = config["reflection_gate"]["required_entities_min_coverage"]
        entity_ok = coverage >= threshold
        entity_detail = f"{len(found)}/{len(entities)} = {coverage:.0%} (threshold {threshold:.0%})"
        if not entity_ok:
            missing_e = [e for e in entities if e.lower() not in brief_text_lower]
            entity_detail += f", missing: {missing_e}"
    checks.append({
        "name": "Entity coverage",
        "weight": 20,
        "pass": entity_ok,
        "detail": entity_detail,
    })

    # 8. Prices referenced in brief + JSON-LD
    prices_ok = False
    prices_detail = ""
    if brief_files and jsonld_files:
        brief_text = brief_files[0].read_text(encoding="utf-8")
        jsonld_text = jsonld_files[0].read_text(encoding="utf-8")
        prices = config["reflection_gate"]["prices_to_detect"]
        hit_brief = sum(1 for p in prices if p in brief_text)
        hit_jsonld = sum(1 for p in prices if p in jsonld_text)
        # At least 2 prices in each
        prices_ok = hit_brief >= 2 and hit_jsonld >= 2
        prices_detail = f"brief: {hit_brief}/{len(prices)}, jsonld: {hit_jsonld}/{len(prices)}"
    else:
        prices_detail = "brief or jsonld missing"
    checks.append({
        "name": "Prices from config referenced",
        "weight": 15,
        "pass": prices_ok,
        "detail": prices_detail,
    })

    # 9. FRONTEND_DESIGN_HANDOFF.md exists in offer root
    handoff = paths.root / "FRONTEND_DESIGN_HANDOFF.md"
    checks.append({
        "name": "FRONTEND_DESIGN_HANDOFF.md exists",
        "weight": 5,
        "pass": handoff.exists(),
        "detail": "present" if handoff.exists() else f"missing at {handoff}",
    })

    total_weight = sum(c["weight"] for c in checks)
    score = sum(c["weight"] for c in checks if c["pass"])
    return checks, int(round(score * 100 / total_weight))


def main():
    parser = argparse.ArgumentParser(description="Run reflection gate for a single offer")
    add_offer_arg(parser)
    args = parser.parse_args()

    config, paths = load_offer(args.offer)
    offer_name = config["offer"]["name"]
    print(f"\n{'='*72}")
    print(f"Reflection Gate: {offer_name}")
    print(f"{'='*72}\n")

    checks, score = run_checks(config, paths)

    for c in checks:
        icon = "✓" if c["pass"] else "✗"
        print(f"  {icon} [{c['weight']:>3}pt] {c['name']:<40}  {c['detail']}")

    print(f"\n  Score: {score}/100 (threshold: 90)")
    threshold = 90
    passed = score >= threshold
    print(f"  Result: {'PASS' if passed else 'FAIL'}\n")

    # Save to .tmp
    scores_path = paths.tmp_dir / "reflection_scores.json"
    scores_path.write_text(
        json.dumps({"offer": offer_name, "score": score, "checks": checks}, indent=2),
        encoding="utf-8",
    )

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
