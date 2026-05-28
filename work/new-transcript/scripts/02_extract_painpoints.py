"""Step 02: extract structured painpoints per transcript via Anthropic Sonnet.

CLI:
  --filter convert|no_convert|all   (default: all)
  --dry-run                          (10 sample + cost extrapolation, no full run)
  --sample-only N                    (process only N transcripts)
  --workers N                        (concurrency, default 10)
  --resume                           (default behavior: skip esistenti)
"""
from __future__ import annotations
import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json, log_error, FORNITORE_DISPLAY_NAMES

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_ID = "claude-sonnet-4-6"
MAX_TRANSCRIPT_CHARS = 20000  # truncation per safety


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


# Resolve forward refs (needed because of `from __future__ import annotations`)
PainpointExtraction.model_rebuild()


EXTRACTION_TOOL = {
    "name": "save_painpoint_extraction",
    "description": "Salva pain point estratti dal transcript",
    "input_schema": {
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
    },
}


def build_extraction_prompt(transcript: str, manifest_row: dict) -> str:
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(manifest_row.get("fornitore", "unknown"), manifest_row.get("fornitore"))
    esito = manifest_row.get("esito", "?")
    need = manifest_row.get("client_need_llm", "?")
    failure = manifest_row.get("sale_failure_reason_llm", "?")

    return f"""Analizza questo transcript di una chiamata al numero verde {fornitore_display}.

Metadata chiamata:
- Esito: {esito}  ({'CONVERTITO' if esito == 'convert' else 'NON convertito'})
- Need riconosciuto: {need}
- Sale failure reason: {failure}

Estrai pain point, domande esplicite del cliente, blocker, e info che il cliente cercava ma non ha trovato sul sito.

Granularità: NON filtrare per importanza. Anche pain point minori vanno catturati.

Per ogni painpoint, l'`evidence_span` deve essere una citazione TESTUALE diretta presente nel transcript.

Categorie painpoint:
- billing: fatturazione, importi, pagamenti, scadenze
- technical: guasti, malfunzionamenti, allacci, contatori
- contract: stipula/modifica/disdetta contratto, voltura, subentro
- info: richiesta info generiche (orari, tariffe, procedure)
- service: customer service (attesa, qualità operatore, risoluzione)
- other: tutto il resto

Lingua output: italiano.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---

Chiama il tool `save_painpoint_extraction` con i dati strutturati."""


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


def truncate_transcript(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...truncated...]\n\n" + text[-half:]


async def extract_one(client, row: dict, cleaned_dir: Path, out_dir: Path, errors_file: Path) -> bool:
    """Estrae painpoints per singola row. Ritorna True se successo o skip."""
    row_id = row["row_id"]
    cleaned_path = cleaned_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.json"

    if should_skip(out_path):
        return True

    if not cleaned_path.exists():
        log_error(errors_file, "02_extract", row_id, "missing_input",
                  f"file {cleaned_path} non trovato")
        return False

    transcript = truncate_transcript(cleaned_path.read_text(encoding="utf-8"))
    prompt = build_extraction_prompt(transcript, row)

    last_err = None
    for attempt in range(3):
        try:
            resp = await client.messages.create(
                model=MODEL_ID,
                max_tokens=4096,
                tools=[EXTRACTION_TOOL],
                tool_choice={"type": "tool", "name": "save_painpoint_extraction"},
                messages=[{"role": "user", "content": prompt}],
            )

            tool_block = next((b for b in resp.content if getattr(b, "type", None) == "tool_use"), None)
            if not tool_block:
                raise ValueError("no tool_use block in response")

            extraction = PainpointExtraction.model_validate(tool_block.input)
            atomic_write_json(out_path, extraction.model_dump())
            return True

        except Exception as e:
            last_err = e
            err_str = str(e)
            if "rate_limit" in err_str.lower() or "429" in err_str:
                await asyncio.sleep(60)
            else:
                await asyncio.sleep(2 ** attempt)

    log_error(errors_file, "02_extract", row_id, type(last_err).__name__ if last_err else "unknown",
              str(last_err) if last_err else "all retries exhausted")
    return False


async def run_async(rows: list[dict], cleaned_dir: Path, out_dir: Path, errors_file: Path,
                     workers: int) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)

    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY non impostato in env.", file=sys.stderr)
        sys.exit(1)

    client = anthropic.AsyncAnthropic(api_key=api_key)
    sem = asyncio.Semaphore(workers)

    async def bounded(row):
        async with sem:
            return await extract_one(client, row, cleaned_dir, out_dir, errors_file)

    pbar = tqdm(total=len(rows), desc="extracting")
    successes = 0
    skipped_already = 0

    async def wrap(row):
        nonlocal successes, skipped_already
        out_path = out_dir / f"{row['row_id']}.json"
        if should_skip(out_path):
            skipped_already += 1
            pbar.update(1)
            return True
        ok = await bounded(row)
        if ok:
            successes += 1
        pbar.update(1)
        return ok

    results = await asyncio.gather(*(wrap(r) for r in rows))
    pbar.close()

    return {
        "total_requested": len(rows),
        "successes_this_run": successes,
        "skipped_already_done": skipped_already,
        "failures": sum(1 for r in results if not r),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--filter", choices=["convert", "no_convert", "all"], default="all")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--dry-run", action="store_true",
                        help="processa solo 10 sample + stima cost, non scrive output")
    parser.add_argument("--sample-only", type=int, default=None,
                        help="processa solo i primi N (utile per QA gate)")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    if args.filter != "all":
        manifest = [r for r in manifest if r["esito"] == args.filter]

    if args.dry_run:
        sample = manifest[:10]
        print(f"DRY-RUN: 10 sample (filter={args.filter})")
        print(f"Stima totale tokens input: 10 transcript × ~6000 char avg ≈ 15k token input")
        print(f"Costo stima per 10 sample (Sonnet 4.6): ~$0.30")
        print(f"Estrapolazione full dataset ({len(manifest)} righe filtrate): ~${(len(manifest) / 10) * 0.30:.2f}")
        return

    if args.sample_only:
        manifest = manifest[:args.sample_only]

    print(f"Processing {len(manifest)} rows (filter={args.filter}, workers={args.workers})")
    stats = asyncio.run(run_async(manifest, args.cleaned_dir, args.out_dir, args.errors_file, args.workers))
    print(f"\nStats: {stats}")


if __name__ == "__main__":
    main()
