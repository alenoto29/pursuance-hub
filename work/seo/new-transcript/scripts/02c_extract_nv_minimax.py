"""Step 02c: numero-verde papernest.it deep-dive via MiniMax M3 (Ollama cloud).

Target: transcripts whose landing URL is papernest.it + /numero-verde/.
Primary set = esito no_convert (coverage gate >=95%); convert = control group bonus.

Output contract: one JSON per transcript in data/02c_nv_analysis/.
Resumable: existing non-empty JSON files are skipped.

CLI:
  python3 scripts/02c_extract_nv_minimax.py --sample-only 50 --workers 2
  python3 scripts/02c_extract_nv_minimax.py --workers 6
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).parent))
from _lib import FORNITORE_DISPLAY_NAMES, atomic_write_json, log_error

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_ID = "minimax-m3:cloud"
MAX_TRANSCRIPT_CHARS = 14000

CallerExpectation = Literal[
    "contact_supplier_direct", "support_existing_contract", "info_only", "new_contract", "other"
]
BreakdownStage = Literal[
    "greeting", "identification", "need_discovery", "offer_pitch",
    "objection", "data_collection", "closing", "abrupt_end",
]
ConversionBlocker = Literal[
    "wrong_intent", "trust", "price", "already_has_contract",
    "language_comprehension", "operator_handling", "technical_call_quality", "none", "other",
]
Salvageable = Literal["yes", "maybe", "no"]
Confidence = Literal["high", "medium", "low"]


class NVAnalysis(BaseModel):
    caller_expectation: CallerExpectation
    thought_calling_supplier: bool = Field(
        ..., description="Il chiamante credeva di parlare col fornitore della pagina, non con papernest"
    )
    breakdown_stage: BreakdownStage
    breakdown_evidence: str = Field(..., min_length=1)
    conversion_blocker: ConversionBlocker
    blocker_evidence: str = Field(..., min_length=1)
    salvageable: Salvageable
    confidence: Confidence


NVAnalysis.model_rebuild()

NV_SCHEMA = {
    "type": "object",
    "properties": {
        "caller_expectation": {
            "type": "string",
            "enum": ["contact_supplier_direct", "support_existing_contract", "info_only", "new_contract", "other"],
        },
        "thought_calling_supplier": {"type": "boolean"},
        "breakdown_stage": {
            "type": "string",
            "enum": ["greeting", "identification", "need_discovery", "offer_pitch",
                     "objection", "data_collection", "closing", "abrupt_end"],
        },
        "breakdown_evidence": {"type": "string"},
        "conversion_blocker": {
            "type": "string",
            "enum": ["wrong_intent", "trust", "price", "already_has_contract",
                     "language_comprehension", "operator_handling", "technical_call_quality", "none", "other"],
        },
        "blocker_evidence": {"type": "string"},
        "salvageable": {"type": "string", "enum": ["yes", "maybe", "no"]},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": [
        "caller_expectation", "thought_calling_supplier", "breakdown_stage", "breakdown_evidence",
        "conversion_blocker", "blocker_evidence", "salvageable", "confidence",
    ],
}


def is_nv_target(row: dict) -> bool:
    url = row.get("url") or ""
    return "papernest.it" in url and "numero-verde" in url


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


def transcript_window(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    """Keep start and end: expectation is usually early, breakdown late."""
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...transcript truncated: middle omitted...]\n\n" + text[-half:]


def build_nv_prompt(transcript: str, manifest_row: dict, brief: dict | None) -> str:
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(
        manifest_row.get("fornitore", "unknown"), manifest_row.get("fornitore", "unknown")
    )
    esito = manifest_row.get("esito", "?")
    brief = brief or {}

    return f"""Contesto: il chiamante ha trovato la pagina "numero verde {fornitore_display}" sul sito papernest.it \
(un comparatore/intermediario, NON il fornitore) e ha chiamato quel numero. Risponde un operatore papernest \
che prova a vendere un contratto luce/gas. Esito tecnico di questa chiamata: {esito}.

Hint da analisi precedente (verifica sempre sul transcript, non fidarti ciecamente):
- Motivo chiamata: {brief.get("primary_call_reason", "n/d")}
- Motivo stop: {brief.get("conversation_stop_reason", "n/d")}

Analizza il transcript e rispondi SOLO con JSON valido con questi campi:

1. caller_expectation — cosa voleva ottenere il chiamante componendo il numero:
   - contact_supplier_direct: voleva parlare direttamente con {fornitore_display} (assistenza, pratiche, reclami verso quel fornitore)
   - support_existing_contract: supporto su un contratto esistente (qualunque fornitore)
   - info_only: solo informazioni/curiosita, nessuna pratica
   - new_contract: voleva davvero attivare/cambiare contratto
   - other: nessuna delle precedenti
2. thought_calling_supplier — true se il chiamante credeva di parlare con {fornitore_display} e non con papernest \
(segnali: chiede pratiche specifiche del fornitore, si stupisce quando l'operatore si presenta, dice "ma non siete {fornitore_display}?").
3. breakdown_stage — la fase in cui la chiamata muore (per convert: la fase in cui si chiude positivamente, di solito closing):
   greeting | identification | need_discovery | offer_pitch | objection | data_collection | closing | abrupt_end
4. breakdown_evidence — citazione breve e testuale dal transcript di quel momento. Se non c'e citazione chiara scrivi "Non emerge una citazione chiara".
5. conversion_blocker — il blocco principale che ha impedito il contratto:
   - wrong_intent: voleva assistenza/altro, non comprare
   - trust: diffidenza ("chi siete?", paura truffa)
   - price: prezzo/condizioni non convenienti
   - already_has_contract: gia sistemato, non interessato a cambiare
   - language_comprehension: problemi di lingua/comprensione reciproca
   - operator_handling: gestione operatore debole (non ascolta, perde il filo, chiusura mancata)
   - technical_call_quality: linea, audio, chiamata caduta
   - none: SOLO per esito convert senza blocchi
   - other: nessuna delle precedenti
6. blocker_evidence — citazione breve e testuale che supporta il blocker. Se non c'e scrivi "Non emerge una citazione chiara".
7. salvageable — con una gestione diversa (operatore, script, redirect giusto) questa chiamata poteva diventare contratto?
   yes | maybe | no. Per esito convert usa yes.
8. confidence — high, medium o low.

Regole:
- Non inventare. Transcript confuso => confidence=low.
- Le evidence devono essere citazioni testuali del transcript quando possibile.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---"""


def coerce_nv(parsed: dict) -> dict:
    out = dict(parsed) if isinstance(parsed, dict) else {}
    for field in ("breakdown_evidence", "blocker_evidence"):
        value = out.get(field)
        text = value.strip() if isinstance(value, str) else ""
        out[field] = text or "Non emerge una citazione chiara"
    if isinstance(out.get("thought_calling_supplier"), str):
        out["thought_calling_supplier"] = out["thought_calling_supplier"].lower().strip() == "true"
    confidence = str(out.get("confidence", "")).lower().strip()
    out["confidence"] = confidence if confidence in {"high", "medium", "low"} else "low"
    return out


def call_minimax_struct(
    prompt: str, schema: dict, model: str, think: bool = False, num_predict: int = 900
) -> tuple[dict | None, str | None]:
    import ollama

    try:
        resp = ollama.generate(
            model=model,
            prompt=prompt,
            format=schema,
            options={"temperature": 0, "num_predict": num_predict},
            think=think,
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
    briefs_dir: Path,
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
        log_error(errors_file, "02c_nv", row_id, "missing_input", f"{cleaned_path} not found")
        return ("fail", row_id)

    transcript = transcript_window(cleaned_path.read_text(encoding="utf-8"))
    brief = None
    brief_path = briefs_dir / f"{row_id}.json"
    if brief_path.exists():
        try:
            brief = json.loads(brief_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            brief = None

    prompt = build_nv_prompt(transcript, row, brief)
    # temperature=0 makes identical retries useless: each attempt uses a different
    # config (think=True unblocks M3's empty-output quirk and its missing-field
    # validation errors). Validation failures retry too, not just empty/bad JSON.
    analysis, err, err_msg = None, None, "ollama call failed after 3 attempts"
    for attempt, (think, num_predict) in enumerate([(False, 900), (True, 2500), (True, 4000)]):
        parsed, err = call_minimax_struct(prompt, NV_SCHEMA, model, think=think, num_predict=num_predict)
        if parsed is None:
            if err and err.startswith("ollama_response"):  # 5xx/429: transient, back off
                time.sleep(15 * (attempt + 1))
            continue
        try:
            analysis = NVAnalysis.model_validate(coerce_nv(parsed))
            break
        except Exception as e:
            err, err_msg = "validation_error", str(e)[:300]
    if analysis is None:
        log_error(errors_file, "02c_nv", row_id, err or "unknown", err_msg)
        return ("fail", row_id)

    payload = analysis.model_dump()
    payload["esito"] = row.get("esito")
    payload["fornitore"] = row.get("fornitore")
    atomic_write_json(out_path, payload)
    return ("ok", row_id)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--briefs-dir", type=Path, default=PROJECT_ROOT / "data" / "02_call_briefs")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02c_nv_analysis")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--model", default=MODEL_ID)
    parser.add_argument("--filter", choices=["convert", "no_convert", "all"], default="all")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--sample-only", type=int, default=None)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    manifest = [row for row in manifest if is_nv_target(row)]
    if args.filter != "all":
        manifest = [row for row in manifest if row.get("esito") == args.filter]
    # no_convert first: primary set has priority if the run is interrupted
    manifest.sort(key=lambda r: (r.get("esito") != "no_convert", r["row_id"]))

    cleaned_ids = {p.stem for p in args.cleaned_dir.glob("*.txt")}
    missing_cleaned = [row["row_id"] for row in manifest if row["row_id"] not in cleaned_ids]
    manifest = [row for row in manifest if row["row_id"] in cleaned_ids]
    if args.sample_only:
        manifest = manifest[: args.sample_only]

    args.out_dir.mkdir(parents=True, exist_ok=True)

    total = len(manifest)
    n_noconv = sum(1 for row in manifest if row.get("esito") == "no_convert")
    already_done = sum(1 for row in manifest if should_skip(args.out_dir / f"{row['row_id']}.json"))
    print(f"[nv] model={args.model} workers={args.workers}")
    print(f"[nv] eligible: {total} (no_convert={n_noconv}, convert={total - n_noconv}) | missing cleaned: {len(missing_cleaned)}")
    print(f"[nv] already done: {already_done} | TODO: {total - already_done}")

    stats = {"ok": 0, "skip": 0, "fail": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                extract_one,
                row,
                args.cleaned_dir,
                args.briefs_dir,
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
