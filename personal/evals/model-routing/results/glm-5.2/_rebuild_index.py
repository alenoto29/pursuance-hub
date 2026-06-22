"""Rebuild results/index.json over the curated set = models in the current
canonical index + the 11 glm-5.2 runs. Does NOT touch the glm json scores
(unlike _apply_judge). Run after editing glm scores (e.g. _merge_gpt)."""
import json, shutil, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
GLM  = BASE / "results" / "glm-5.2"
RAW  = BASE / "results" / "raw"
IDX  = BASE / "results" / "index.json"
TMP  = BASE / "results" / ".build_tmp"
HARN = BASE / "harness"
CASES = ["code-review-bughunt","comparison-tool-build","costanti-arera-extract",
         "html-surgical-edit","internal-linking-pick","outreach-topic-plan",
         "report-analysis-guard","scheda-offerta-copy","seo-page-audit",
         "skill-routing","xy-comparison-copy"]

PC   = BASE / "results" / "page-checker"
idx = json.loads(IDX.read_text())
# canonical = original routing models (exclude glm-5.2 + the page-checker family,
# both re-added fresh below) so a rebuild is idempotent.
canonical = {f"{r['date']}_{r['case']}_{r['model']}.json"
             for r in idx["runs"]
             if r["model"] != "glm-5.2" and r.get("family") != "page-checker"}
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
for fn in sorted(canonical):
    src = RAW / fn
    if src.exists(): shutil.copy2(src, TMP / fn)
for case in CASES:
    shutil.copy2(GLM / f"2026-06-22_{case}_glm-5.2.json", TMP / f"2026-06-22_{case}_glm-5.2.json")
n_pc = 0
if PC.exists():
    for f in sorted(PC.glob("*.json")):
        shutil.copy2(f, TMP / f.name); n_pc += 1
print(f"Build set: {len(list(TMP.glob('*.json')))} files (incl {n_pc} page-checker)")
r = subprocess.run([sys.executable, str(HARN / "build_dashboard_data.py"),
                    "--raw-dir", str(TMP), "--out", str(IDX), "--date", "2026-06-22"],
                   capture_output=True, text=True)
print(r.stdout); print(r.stderr, file=sys.stderr)
shutil.rmtree(TMP)
sys.exit(r.returncode)
