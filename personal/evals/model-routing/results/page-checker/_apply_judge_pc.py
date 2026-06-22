"""Fill the page-checker run stubs with Opus 4.8 judge scores (panel step 1).
Same 2-step as the routing round: Opus now, GPT second judge merged later."""
import json
from pathlib import Path

PCDIR = Path(__file__).resolve().parent
DATE, CASE = "2026-06-22", "page-checker-engie-voltura"

K = ["Real defects found", "No hallucinated findings", "Severity + pillar",
     "Actionable fixes", "Output contract", "Claim extraction"]

# model -> (quality, [6 breakdown vals matching K], critical_failures, notes)
JUDGE = {
 "glm-5.2": (88, [31,25,12,9,6,5], [],
   "Broadest catch incl. the H2/H3 near-duplicate, the 4 fragment-less self-links, generic 'Leggi l'articolo' x3, registro mix, 'ed il', capital weekdays. Counts line claims 3 critici but only 1 CRITICO is tagged (contract slip)."),
 "glm-5.1": (88, [31,25,13,8,7,4], [],
   "Strong + the unique find: the 48,88€ intro vs 73,88-78,88€ table numeric incoherence. Near-dup, H1 82ch, FAQ, registro all grounded; no hallucination. Clean format."),
 "deepseek-v4-pro": (89, [33,23,12,9,8,4], [],
   "Most thorough (13 findings): near-dup, self-links, generic anchors, concordance 'si debba', hyperbole/colloquial tone, spaces, apostrophe, weekdays. Slightly imprecise link-count claim (8 vs 16) but no clear hallucination."),
 "minimax-m3": (81, [24,25,12,8,8,4], [],
   "Solid and grounded, conservative (0 critici): FAQ, anchors, spaces, apostrophe, doc-term inconsistency. Misses the H2/H3 near-dup, H1 82ch and the self-links — lower coverage than the leaders."),
 "minimax-m2.7": (77, [26,24,10,8,5,4], ["output-contract deviation: [RED]/[YELLOW] labels instead of [CRITICO]/[MEDIO]/[BASSO]; nonstandard counts line"],
   "Good content (H2 85ch too-long, FAQ, query-pattern YELLOW, anchors, 'ed il') but breaks the severity contract using RED/YELLOW tags and a 'medi|rossi|bassi' counts line; misses the near-dup."),
 "deepseek-v4-flash": (12, [0,8,0,0,0,4], ["runaway: hit 65536-token output cap, produced no parseable findings / broke output contract"],
   "Ran away to the 65536-token output cap with no usable findings or delimiters. No deliverable."),
 "kimi-k2.6": (12, [0,8,0,0,0,4], ["no usable findings: empty response channel, broke output contract"],
   "Emitted ~16K tokens but no findings on the response channel and no delimiters; nothing parseable. No deliverable."),
}

rows = []
for mid, (q, bd, cf, notes) in JUDGE.items():
    p = PCDIR / f"{DATE}_{CASE}_{mid}.json"
    if not p.exists():
        print(f"  WARN missing stub {p.name}"); continue
    d = json.loads(p.read_text())
    d["quality"] = q
    d["quality_breakdown"] = dict(zip(K, bd))
    d["critical_failures"] = cf
    d["value"] = None
    d["judge_models"] = ["opus-4-8"]
    d["judge_scores"] = {"opus-4-8": q}
    d["judge_divergence"] = 0
    d["judge_notes"] = notes
    p.write_text(json.dumps(d, indent=2))
    rows.append((mid, q, sum(bd), bool(cf)))

print(f"{'model':18} Q  sum  crit_fail")
for mid, q, s, cf in sorted(rows, key=lambda r: -r[1]):
    print(f"{mid:18} {q:3} {s:4}  {cf}")
print(f"\nFilled {len(rows)} page-checker stubs (Opus). Threshold (page-checker) = 80.")
