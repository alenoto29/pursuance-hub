"""Build SCHEMA-2 run stubs for the page-checker-engie-voltura case from the
Stage-A ollama outputs (page-checker/split-audit/out-engie-voltura-2026-06-22/).

One run json per model: tokens from meta.json, findings counts parsed, quality
fields null (judged next, same 2-step panel as the glm-5.2 round). backend=ollama
=> cost 0 => value null. Slug '<id>-cloud' maps to roster id '<id>'."""
import json, re
from pathlib import Path

BASE  = Path(__file__).resolve().parents[1]                       # results/
PCDIR = BASE / "page-checker"
SRC   = BASE.parent.parent.parent.parent / "page-checker" / "split-audit" / "out-engie-voltura-2026-06-22"
DATE  = "2026-06-22"
CASE  = "page-checker-engie-voltura"
FAM   = "page-checker"

def counts(findings_path: Path):
    if not findings_path.exists(): return (None, None, None)
    txt = findings_path.read_text()
    # tolerate 'critici' OR 'rossi' (some models label CRITICO findings "rossi")
    m = re.search(r"(\d+)\s*(?:critici|rossi)\s*\|\s*(\d+)\s*medi\s*\|\s*(\d+)\s*bassi", txt)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (None, None, None)

def main():
    PCDIR.mkdir(parents=True, exist_ok=True)
    if not SRC.exists():
        raise SystemExit(f"missing {SRC} — run the ollama batch first")
    built = []
    for d in sorted(p for p in SRC.iterdir() if p.is_dir()):
        slug = d.name                       # glm-5.1-cloud | glm-5.2
        mid  = slug[:-6] if slug.endswith("-cloud") else slug   # -> glm-5.1 / glm-5.2
        fA   = d / "findings_A.md"
        has_meta = (d / "meta.json").exists()
        meta = json.loads((d / "meta.json").read_text()) if has_meta else {}
        # glm-5.2 ran in a glm-5.2 session (no meta) => session backend, cost null;
        # the ollama models => ollama backend, cost 0.
        if has_meta:
            backend, cost = "ollama", 0.0
        else:
            backend, cost = "claude-code-session", None
        empty = (not fA.exists()) or (not fA.read_text().strip())
        runaway = meta.get("eval_count") == 65536      # hit max output = loop/runaway
        err = None
        if empty or runaway:
            err = "runaway: hit 65536-token output cap, no parseable findings" if runaway \
                  else "no findings produced"
        cr, me, ba = counts(fA)
        dur = meta.get("total_duration_ns")
        lat = round(dur / 1e9, 1) if dur else None
        out = meta.get("eval_count")
        tps = round(out / lat, 1) if (out and lat) else None
        run = {
            "date": DATE, "case": CASE, "family": FAM, "model": mid,
            "backend": backend, "run_mode": "auto",
            "input_tokens": meta.get("prompt_eval_count"), "output_tokens": out,
            "cost_usd": cost, "latency_s": lat, "tok_per_s": tps,
            "quality": None, "quality_breakdown": None, "critical_failures": [],
            "value": None, "judge_models": None, "judge_scores": None,
            "judge_divergence": None, "judge_notes": None,
            "findings_counts": {"critici": cr, "medi": me, "bassi": ba},
            "output_path": str(fA),
            "error": err,
        }
        (PCDIR / f"{DATE}_{CASE}_{mid}.json").write_text(json.dumps(run, indent=2))
        built.append((mid, cr, me, ba, run["input_tokens"], out, lat, err))
    print(f"{'model':18} crit medi bassi  in_tok  out_tok  lat_s  err")
    for mid, cr, me, ba, it, ot, lat, err in built:
        print(f"{mid:18} {str(cr):>4} {str(me):>4} {str(ba):>5}  {str(it):>6}  {str(ot):>6}  {str(lat):>5}  {err or ''}")
    print(f"\nBuilt {len(built)} page-checker run stubs in {PCDIR}")

if __name__ == "__main__":
    main()
