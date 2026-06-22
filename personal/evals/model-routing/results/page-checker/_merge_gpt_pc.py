"""Merge GPT page-checker judge scores into the panel, then rebuild index.json.
Input: results/page-checker/gpt_pc_scores.json  (JSON keyed by model id:
{quality, breakdown, critical_failures, notes}). Panel = mean(opus, gpt),
divergence=|opus-gpt|, breakdown per-criterion mean, critical_failures union."""
import json, subprocess, sys
from pathlib import Path

PCDIR = Path(__file__).resolve().parent
GLM   = PCDIR.parent / "glm-5.2"
GPTF  = PCDIR / "gpt_pc_scores.json"
DATE, CASE = "2026-06-22", "page-checker-engie-voltura"

if not GPTF.exists():
    sys.exit(f"Missing {GPTF} — paste GPT's JSON (keyed by model id) there first.")
gpt = json.loads(GPTF.read_text())

def merge_bd(o, g):
    if not isinstance(o, dict): return g
    if not isinstance(g, dict): return o
    return {k: (round((v + g[k]) / 2) if isinstance(g.get(k), (int, float)) else v)
            for k, v in o.items()}

rows = []
for mid, gs in gpt.items():
    p = PCDIR / f"{DATE}_{CASE}_{mid}.json"
    if not p.exists():
        print(f"  WARN no stub for '{mid}'", file=sys.stderr); continue
    d = json.loads(p.read_text())
    oq = d["judge_scores"]["opus-4-8"]; gq = gs["quality"]
    panel = round((oq + gq) / 2)
    cf = sorted(set(d.get("critical_failures") or []) | set(gs.get("critical_failures") or []))
    d.update({
        "quality": panel,
        "quality_breakdown": merge_bd(d.get("quality_breakdown"), gs.get("breakdown")),
        "critical_failures": cf,
        "judge_models": ["opus-4-8", "gpt-5-5"],
        "judge_scores": {"opus-4-8": oq, "gpt-5-5": gq},
        "judge_divergence": abs(oq - gq),
        "judge_notes": f"Opus: {str(d.get('judge_notes','')).split(' | GPT:')[0]} | GPT: {gs.get('notes','')}",
    })
    p.write_text(json.dumps(d, indent=2))
    rows.append((mid, oq, gq, panel, abs(oq - gq)))

print(f"{'model':18} opus gpt panel div")
for mid, o, g, pn, dv in sorted(rows, key=lambda r: -r[3]):
    print(f"{mid:18} {o:4} {g:3} {pn:5} {dv:3}{'  <-- >15' if dv>15 else ''}")

r = subprocess.run([sys.executable, str(GLM / "_rebuild_index.py")], capture_output=True, text=True)
print(r.stdout); print(r.stderr, file=sys.stderr)
sys.exit(r.returncode)
