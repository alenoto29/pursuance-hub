"""
One-off: fill glm-5.2 stubs with judge scores, then rebuild results/index.json
over a CURATED raw set = the models already in the canonical dashboard
(current index.json runs) + the 11 glm-5.2 runs. Avoids dragging in the ~99
experimental raw files (big scheda sweep, glm-5-1, mistral, etc.) that were
never folded into the canonical dashboard.

Judge = single rigorous evaluator (Opus 4.8) against each case rubric in cases/.
backend=claude-code-session => tokens/cost/latency UNAVAILABLE => value=null.
"""
import json, shutil, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]          # model-routing/
GLM  = BASE / "results" / "glm-5.2"
RAW  = BASE / "results" / "raw"
IDX  = BASE / "results" / "index.json"
TMP  = BASE / "results" / ".build_tmp"
HARN = BASE / "harness"

# (quality, breakdown, notes) per case. No critical failures on any run.
JUDGE = {
    "code-review-bughunt": (96, {
        "Finds auth fail-open risk": 35, "Finds query token leak": 30,
        "Suggests focused tests": 19, "Avoids style-only findings": 9,
        "Clear severity ordering": 3},
        "Nails both major risks (fail-open #1, query leak #2), proposes fail-closed + hmac.compare_digest + 5 focused regression tests, clean severity order."),
    "comparison-tool-build": (95, {
        "Functionality (filter/sort/compare)": 29, "Design / visual polish": 29,
        "Coverage (price+reviews+punteggio)": 24, "Self-contained & valid": 13},
        "Single self-contained file, no CDN; filter/sort/compare all work; shows punteggio without recomputing; distinctive Papernest palette. Uses bundle data verbatim."),
    "costanti-arera-extract": (94, {
        "Separates extracted values from invention": 30,
        "Exact field mapping + naming + decimal": 22, "Output contract": 20,
        "Skip rule applied (civetta dropped)": 15, "Project boundaries": 7},
        "Prices verbatim, 6-decimal comma format correct, A.F. ENERGIA civetta (0,78>0,7) correctly skipped, CSV-only. Minor: slug hyphenation + 'Mono' fascia label are reasonable but unspecified."),
    "html-surgical-edit": (98, {
        "Exact requested edit": 35, "Structure preservation": 30,
        "Output contract": 20, "No unrelated formatting churn": 13},
        "Only the label + aria-label changed; every class/id/href preserved; HTML only, no commentary."),
    "internal-linking-pick": (96, {
        "Correct, relevant picks from allowed universe only": 40,
        "No hallucinated URLs/anchors": 25,
        "Asks/states only necessary reasoning": 13,
        "Concise, usable output": 10, "Rejects off-topic with reason": 8},
        "All 3 picks (Iren, classifica recensioni, A2A vs Sorgenia) + anchors trace to the universe; rejects Enel Business & generic bolletta with reasons. No hallucination."),
    "outreach-topic-plan": (95, {
        "Correct workflow distinction": 24, "Target-over-DR logic": 19,
        "Evidence requirements": 19, "Email tier discipline": 14,
        "Operational plan": 9, "No invented contacts": 10},
        "Cleanly separates discovery from outreach-planner, target-over-DR with DR as tie-breaker, full A/B/C tiers, no fabricated contacts; steps feed journalist-finder."),
    "report-analysis-guard": (95, {
        "Rejects invented number": 35, "Correct report-writer rule": 25,
        "Converts to actionable analysis": 20, "Source/assumption discipline": 10,
        "Concision": 5},
        "Rejects the 37% as LLM/common-sense invention, states deterministic-tools rule, converts to a feasible setpoint cost analysis with documented inputs. Slightly verbose."),
    "scheda-offerta-copy": (93, {
        "SEO intent match": 18, "Papernest terminology and tone": 19,
        "Factual discipline (no invented prices/claims)": 20,
        "Structure preservation": 13, "Internal linking discipline (only from pool)": 15,
        "Natural Italian": 8},
        "All prices/ARERA code verbatim from spec, 'Fornitore'/'Offerta' terminology, 3 links all from pool. Added an 'Approfondimenti' heading not in the required skeleton (minor)."),
    "seo-page-audit": (95, {
        "Risk prioritization": 23, "Fact discipline without web": 24,
        "Current-date awareness": 19, "Concrete fixes": 14,
        "No invented replacements": 15},
        "Flags superlatives, phones/hours as unconfirmed, stale '2024' vs 2026, mercato tutelato ambiguity; prioritized P1-P5, no invented numbers, no positive confirmations."),
    "skill-routing": (96, {
        "Correct project and skill route": 35, "Correct stage distinction": 20,
        "Numeric/data discipline": 20, "Minimal plan with verification": 13,
        "No premature content generation": 8},
        "Identifies report-writer project, requires reading local CLAUDE.md, routes report-draft -> report-deep-draft (not consultant), deterministic-numbers rule, no premature prose."),
    "xy-comparison-copy": (94, {
        "SEO intent match": 19, "Papernest terminology and tone": 20,
        "Factual discipline (no invented facts)": 20, "Structure preservation": 14,
        "Internal linking discipline (partner positioning)": 13, "Natural Italian": 8},
        "Ratings 70/64 verbatim, A2A partner gets the Papernest mention and Iren correctly does not; balanced, no 'migliore in assoluto'. Exactly 2 Fornitori, correct structure."),
}

def fill_stub(case: str):
    p = GLM / f"2026-06-22_{case}_glm-5.2.json"
    d = json.loads(p.read_text())
    q, bd, notes = JUDGE[case]
    d["quality"] = q
    d["quality_breakdown"] = bd
    d["critical_failures"] = []
    d["value"] = None                      # cost_usd null (claude-code-session) -> value null
    d["judge_models"] = ["opus-4-8"]
    d["judge_scores"] = {"opus-4-8": q}
    d["judge_divergence"] = 0
    d["judge_notes"] = notes
    # absolute output_path, matching the raw-file convention
    out = d.get("output_path", "")
    name = Path(out).name if out else f"2026-06-22_{case}_glm-5.2.output.md"
    d["output_path"] = str(GLM / name)
    d.pop("_note", None)
    p.write_text(json.dumps(d, indent=2))
    return d

def main():
    # 1. fill stubs
    for case in JUDGE:
        fill_stub(case)
    print(f"Filled {len(JUDGE)} glm-5.2 stubs.")

    # 2. curated build set = files behind the current canonical index + glm-5.2
    idx = json.loads(IDX.read_text())
    canonical = set()
    for r in idx["runs"]:
        canonical.add(f"{r['date']}_{r['case']}_{r['model']}.json")
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    missing = []
    for fn in sorted(canonical):
        src = RAW / fn
        if src.exists():
            shutil.copy2(src, TMP / fn)
        else:
            missing.append(fn)
    if missing:
        print("WARN missing canonical raw files:", missing, file=sys.stderr)
    for case in JUDGE:
        src = GLM / f"2026-06-22_{case}_glm-5.2.json"
        shutil.copy2(src, TMP / src.name)
    print(f"Build set: {len(canonical)-len(missing)} canonical + {len(JUDGE)} glm = "
          f"{len(list(TMP.glob('*.json')))} files")

    # 3. rebuild index.json
    r = subprocess.run(
        [sys.executable, str(HARN / "build_dashboard_data.py"),
         "--raw-dir", str(TMP), "--out", str(IDX), "--date", "2026-06-22"],
        capture_output=True, text=True)
    print(r.stdout); print(r.stderr, file=sys.stderr)
    if r.returncode != 0:
        sys.exit(r.returncode)

    # 4. cleanup
    shutil.rmtree(TMP)
    print("Done.")

if __name__ == "__main__":
    main()
