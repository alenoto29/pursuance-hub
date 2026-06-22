"""Merge GPT-5 judge scores into the glm-5.2 panel, then rebuild index.json.

Input: results/glm-5.2/gpt_scores.json  = the JSON object GPT returned
       (keyed by case slug: {quality, breakdown, critical_failures, notes}).

Per case the Opus score already lives in the glm json (judge_scores.opus-4-8).
Panel: quality = round(mean(opus, gpt)); judge_divergence = |opus-gpt|;
breakdown = per-criterion mean where keys match else opus; critical_failures =
union; judge_notes = "Opus: ... | GPT: ...". Then re-run the curated build."""
import json, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
GLM  = BASE / "results" / "glm-5.2"
GPTF = GLM / "gpt_scores.json"

if not GPTF.exists():
    sys.exit(f"Missing {GPTF} — paste GPT's JSON there first.")

gpt = json.loads(GPTF.read_text())

def merge_breakdown(o, g):
    if not isinstance(o, dict): return g
    if not isinstance(g, dict): return o
    out = {}
    for k, ov in o.items():
        gv = g.get(k)
        out[k] = round((ov + gv) / 2) if isinstance(gv, (int, float)) else ov
    return out

rows = []
for slug, gs in gpt.items():
    p = GLM / f"2026-06-22_{slug}_glm-5.2.json"
    if not p.exists():
        print(f"  WARN no glm json for '{slug}', skipped", file=sys.stderr); continue
    d = json.loads(p.read_text())
    opus_q = d["judge_scores"]["opus-4-8"]
    gpt_q  = gs["quality"]
    panel  = round((opus_q + gpt_q) / 2)
    cf = sorted(set(d.get("critical_failures") or []) | set(gs.get("critical_failures") or []))
    d["quality"]            = panel
    d["quality_breakdown"]  = merge_breakdown(d.get("quality_breakdown"), gs.get("breakdown"))
    d["critical_failures"]  = cf
    d["judge_models"]       = ["opus-4-8", "gpt-5-5"]
    d["judge_scores"]       = {"opus-4-8": opus_q, "gpt-5-5": gpt_q}
    d["judge_divergence"]   = abs(opus_q - gpt_q)
    d["judge_notes"]        = f"Opus: {d.get('judge_notes','').split(' | GPT:')[0]} | GPT: {gs.get('notes','')}"
    p.write_text(json.dumps(d, indent=2))
    flag = "  <-- DIVERGENCE >15" if abs(opus_q - gpt_q) > 15 else ""
    rows.append((slug, opus_q, gpt_q, panel, abs(opus_q-gpt_q), flag))

print(f"{'case':24} opus  gpt  panel  div")
for slug, o, g, pn, dv, fl in sorted(rows):
    print(f"{slug:24} {o:4} {g:4} {pn:5}  {dv:3}{fl}")

# rebuild index over the curated set (does NOT re-touch scores)
r = subprocess.run([sys.executable, str(GLM / "_rebuild_index.py")],
                   capture_output=True, text=True)
print(r.stdout); print(r.stderr, file=sys.stderr)
sys.exit(r.returncode)
