"""Streaming Stage-A runner for the engie/voltura page-checker eval.

Reuses page-checker/split-audit/run_stage_a.py's build_prompt / extract / split_output,
but calls the ollama HTTP API with stream=True so the connection keeps receiving
tokens and never hits the cloud gateway's ~60s idle cutoff (which 502'd the
non-streaming calls). Writes the same per-model artifacts as run_stage_a.

Usage:
  python3 _run_ollama_stream.py --model glm-5.1:cloud [--refs min|all]
"""
import argparse, json, pathlib, sys, time, urllib.request

HUB = pathlib.Path(__file__).resolve().parents[5]
SA  = HUB / "page-checker" / "split-audit"
sys.path.insert(0, str(SA))
from run_stage_a import build_prompt, split_output, REF_FILES  # noqa
from extract_page import extract  # noqa

OLLAMA_API = "http://localhost:11434/api/generate"
HTML = HUB / "page-checker" / "scratch" / "engie-voltura_2026-06-22.raw.html"
URL  = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/"
OUTDIR = SA / "out-engie-voltura-2026-06-22"

def stream_generate(model, prompt):
    body = json.dumps({"model": model, "prompt": prompt, "stream": True}).encode()
    req = urllib.request.Request(OLLAMA_API, data=body, headers={"Content-Type": "application/json"})
    chunks, meta = [], {}
    with urllib.request.urlopen(req, timeout=1800) as resp:
        for line in resp:                       # one JSON object per line
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("response"):
                chunks.append(obj["response"])
            if obj.get("done"):
                meta = {"prompt_eval_count": obj.get("prompt_eval_count"),
                        "eval_count": obj.get("eval_count"),
                        "total_duration_ns": obj.get("total_duration")}
    return "".join(chunks), meta

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--refs", choices=["all", "min"], default="min")
    args = ap.parse_args()
    slug = args.model.replace(":", "-").replace("/", "-")
    out = OUTDIR / slug
    out.mkdir(parents=True, exist_ok=True)

    ex = extract(str(HTML), URL)
    prompt = build_prompt(ex, args.refs)
    (out / "prompt.txt").write_text(prompt, encoding="utf-8")
    t0 = time.time()
    print(f"[{slug}] prompt ~{len(prompt)//4} tok, streaming…", flush=True)
    raw, meta = stream_generate(args.model, prompt)
    dt = round(time.time() - t0, 1)
    (out / "raw.md").write_text(raw, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    findings, claims, claims_raw = split_output(raw)
    (out / "findings_A.md").write_text(findings + "\n", encoding="utf-8")
    if claims is not None:
        (out / "claims.json").write_text(json.dumps(claims, ensure_ascii=False, indent=2), encoding="utf-8")
        nc = len(claims)
    else:
        (out / "claims.raw.txt").write_text(claims_raw, encoding="utf-8")
        nc = "RAW"
    print(f"[{slug}] OK {dt}s — findings {len(findings)}c, claims {nc}, "
          f"in {meta.get('prompt_eval_count')} / out {meta.get('eval_count')} tok")

if __name__ == "__main__":
    main()
