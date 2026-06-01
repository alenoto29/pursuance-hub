"""Step 02: extract structured painpoints per transcript via MiniMax-M2.7 (Ollama cloud).

Reuses prompt, schema, validation, output contract, chunk/truncate, resume logic
from 02_extract_painpoints.py. Only differences: model name and HTTP call path.

CLI:
  --filter convert|no_convert|all   (default: all)
  --sample-only N                    (process only N transcripts)
  --workers N                        (concurrency, default 2 — small model, limit parallel)
  --resume                           (default: skip esistenti non-empty)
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
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json, log_error, FORNITORE_DISPLAY_NAMES

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_ID = "minimax-m2.7:cloud"
MAX_TRANSCRIPT_CHARS = 20000
REQUEST_TIMEOUT_S = 300  # MiniMax is slower than DeepSeek on cloud


PainpointCategory = Literal["billing", "technical", "contract", "info", "service", "other"]


class Painpoint(BaseModel):
    text: str = Field(..., description="Descrizione pain point in italiano")
    category: PainpointCategory
    evidence_span: str = Field(..., description="Citazione testuale dal transcript pulito")


class PainpointExtraction(BaseModel):
    main_topic: str = Field(..., min_length=1, description="Topic principale chiamata, 1 frase")
    painpoints: list[Painpoint] = Field(default_factory=list)
    questions_asked: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    info_missing: list[str] = Field(default_factory=list)


PainpointExtraction.model_rebuild()


# JSON Schema per output strutturato Ollama (deriva da pydantic + minor cleanup).
# Identico a 02_extract_painpoints.py per garantire output contract equivalenza.
EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "main_topic": {"type": "string", "description": "Topic principale chiamata, 1 frase italiana"},
        "painpoints": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "category": {"type": "string",
                                 "enum": ["billing", "technical", "contract", "info", "service", "other"]},
                    "evidence_span": {"type": "string"},
                },
                "required": ["text", "category", "evidence_span"],
            },
        },
        "questions_asked": {"type": "array", "items": {"type": "string"}},
        "blockers": {"type": "array", "items": {"type": "string"}},
        "info_missing": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["main_topic", "painpoints", "questions_asked", "blockers", "info_missing"],
}


def build_extraction_prompt(transcript: str, manifest_row: dict) -> str:
    """Prompt identico a 02_extract_painpoints.py — output contract equivalence."""
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(
        manifest_row.get("fornitore", "unknown"), manifest_row.get("fornitore"))
    esito = manifest_row.get("esito", "?")
    need = manifest_row.get("client_need_llm", "?")
    failure = manifest_row.get("sale_failure_reason_llm", "?")

    return f"""Analizza questo transcript di una chiamata al numero verde {fornitore_display} ed estrai i pain point in formato JSON.

Metadata chiamata:
- Esito: {esito}  ({'CONVERTITO' if esito == 'convert' else 'NON convertito'})
- Need riconosciuto: {need}
- Sale failure reason: {failure}

Estrai:
- main_topic: 1 frase italiana che riassume il topic principale della chiamata
- painpoints: lista di pain point (anche minori). Ognuno con text + category + evidence_span (citazione TESTUALE dal transcript)
- questions_asked: domande esplicite del cliente
- blockers: cosa ha impedito conversione (se no_convert)
- info_missing: info che cliente cercava ma non ha trovato sul sito

Categorie painpoint (scegli UNA per painpoint):
- billing: fatturazione, importi, pagamenti, scadenze
- technical: guasti, malfunzionamenti, allacci, contatori
- contract: stipula/modifica/disdetta contratto, voltura, subentro
- info: richiesta info generiche (orari, tariffe, procedure)
- service: customer service (attesa, qualita operatore, risoluzione)
- other: tutto il resto

Granularita: NON filtrare per importanza. Anche pain point minori vanno catturati. Lingua output: italiano.

evidence_span DEVE essere una citazione TESTUALE diretta presente nel transcript. NON inventare.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---

Rispondi SOLO con JSON valido che rispetti lo schema. Niente testo prima o dopo."""


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


_LIST_FIELDS = ("questions_asked", "blockers", "info_missing")
_DICT_STRING_KEYS = ("text", "question", "content", "value", "message")


def _to_str(v) -> str | None:
    if isinstance(v, str):
        s = v.strip()
        return s if s else None
    if isinstance(v, dict):
        for k in _DICT_STRING_KEYS:
            if k in v and isinstance(v[k], str) and v[k].strip():
                return v[k].strip()
        # Fallback: dump dict to JSON, skip if it is empty/None
        import json as _json
        try:
            return _json.dumps(v, ensure_ascii=False)
        except Exception:
            return None
    if v is None:
        return None
    return str(v).strip() or None


def _coerce_list_fields(parsed: dict) -> dict:
    """Normalize list-shaped fields so pydantic strict validation passes.

    Cases seen in MiniMax output:
      - string scalar → wrap in [string]
      - dict like {"text": "..."} or {"question": "..."} → unwrap to string
      - mixed list of str/dict → flatten to list[str]
      - None or missing → []
    Painpoints may arrive as list[str] or list[dict]; normalize to list[dict]
    with required keys {text, category, evidence_span}, falling back to "other".
    Idempotent on already-valid input.
    """
    if not isinstance(parsed, dict):
        return parsed
    out = dict(parsed)
    for key in _LIST_FIELDS:
        v = out.get(key)
        if v is None:
            out[key] = []
            continue
        if isinstance(v, (str, dict)):
            v = [v]
        if not isinstance(v, list):
            v = [v]
        flat = []
        for item in v:
            s = _to_str(item)
            if s:
                flat.append(s)
        out[key] = flat

    # Painpoints: each must be dict with text+category+evidence_span.
    pp = out.get("painpoints", [])
    if isinstance(pp, (str, dict)):
        pp = [pp]
    fixed_pp = []
    for item in (pp or []):
        if isinstance(item, dict):
            # Ensure required keys
            text = _to_str(item.get("text")) or ""
            cat = item.get("category")
            if cat not in {"billing", "technical", "contract", "info", "service", "other"}:
                cat = "other"
            ev = _to_str(item.get("evidence_span")) or text
            if text:
                fixed_pp.append({"text": text, "category": cat, "evidence_span": ev})
        elif isinstance(item, str):
            s = _to_str(item)
            if s:
                fixed_pp.append({"text": s, "category": "other", "evidence_span": s})
    out["painpoints"] = fixed_pp
    return out


def truncate_transcript(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...truncated...]\n\n" + text[-half:]


def call_minimax_struct(prompt: str, schema: dict,
                        timeout: int = REQUEST_TIMEOUT_S) -> tuple[dict | None, str | None]:
    """Chiama MiniMax via Ollama cloud con structured JSON output.

    Ritorna (parsed_dict, error_class). error_class None se success.
    """
    import ollama
    try:
        resp = ollama.generate(
            model=MODEL_ID,
            prompt=prompt,
            format=schema,
            options={"temperature": 0, "num_predict": 4096},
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

    # MiniMax occasionally wraps JSON in markdown fences. Strip them.
    if text.startswith("```"):
        first_nl = text.find("\n")
        if first_nl != -1:
            text = text[first_nl + 1:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

    try:
        return json.loads(text), None
    except json.JSONDecodeError:
        return None, "json_decode_error"


def extract_one(row: dict, cleaned_dir: Path, out_dir: Path, errors_file: Path) -> tuple[str, str]:
    """Processa singola row. Ritorna (status, row_id) dove status in {ok, skip, fail}."""
    row_id = row["row_id"]
    cleaned_path = cleaned_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.json"

    if should_skip(out_path):
        return ("skip", row_id)

    if not cleaned_path.exists():
        log_error(errors_file, "02_extract", row_id, "missing_input",
                  f"file {cleaned_path} non trovato")
        return ("fail", row_id)

    transcript = truncate_transcript(cleaned_path.read_text(encoding="utf-8"))
    prompt = build_extraction_prompt(transcript, row)

    parsed, err = call_minimax_struct(prompt, EXTRACTION_SCHEMA)
    if parsed is None:
        log_error(errors_file, "02_extract", row_id, err or "unknown", "minimax call failed")
        return ("fail", row_id)

    # MiniMax occasionally returns list-shaped fields (blockers, info_missing,
    # questions_asked) as a single string, as dicts like {"text": "..."} /
    # {"question": "..."}, or painpoints as list[str] instead of list[dict].
    # Coerce everything to the strict schema before validation.
    parsed = _coerce_list_fields(parsed)

    try:
        extraction = PainpointExtraction.model_validate(parsed)
    except Exception as e:
        log_error(errors_file, "02_extract", row_id, "validation_error", str(e)[:300])
        return ("fail", row_id)

    atomic_write_json(out_path, extraction.model_dump())
    return ("ok", row_id)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--filter", choices=["convert", "no_convert", "all"], default="all")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--sample-only", type=int, default=None,
                        help="processa solo i primi N (utile per QA gate)")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    if args.filter != "all":
        manifest = [r for r in manifest if r["esito"] == args.filter]
    if args.sample_only:
        manifest = manifest[:args.sample_only]

    args.out_dir.mkdir(parents=True, exist_ok=True)

    total = len(manifest)
    already_done = sum(1 for r in manifest if should_skip(args.out_dir / f"{r['row_id']}.json"))
    print(f"[minimax] Processing {total} rows (filter={args.filter}, workers={args.workers}, model={MODEL_ID})")
    print(f"[minimax] Already done: {already_done}. TODO: {total - already_done}")

    stats = {"ok": 0, "skip": 0, "fail": 0}

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(extract_one, row, args.cleaned_dir, args.out_dir, args.errors_file): row
            for row in manifest
        }
        done_count = 0
        for fut in concurrent.futures.as_completed(futures):
            status, _ = fut.result()
            stats[status] += 1
            done_count += 1
            if done_count % 25 == 0:
                ts = datetime.now(timezone.utc).isoformat()[:19]
                print(f"[{ts}] processed={done_count}/{total} ok={stats['ok']} skip={stats['skip']} fail={stats['fail']}",
                      flush=True)

    print()
    print("=== FINE ===")
    print(f"  ok:   {stats['ok']}")
    print(f"  skip: {stats['skip']} (gia esistenti)")
    print(f"  fail: {stats['fail']} (vedi {args.errors_file})")
    print(f"  total: {total}")


if __name__ == "__main__":
    main()
