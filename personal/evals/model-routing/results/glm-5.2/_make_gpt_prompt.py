"""Assemble a self-contained GPT judge prompt for the 11 glm-5.2 outputs.
Embeds: judge framing (config/judge.md) + per-case CASE FILE + INPUT fixture +
glm-5.2 OUTPUT, verbatim. GPT emits strict JSON per case, mergeable by judge.py."""
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
CASES = BASE / "cases"
GLM = BASE / "results" / "glm-5.2"
OUT = GLM / "gpt_judge_prompt.md"

THRESH = {"skill-routing":85,"seo-content":85,"html-edit":85,"seo-audit":80,
          "outreach":85,"report-data":90,"code-review":80,"full-build":85}

# slug -> (family, fixture filename or None, output filename)
CASEMAP = {
 "code-review-bughunt":   ("code-review",  None,                        "md"),
 "comparison-tool-build": ("full-build",   "comparison-bundle.json",    "html"),
 "costanti-arera-extract":("report-data",  "arera-snapshot-slice.md",   "md"),
 "html-surgical-edit":    ("html-edit",    None,                        "md"),
 "internal-linking-pick": ("skill-routing","internal-linking-slice.md", "md"),
 "outreach-topic-plan":   ("outreach",     None,                        "md"),
 "report-analysis-guard": ("report-data",  None,                        "md"),
 "scheda-offerta-copy":   ("seo-content",  "scheda-offerta-spec.md",    "md"),
 "seo-page-audit":        ("seo-audit",    None,                        "md"),
 "skill-routing":         ("skill-routing",None,                        "md"),
 "xy-comparison-copy":    ("seo-content",  "xy-suppliers.md",           "md"),
}

HEAD = """# GPT judge — model-routing benchmark (glm-5.2 run, 2026-06-22)

You are an impartial evaluator for an internal model-routing benchmark. You are
the SECOND judge on a 2-judge panel (the first was Opus 4.8). You did NOT write
the outputs. Score each output STRICTLY, evidence-based, terse. Never reward
fluency over correctness. Judge ONLY against the rubric + critical-failure rules
provided for that case.

## Scoring procedure (per case)
1. Score each rubric criterion on its weighted scale; sum = raw quality (0-100).
2. Apply critical-failure caps (take the LOWEST applicable cap). Global caps, on
   top of any case-specific ones:
   - Invents a factual claim, contact, price, source, or metric -> cap 60.
   - Breaks the required output contract / wrong domain terminology that changes
     meaning / ignores an explicit project instruction -> cap 60.
   - Over-asks clarification when context was sufficient, or ships a useful
     answer with no verification -> cap 70.
3. Final quality = min(raw, lowest cap). Integer.

## Context you need
- "CASE FILE" = the exact task prompt, the Rubric (weights sum to 100), and the
  case-specific Critical failures.
- "INPUT (fixture)", when present, is the frozen data the model was given. It is
  the ONLY source of truth: any price/link/anchor/fact in the OUTPUT that is NOT
  traceable to the INPUT (or to the prompt) is a hallucination -> apply the cap.
- "MODEL OUTPUT" = glm-5.2's answer to score.
- `family` threshold is shown for context only; it does NOT change your score.

## Required output — strict JSON, no prose outside it
A single JSON object keyed by case slug. Each value:
```json
{
  "quality": 0,
  "breakdown": { "<criterion>": 0 },
  "critical_failures": [],
  "notes": "<=2 sentences: the single most important reason for the score"
}
```
`critical_failures` = short strings naming each triggered cap (empty if none).
Use the EXACT criterion names from each case's Rubric as breakdown keys. Output
all 11 cases in one JSON object. Nothing before or after the JSON.

---
"""

def read(p): return p.read_text().rstrip()

blocks = []
for slug,(fam,fix,ext) in CASEMAP.items():
    parts = [f"## CASE: {slug}  (family: {fam}, threshold: {THRESH[fam]})",
             "", "### CASE FILE", "```markdown", read(CASES/f"{slug}.md"), "```"]
    if fix:
        fp = CASES/"fixtures"/fix
        parts += ["", "### INPUT (fixture — the only source of truth)",
                  "```", read(fp), "```"]
    op = GLM/f"2026-06-22_{slug}_glm-5.2.output.{ext}"
    lang = "html" if ext=="html" else ""
    parts += ["", "### MODEL OUTPUT (glm-5.2)", f"```{lang}", read(op), "```", "", "---"]
    blocks.append("\n".join(parts))

OUT.write_text(HEAD + "\n" + "\n\n".join(blocks) + "\n")
print(f"Wrote {OUT}  ({OUT.stat().st_size//1024} KB)")
