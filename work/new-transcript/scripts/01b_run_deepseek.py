"""Run DeepSeek V4 Flash cleaning loop via Ollama subprocess.

Sostituisce il bash loop (che falliva su transcript multiline via awk).
Stessa logica: prompt fisso, temperature 0, guardrails post-call, atomic write, resumable.

Uso:
    python3 scripts/01b_run_deepseek.py                  # full
    python3 scripts/01b_run_deepseek.py --sample-only 5  # test su 5
    python3 scripts/01b_run_deepseek.py --workers 4      # parallel (default 1)
"""
from __future__ import annotations
import argparse
import concurrent.futures
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text, log_error

PROJECT_ROOT = Path(__file__).parent.parent
PROMPT_FILE = Path(__file__).parent / "prompts" / "cleaning_prompt.txt"
MODEL = "deepseek-v4-flash:cloud"
LENGTH_MIN_RATIO = 0.5
LENGTH_MAX_RATIO = 2.0
END_TOKEN = "[END]"
MIN_LEN_FOR_RATIO_CHECK = 50  # transcript corti skippano ratio check


def build_prompt(template: str, transcript: str) -> str:
    """Replace `{TRANSCRIPT}` placeholder. Python str.replace = newline-safe."""
    return template.replace("{TRANSCRIPT}", transcript)


def call_deepseek(prompt: str, timeout: int = 180) -> tuple[str | None, str | None]:
    """Chiama Ollama via Python client (temperature controllabile via options dict).

    Ritorna (output, error_class). output=None se errore.
    """
    import ollama
    # num_predict: ~2x prompt chars in tokens (4 chars/token), capped at 32768
    num_predict = min(32768, max(4096, len(prompt) // 2))
    try:
        resp = ollama.generate(
            model=MODEL,
            prompt=prompt,
            options={"temperature": 0, "num_predict": num_predict},
            think=False,  # critico: DeepSeek V4 Flash e thinking model. Senza, brucia budget in thinking e response resta vuoto.
            stream=False,
        )
    except ollama.ResponseError as e:
        return None, f"ollama_response_{e.status_code}"
    except Exception as e:
        return None, f"client_{type(e).__name__}"

    out = (resp.response or "").strip() if hasattr(resp, "response") else ""
    if not out:
        # fallback se resp è dict
        try:
            out = resp.get("response", "").strip() if isinstance(resp, dict) else ""
        except Exception:
            out = ""

    if not out:
        return None, "empty_output"

    return out, None


def validate_output(output: str, transcript: str) -> tuple[bool, str | None]:
    """Applica guardrails. Ritorna (ok, error_class_if_bad)."""
    # Check 1: [END] sentinel
    if END_TOKEN not in output[-100:]:
        return False, "missing_end_token"

    # Check 2: length ratio (skip per transcript molto corti)
    cleaned = output.replace(END_TOKEN, "").strip()
    if len(transcript) >= MIN_LEN_FOR_RATIO_CHECK:
        ratio = len(cleaned) / len(transcript) if transcript else 1.0
        if ratio < LENGTH_MIN_RATIO or ratio > LENGTH_MAX_RATIO:
            return False, f"length_anomaly_ratio_{ratio:.2f}"

    # Check 3: cleaned non vuoto
    if not cleaned:
        return False, "empty_after_clean"

    return True, None


def process_one(row_id: str, raw_dir: Path, out_dir: Path, errors_file: Path,
                template: str, timeout: int) -> tuple[str, str]:
    """Processa singolo transcript. Ritorna (status, row_id) dove status in {ok, skip, fail}."""
    raw_path = raw_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.txt"

    if out_path.exists() and out_path.stat().st_size > 0:
        return ("skip", row_id)

    transcript = raw_path.read_text(encoding="utf-8")
    prompt = build_prompt(template, transcript)

    output, err = call_deepseek(prompt, timeout=timeout)
    if output is None:
        log_error(errors_file, "01_clean", row_id, err or "unknown", "ollama call failed")
        return ("fail", row_id)

    ok, validation_err = validate_output(output, transcript)
    if not ok:
        log_error(errors_file, "01_clean", row_id, validation_err or "validation_fail",
                  f"in={len(transcript)} out={len(output)}")
        return ("fail", row_id)

    cleaned = output.replace(END_TOKEN, "").strip()
    atomic_write_text(out_path, cleaned)
    return ("ok", row_id)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, default=PROJECT_ROOT / "data" / "00_raw_transcripts")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--errors-file", type=Path,
                        default=PROJECT_ROOT / "data" / "cleaning_errors.log")
    parser.add_argument("--prompt-file", type=Path, default=PROMPT_FILE)
    parser.add_argument("--workers", type=int, default=1,
                        help="parallel workers (1 = sequential)")
    parser.add_argument("--sample-only", type=int, default=None,
                        help="processa solo i primi N file (test mode)")
    parser.add_argument("--timeout", type=int, default=180,
                        help="timeout per chiamata ollama (sec)")
    args = parser.parse_args()

    if not args.prompt_file.exists():
        print(f"ERROR: prompt template mancante: {args.prompt_file}", file=sys.stderr)
        print("Lanciare prima `python3 scripts/01_prep_for_deepseek.py`", file=sys.stderr)
        sys.exit(1)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    template = args.prompt_file.read_text(encoding="utf-8")

    raw_files = sorted(args.raw_dir.glob("*.txt"))
    if args.sample_only:
        raw_files = raw_files[:args.sample_only]

    row_ids = [f.stem for f in raw_files]
    total = len(row_ids)
    print(f"Target: {total} transcript (workers={args.workers}, model={MODEL})")

    # Skip count upfront
    already_done = sum(1 for rid in row_ids
                       if (args.out_dir / f"{rid}.txt").exists()
                       and (args.out_dir / f"{rid}.txt").stat().st_size > 0)
    todo = total - already_done
    print(f"Already done: {already_done}. TODO: {todo}")

    stats = {"ok": 0, "skip": 0, "fail": 0}

    def report_progress():
        done = stats["ok"] + stats["skip"] + stats["fail"]
        ts = datetime.now(timezone.utc).isoformat()[:19]
        print(f"[{ts}] processed={done}/{total} ok={stats['ok']} skip={stats['skip']} fail={stats['fail']}",
              flush=True)

    if args.workers == 1:
        for i, rid in enumerate(row_ids):
            status, _ = process_one(rid, args.raw_dir, args.out_dir, args.errors_file,
                                     template, args.timeout)
            stats[status] += 1
            if (i + 1) % 10 == 0:
                report_progress()
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {
                pool.submit(process_one, rid, args.raw_dir, args.out_dir, args.errors_file,
                            template, args.timeout): rid
                for rid in row_ids
            }
            done_count = 0
            for fut in concurrent.futures.as_completed(futures):
                status, _ = fut.result()
                stats[status] += 1
                done_count += 1
                if done_count % 10 == 0:
                    report_progress()

    print()
    print("=== FINE ===")
    print(f"  ok:   {stats['ok']}")
    print(f"  skip: {stats['skip']} (gia esistenti)")
    print(f"  fail: {stats['fail']} (vedi {args.errors_file})")
    print(f"  total: {total}")
    if stats["fail"] > 0:
        print(f"\nVedi tipologia errori: cat {args.errors_file} | jq -r .error_class | sort | uniq -c")


if __name__ == "__main__":
    main()
