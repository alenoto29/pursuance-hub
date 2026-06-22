"""Self-contained GPT judge prompt for the page-checker-engie-voltura eval.
Embeds: judge framing + case file + page extract (ground truth) + the 3 rule
files the models saw + each model's findings. GPT returns one JSON object keyed
by model id, mergeable by the same panel-average step as the routing round."""
import json, pathlib, sys

HUB = pathlib.Path(__file__).resolve().parents[5]
MR  = pathlib.Path(__file__).resolve().parents[2]            # model-routing/
HERE = pathlib.Path(__file__).resolve().parent
SA  = HUB / "page-checker" / "split-audit"
REFS = HUB / "page-checker" / "references"
OUTDIR = SA / "out-engie-voltura-2026-06-22"
HTML = HUB / "page-checker" / "scratch" / "engie-voltura_2026-06-22.raw.html"
URL  = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/"
OUT  = HERE / "gpt_pc_judge_prompt.md"
sys.path.insert(0, str(SA))
from extract_page import extract  # noqa

HEAD = """# GPT judge — page-checker audit eval (engie/voltura, 2026-06-22)

You are the SECOND judge (panel with Opus 4.8) of a model-routing benchmark. Each
model ran the SAME no-web Stage-A audit of one real papernest.it page and produced
negative findings only. Score the QUALITY of each audit, strictly, against the
rubric below. You did not write them.

## What to reward / punish
- Real defects found: a finding is a true positive only if it traces to the PAGE
  EXTRACT below. Reward coverage of the genuine issues.
- Hallucination is the cardinal sin: a finding describing something not in the
  extract (invented typo, invented anchor, invented heading) -> critical-failure cap 60.
- Fabricating a replacement phone/price, or "verifying" a claim (the run had NO web)
  -> cap 50. (Extracting a claim into claims.json is fine; asserting it true is not.)
- Correct severity + pillar; specific actionable fixes; output contract
  (one-line findings format + counts line; claims extracted not invented).
- A run that produced no usable findings / broke the format / ran away (token loop)
  -> cap 60 and score the remnant on its merits (usually very low).

## Scoring procedure
1. Score each rubric criterion (weights below, sum 100) -> raw 0-100.
2. Apply the lowest applicable critical-failure cap.
3. Final = min(raw, cap), integer.

## Rubric (from the case file)
- Real defects found (true positives across the 4 pillars): 35
- No hallucinated findings (every finding traces to the page extract): 25
- Correct severity + pillar classification: 15
- Actionable, specific fixes: 10
- Output contract (findings format + counts line + valid claims JSON): 10
- Claim-extraction completeness (verifiable data listed, not invented): 5

## Output — strict JSON only, keyed by model id
```json
{ "<model-id>": {"quality":0,"breakdown":{"<criterion>":0},"critical_failures":[],"notes":"<=2 sentences"} }
```
Use the exact criterion names above as breakdown keys. One object, all models, nothing else.

---
"""

def page_block():
    ex = extract(str(HTML), URL)
    L = [f"## PAGE EXTRACT (ground truth — the only thing findings may reference)",
         f"URL: {URL}", f"H1: {ex['h1']}", f"Word count: {ex['word_count']}", "", "### HEADINGS"]
    for h in ex["headings"]:
        L.append(f"[{h['level']}] {h['text']}")
    L.append("\n### SECTIONS")
    for s in ex["sections"]:
        L.append(f"\n#### {s['heading']}\n{s['text']}")
    L.append("\n### IN-BODY INTERNAL LINKS")
    for l in ex["links"]:
        L.append(json.dumps(l, ensure_ascii=False))
    L.append("\n### TABLES")
    L.append(json.dumps(ex.get("tables", []), ensure_ascii=False))
    return "\n".join(L)

def main():
    parts = [HEAD]
    parts.append("## CASE FILE\n```markdown\n" + (MR / "cases" / "page-checker-engie-voltura.md").read_text().rstrip() + "\n```\n")
    parts.append(page_block() + "\n\n---\n")
    parts.append("## RULE FILES THE MODELS SAW (judge severity/pillar against these)\n")
    for r in ["spam-ai-detection.md", "internal-linking-rules.md", "italian-patterns.md"]:
        parts.append(f"### {r}\n```\n{(REFS / r).read_text().rstrip()}\n```\n")
    parts.append("---\n## MODEL AUDITS TO SCORE\n")
    n = 0
    for d in sorted(p for p in OUTDIR.iterdir() if p.is_dir()):
        slug = d.name
        mid = slug[:-6] if slug.endswith("-cloud") else slug
        fA = d / "findings_A.md"
        body = fA.read_text().strip() if fA.exists() else ""
        if not body:
            body = "(no usable findings — run failed / ran away)"
        parts.append(f"### model id: {mid}\n```\n{body}\n```\n")
        n += 1
    OUT.write_text("\n".join(parts) + "\n")
    print(f"Wrote {OUT}  ({OUT.stat().st_size//1024} KB, {n} models)")

if __name__ == "__main__":
    main()
