"""Step 02d: deep-dive sul segmento caller_expectation=contact_supplier_direct (da 02c).

Per ogni chiamata in cui il cliente voleva il fornitore (non papernest): cosa voleva
concretamente dal fornitore e quale problema menziona. MiniMax M3, schema enum-locked.

Output contract: one JSON per transcript in data/02d_supplier_request/.
Resumable: existing non-empty JSON files are skipped.

CLI:
  python3 scripts/02d_extract_supplier_request.py --sample-only 20 --workers 2
  python3 scripts/02d_extract_supplier_request.py --workers 4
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

RequestType = Literal[
    "billing_issue",            # bolletta strana/alta/errata/doppia
    "activation_with_supplier", # voleva attivare/passare proprio a quel fornitore
    "contract_closure",         # disdetta/chiusura contratto
    "voltura_subentro",         # voltura, subentro, cambio intestazione
    "technical_meter_fault",    # guasto, allaccio, contatore, lettura, potenza
    "payment_dunning",          # pagamenti, rate, solleciti, distacco per morosita
    "complaint_unwanted",       # reclamo / contratto mai richiesto / attivazione non voluta
    "info_request",             # info generiche su offerte/pratiche di quel fornitore
    "other",
]
Confidence = Literal["high", "medium", "low"]


class SupplierRequest(BaseModel):
    request_type: RequestType
    request_detail: str = Field(..., min_length=1, description="Cosa voleva, in una frase breve in italiano")
    problem_mentioned: str = Field(..., description="Problema concreto menzionato dal cliente, '' se nessuno")
    evidence: str = Field(..., min_length=1)
    confidence: Confidence


SR_SCHEMA = {
    "type": "object",
    "properties": {
        "request_type": {
            "type": "string",
            "enum": ["billing_issue", "activation_with_supplier", "contract_closure",
                     "voltura_subentro", "technical_meter_fault", "payment_dunning",
                     "complaint_unwanted", "info_request", "other"],
        },
        "request_detail": {"type": "string"},
        "problem_mentioned": {"type": "string"},
        "evidence": {"type": "string"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": ["request_type", "request_detail", "problem_mentioned", "evidence", "confidence"],
}


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


def transcript_window(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...transcript truncated: middle omitted...]\n\n" + text[-half:]


def build_prompt(transcript: str, fornitore_display: str) -> str:
    return f"""Contesto: il cliente ha chiamato un numero trovato sulla pagina "numero verde {fornitore_display}" \
del sito papernest.it credendo di chiamare {fornitore_display}. Risponde invece un operatore papernest. \
Da analisi precedente sappiamo che il cliente VOLEVA il fornitore, non papernest.

Domanda: cosa voleva concretamente il cliente DA {fornitore_display}? Rispondi SOLO con JSON valido:

1. request_type — la richiesta principale:
   - billing_issue: bolletta strana, troppo alta, errata, doppia, conguaglio
   - activation_with_supplier: voleva attivare/passare proprio a {fornitore_display}
   - contract_closure: disdetta o chiusura del contratto
   - voltura_subentro: voltura, subentro, cambio intestazione
   - technical_meter_fault: guasto, allaccio, contatore, lettura, aumento potenza
   - payment_dunning: pagamenti, rateizzazione, solleciti, distacco per morosita
   - complaint_unwanted: reclamo, contratto/attivazione mai richiesti
   - info_request: informazioni generiche su offerte o pratiche di quel fornitore
   - other: nessuna delle precedenti
2. request_detail — cosa voleva, una frase breve in italiano (max 15 parole), concreta.
3. problem_mentioned — il problema concreto che il cliente racconta (es. "bolletta da 800 euro \
dopo il cambio contatore"). Stringa vuota "" se non racconta nessun problema.
4. evidence — citazione breve e testuale dal transcript. Se non c'e scrivi "Non emerge una citazione chiara".
5. confidence — high, medium o low.

Regole:
- Non inventare. Transcript confuso => confidence=low.
- request_detail e problem_mentioned descrivono cio che dice IL CLIENTE, non l'operatore.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---"""


def coerce(parsed: dict) -> dict:
    out = dict(parsed) if isinstance(parsed, dict) else {}
    value = out.get("evidence")
    text = value.strip() if isinstance(value, str) else ""
    out["evidence"] = text or "Non emerge una citazione chiara"
    if not isinstance(out.get("problem_mentioned"), str):
        out["problem_mentioned"] = ""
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
    target: dict,
    cleaned_dir: Path,
    out_dir: Path,
    errors_file: Path,
    model: str,
) -> tuple[str, str]:
    row_id = target["row_id"]
    cleaned_path = cleaned_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.json"

    if should_skip(out_path):
        return ("skip", row_id)
    if not cleaned_path.exists():
        log_error(errors_file, "02d_sr", row_id, "missing_input", f"{cleaned_path} not found")
        return ("fail", row_id)

    transcript = transcript_window(cleaned_path.read_text(encoding="utf-8"))
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(target["fornitore"], target["fornitore"])
    prompt = build_prompt(transcript, fornitore_display)

    # temperature=0 makes identical retries useless: each attempt uses a different
    # config (think=True unblocks M3's empty-output quirk and its missing-field
    # validation errors). Validation failures retry too, not just empty/bad JSON.
    analysis, err, err_msg = None, None, "ollama call failed after 3 attempts"
    for attempt, (think, num_predict) in enumerate([(False, 900), (True, 2500), (True, 4000)]):
        parsed, err = call_minimax_struct(prompt, SR_SCHEMA, model, think=think, num_predict=num_predict)
        if parsed is None:
            if err and err.startswith("ollama_response"):  # 5xx/429: transient, back off
                time.sleep(15 * (attempt + 1))
            continue
        try:
            analysis = SupplierRequest.model_validate(coerce(parsed))
            break
        except Exception as e:
            err, err_msg = "validation_error", str(e)[:300]
    if analysis is None:
        log_error(errors_file, "02d_sr", row_id, err or "unknown", err_msg)
        return ("fail", row_id)

    payload = analysis.model_dump()
    payload["esito"] = target.get("esito")
    payload["fornitore"] = target.get("fornitore")
    atomic_write_json(out_path, payload)
    return ("ok", row_id)


def build_targets(analysis_dir: Path) -> list[dict]:
    """Calls judged contact_supplier_direct by step 02c (both esiti)."""
    targets = []
    for path in sorted(analysis_dir.glob("*.json")):
        if path.stat().st_size == 0:
            continue
        a = json.loads(path.read_text(encoding="utf-8"))
        if a.get("caller_expectation") == "contact_supplier_direct":
            targets.append({"row_id": path.stem, "esito": a.get("esito"),
                            "fornitore": a.get("fornitore", "unknown")})
    return targets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--analysis-dir", type=Path, default=PROJECT_ROOT / "data" / "02c_nv_analysis")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02d_supplier_request")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--model", default=MODEL_ID)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sample-only", type=int, default=None)
    args = parser.parse_args()

    targets = build_targets(args.analysis_dir)
    if args.sample_only:
        targets = targets[: args.sample_only]

    args.out_dir.mkdir(parents=True, exist_ok=True)

    total = len(targets)
    already_done = sum(1 for t in targets if should_skip(args.out_dir / f"{t['row_id']}.json"))
    print(f"[sr] model={args.model} workers={args.workers}")
    print(f"[sr] targets (contact_supplier_direct): {total} | already done: {already_done} | TODO: {total - already_done}")

    stats = {"ok": 0, "skip": 0, "fail": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(extract_one, t, args.cleaned_dir, args.out_dir, args.errors_file, args.model): t
            for t in targets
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
    print(f"  total targets: {total}")


if __name__ == "__main__":
    main()
