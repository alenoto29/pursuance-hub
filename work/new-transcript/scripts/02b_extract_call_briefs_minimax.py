"""Step 02b: extract per-transcript call briefs via MiniMax M3 (Ollama cloud).

Output contract: one JSON file per cleaned transcript in data/02_call_briefs/.
The script is resumable: existing non-empty JSON files are skipped.

CLI:
  python3 scripts/02b_extract_call_briefs_minimax.py --workers 6
  python3 scripts/02b_extract_call_briefs_minimax.py --sample-only 50 --workers 2
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).parent))
from _lib import FORNITORE_DISPLAY_NAMES, atomic_write_json, log_error

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_ID = "minimax-m3:cloud"
MAX_TRANSCRIPT_CHARS = 14000

Confidence = Literal["high", "medium", "low"]


class CallBrief(BaseModel):
    primary_call_reason: str = Field(
        ..., min_length=1, description="Motivo iniziale della chiamata, in 1 frase italiana"
    )
    primary_call_reason_evidence: str = Field(
        ..., description="Citazione breve dalla parte iniziale del transcript"
    )
    conversation_stop_reason: str = Field(
        ...,
        min_length=1,
        description=(
            "Per no_convert: motivo principale per cui la conversazione non continua "
            "o non diventa contratto. Per convert: motivo della chiusura positiva."
        ),
    )
    conversation_stop_reason_evidence: str = Field(
        ..., description="Citazione breve che supporta la ragione di stop/conversione"
    )
    quick_summary: str = Field(..., min_length=1, description="Sintesi della chiamata in 2-3 frasi")
    confidence: Confidence = Field(..., description="Confidenza complessiva dell'analisi")


CallBrief.model_rebuild()


CALL_BRIEF_SCHEMA = {
    "type": "object",
    "properties": {
        "primary_call_reason": {"type": "string"},
        "primary_call_reason_evidence": {"type": "string"},
        "conversation_stop_reason": {"type": "string"},
        "conversation_stop_reason_evidence": {"type": "string"},
        "quick_summary": {"type": "string"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": [
        "primary_call_reason",
        "primary_call_reason_evidence",
        "conversation_stop_reason",
        "conversation_stop_reason_evidence",
        "quick_summary",
        "confidence",
    ],
}


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


def transcript_window(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    """Keep start and end: call reason is usually early, stop reason late."""
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...transcript truncated: middle omitted...]\n\n" + text[-half:]


def _as_short_lines(values, limit: int = 5) -> str:
    if not values:
        return "- n/d"
    if not isinstance(values, list):
        values = [values]
    lines = []
    for value in values[:limit]:
        text = str(value).strip()
        if text:
            lines.append(f"- {text}")
    return "\n".join(lines) if lines else "- n/d"


def build_call_brief_prompt(
    transcript: str, manifest_row: dict, painpoint_extraction: dict | None = None
) -> str:
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(
        manifest_row.get("fornitore", "unknown"), manifest_row.get("fornitore", "unknown")
    )
    esito = manifest_row.get("esito", "?")
    need = manifest_row.get("client_need_llm", "?")
    failure = manifest_row.get("sale_failure_reason_llm", "?")
    painpoint_extraction = painpoint_extraction or {}

    return f"""Analizza questa chiamata al numero verde {fornitore_display} e crea un brief operativo in JSON.

Metadata disponibili:
- Esito tecnico: {esito}
- Need dataset: {need}
- Sale failure reason dataset: {failure}

Hint da estrazione precedente (usa solo come aiuto, verifica sempre sul transcript):
- Topic precedente: {painpoint_extraction.get("main_topic", "n/d")}
- Domande cliente:
{_as_short_lines(painpoint_extraction.get("questions_asked"))}
- Blocker precedenti:
{_as_short_lines(painpoint_extraction.get("blockers"))}

Estrai esattamente questi campi:
1. primary_call_reason: perche il cliente/prospect chiama. Cerca soprattutto nella prima parte della chiamata. Scrivi 1 frase concreta, non una categoria generica.
2. primary_call_reason_evidence: citazione breve e testuale dal transcript, idealmente dalla parte iniziale.
3. conversation_stop_reason: se esito=no_convert, il motivo principale per cui la conversazione non continua o non diventa contratto. Se esito=convert, scrivi "Contratto concluso: ..." e spiega cosa ha permesso la chiusura.
4. conversation_stop_reason_evidence: citazione breve e testuale che supporta il campo precedente. Se non c'e una citazione chiara, scrivi "Non emerge una citazione chiara".
5. quick_summary: 2-3 frasi su cosa succede nella chiamata, senza inventare dettagli.
6. confidence: high, medium o low.

Regole:
- Lingua output: italiano.
- Non inventare. Se il transcript e confuso, dillo e usa confidence=low.
- Distingui il motivo iniziale della chiamata dal motivo di stop/no-contract.
- Rispondi SOLO con JSON valido che rispetti lo schema.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---"""


_STRING_FIELDS = (
    "primary_call_reason",
    "primary_call_reason_evidence",
    "conversation_stop_reason",
    "conversation_stop_reason_evidence",
    "quick_summary",
)


def _to_text(value) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return " ".join(_to_text(item) for item in value).strip()
    if isinstance(value, dict):
        for key in ("text", "value", "reason", "summary", "evidence", "content"):
            text = _to_text(value.get(key))
            if text:
                return text
        return json.dumps(value, ensure_ascii=False)
    if value is None:
        return ""
    return str(value).strip()


def coerce_call_brief(parsed: dict) -> dict:
    out = dict(parsed) if isinstance(parsed, dict) else {}
    for field in _STRING_FIELDS:
        text = _to_text(out.get(field))
        out[field] = text or "Non determinabile dal transcript"
    confidence = str(out.get("confidence", "")).lower().strip()
    out["confidence"] = confidence if confidence in {"high", "medium", "low"} else "low"
    return out


def call_minimax_struct(prompt: str, schema: dict, model: str) -> tuple[dict | None, str | None]:
    import ollama

    try:
        resp = ollama.generate(
            model=model,
            prompt=prompt,
            format=schema,
            options={"temperature": 0, "num_predict": 1200},
            think=False,
            stream=False,
        )
    except ollama.ResponseError as e:
        return None, f"ollama_response_{getattr(e, 'status_code', 'err')}"
    except Exception as e:
        return None, f"client_{type(e).__name__}"

    text = (resp.response or "").strip() if hasattr(resp, "response") else ""
    if not text:
        return None, "empty_output"
    if text.startswith("```"):
        first_nl = text.find("\n")
        if first_nl != -1:
            text = text[first_nl + 1 :]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
    try:
        return json.loads(text), None
    except json.JSONDecodeError:
        return None, "json_decode_error"


def extract_one(
    row: dict,
    cleaned_dir: Path,
    painpoints_dir: Path,
    out_dir: Path,
    errors_file: Path,
    model: str,
) -> tuple[str, str]:
    row_id = row["row_id"]
    cleaned_path = cleaned_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.json"

    if should_skip(out_path):
        return ("skip", row_id)
    if not cleaned_path.exists():
        log_error(errors_file, "02b_call_brief", row_id, "missing_input", f"{cleaned_path} not found")
        return ("fail", row_id)

    transcript = transcript_window(cleaned_path.read_text(encoding="utf-8"))
    painpoint_path = painpoints_dir / f"{row_id}.json"
    painpoint_extraction = None
    if painpoint_path.exists():
        try:
            painpoint_extraction = json.loads(painpoint_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            painpoint_extraction = None

    prompt = build_call_brief_prompt(transcript, row, painpoint_extraction)
    parsed, err = call_minimax_struct(prompt, CALL_BRIEF_SCHEMA, model)
    if parsed is None:
        log_error(errors_file, "02b_call_brief", row_id, err or "unknown", "ollama call failed")
        return ("fail", row_id)

    try:
        brief = CallBrief.model_validate(coerce_call_brief(parsed))
    except Exception as e:
        log_error(errors_file, "02b_call_brief", row_id, "validation_error", str(e)[:300])
        return ("fail", row_id)

    atomic_write_json(out_path, brief.model_dump())
    return ("ok", row_id)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02_call_briefs")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--model", default=MODEL_ID)
    parser.add_argument("--filter", choices=["convert", "no_convert", "all"], default="all")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--sample-only", type=int, default=None)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.filter != "all":
        manifest = [row for row in manifest if row.get("esito") == args.filter]

    cleaned_ids = {p.stem for p in args.cleaned_dir.glob("*.txt")}
    missing_cleaned = [row["row_id"] for row in manifest if row["row_id"] not in cleaned_ids]
    manifest = [row for row in manifest if row["row_id"] in cleaned_ids]
    if args.sample_only:
        manifest = manifest[: args.sample_only]

    args.out_dir.mkdir(parents=True, exist_ok=True)

    total = len(manifest)
    already_done = sum(1 for row in manifest if should_skip(args.out_dir / f"{row['row_id']}.json"))
    print(f"[call-brief] model={args.model} workers={args.workers}")
    print(f"[call-brief] cleaned eligible: {total} | skipped missing cleaned: {len(missing_cleaned)}")
    print(f"[call-brief] already done: {already_done} | TODO: {total - already_done}")

    stats = {"ok": 0, "skip": 0, "fail": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                extract_one,
                row,
                args.cleaned_dir,
                args.painpoints_dir,
                args.out_dir,
                args.errors_file,
                args.model,
            ): row
            for row in manifest
        }
        done_count = 0
        for fut in concurrent.futures.as_completed(futures):
            status, _ = fut.result()
            stats[status] += 1
            done_count += 1
            if done_count % 25 == 0:
                ts = datetime.now(timezone.utc).isoformat()[:19]
                print(
                    f"[{ts}] processed={done_count}/{total} ok={stats['ok']} "
                    f"skip={stats['skip']} fail={stats['fail']}",
                    flush=True,
                )

    print()
    print("=== FINE ===")
    print(f"  ok:   {stats['ok']}")
    print(f"  skip: {stats['skip']}")
    print(f"  fail: {stats['fail']} (vedi {args.errors_file})")
    print(f"  total eligible: {total}")


if __name__ == "__main__":
    main()
