"""
Step 14b — Aggregate KG validation results.

Input:  work/seo/entity/data/kg_validation_sample_reviewed.csv
        work/seo/entity/data/knowledge_graph_v3.json

Output: work/seo/entity/reports/kg_validation_report_v3.md
        work/seo/entity/data/knowledge_graph_v3.json  (updated in-place: MENTION edges get `confidence` field)

Logic:
  - Read reviewed CSV (50 rows, is_true_positive 0/1)
  - Compute FP rate = count(0) / 50
  - Confidence default = 1 - FP rate
  - Apply confidence to every MENTION edge in KG (uniform default; future: per-entity)
  - Generate markdown report with stats + FP examples
"""

import csv
import json
from collections import Counter
from pathlib import Path

REVIEW_PATH = Path("work/seo/entity/data/kg_validation_sample_reviewed.csv")
KG_PATH = Path("work/seo/entity/data/knowledge_graph_v3.json")
REPORT_PATH = Path("work/seo/entity/reports/kg_validation_report_v3.md")


def main():
    with open(REVIEW_PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    n = len(rows)
    tps = [r for r in rows if r["is_true_positive"] == "1"]
    fps = [r for r in rows if r["is_true_positive"] == "0"]
    fp_rate = len(fps) / n
    confidence = round(1 - fp_rate, 3)

    # Per-entity FP analysis
    entity_counter = Counter(r["target_entity"] for r in rows)
    fp_by_entity = Counter(r["target_entity"] for r in fps)

    # Update KG in-place
    with open(KG_PATH, encoding="utf-8") as f:
        kg = json.load(f)

    updated = 0
    for edge in kg["edges"]:
        if edge.get("edge_type") == "MENTION":
            edge["confidence"] = confidence
            updated += 1

    kg.setdefault("validation", {})
    kg["validation"] = {
        "snapshot": "2026-05-26",
        "sample_size": n,
        "true_positives": len(tps),
        "false_positives": len(fps),
        "fp_rate": fp_rate,
        "confidence_default": confidence,
        "method": "manual review (Claude Opus 4.7, seed=42)",
    }

    with open(KG_PATH, "w", encoding="utf-8") as f:
        json.dump(kg, f, ensure_ascii=False, indent=2)

    # Report
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    lines.append("# KG Entity v3 — Validation Report")
    lines.append("")
    lines.append("**Snapshot**: 2026-05-26")
    lines.append("**Sample size**: 50 MENTION edges (seed=42)")
    lines.append("**Reviewer**: Claude Opus 4.7 (automatic via evidence_text + alias check)")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- True positives: **{len(tps)}**/{n}")
    lines.append(f"- False positives: **{len(fps)}**/{n}")
    lines.append(f"- FP rate: **{fp_rate:.1%}**")
    lines.append(f"- Confidence default applied to all MENTION edges: **{confidence}**")
    lines.append(f"- MENTION edges updated in `knowledge_graph_v3.json`: {updated}")
    lines.append("")
    lines.append("## False Positives Detail")
    lines.append("")
    for fp in fps:
        lines.append(f"### {fp['mention_id']} — `{fp['target_entity']}`")
        lines.append(f"- **Source**: <{fp['source_url']}>")
        lines.append(f"- **Evidence**: `{fp['evidence_text']}`")
        lines.append(f"- **Reason**: {fp['notes']}")
        lines.append("")
    lines.append("## Findings & Recommendations")
    lines.append("")
    lines.append("- **Alias overreach**: short generic aliases (es. `ASM` di 3 caratteri) generano FP cross-entity. Raccomandazione: rimuovere alias <=4 caratteri da `fornitori_aliases_overrides.yaml`, oppure aggiungere context window check (es. richiedere alfanumerici prima/dopo).")
    lines.append("- **CSS class artifacts**: estrazione matcha nomi entity dentro classi CSS (`.ppn-offer-note--enel`). Raccomandazione: in `11b_kg_entity_v3.py` filtrare regioni `<style>` e attributi `class=` prima di text-match.")
    lines.append("")
    lines.append("## Per-Entity Sample Distribution (top 10)")
    lines.append("")
    lines.append("| Entity | Sampled | FP |")
    lines.append("|---|---|---|")
    for ent, cnt in entity_counter.most_common(10):
        fp_cnt = fp_by_entity.get(ent, 0)
        lines.append(f"| `{ent}` | {cnt} | {fp_cnt} |")
    lines.append("")
    lines.append("## Caveats")
    lines.append("")
    lines.append("- Confidence applied uniformly. Future iteration: per-entity confidence (es. `arera`=0.99, `asm-energia`=0.6).")
    lines.append("- Sample 50/3305 = 1.5% coverage. CI wide; rifare validation con sample 200+ post extraction fixes.")
    lines.append("- Reviewer is LLM (Opus), not human. Bias possibile su borderline. Future: A/B vs human review subset.")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"FP rate: {fp_rate:.1%}")
    print(f"Confidence: {confidence}")
    print(f"MENTION edges updated: {updated}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
