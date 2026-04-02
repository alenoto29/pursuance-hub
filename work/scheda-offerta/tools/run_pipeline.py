#!/usr/bin/env python3
"""
Pipeline Runner con checkpoint e retry automatico.
Esegue i 10 step della pipeline scheda-offerta in sequenza.

Funzionalità:
  - Checkpoint: se uno step è già stato eseguito con successo e gli input
    non sono cambiati, lo salta automaticamente.
  - Retry con backoff: se uno step fallisce, riprova fino a 3 volte
    (attesa: 2s, 4s, 8s) prima di fermarsi.
  - Fresh run: con --fresh cancella tutti i checkpoint e riesegue tutto.

Uso:
  python3 tools/run_pipeline.py              # run con checkpoint
  python3 tools/run_pipeline.py --fresh      # ignora checkpoint, riesegue tutto
  python3 tools/run_pipeline.py --from 3     # riparti dallo step 3
"""

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime

TMP_DIR = ".tmp"
CHECKPOINT_FILE = os.path.join(TMP_DIR, "_checkpoints.json")

# Pipeline: (step_number, script, input_files_to_watch, output_files_produced)
# input_files_to_watch: se cambiano, il checkpoint è invalidato
# output_files_produced: se mancano, il checkpoint è invalidato
PIPELINE = [
    {
        "step": 0,
        "name": "00b_prepare_inputs",
        "script": "tools/00b_prepare_inputs.py",
        "watch": ["input/gsc_export.csv", "input/ahrefs_keywords.csv", "input/ahrefs_content_gap.csv"],
        "produces": [],
        "optional": True,
    },
    {
        "step": 1,
        "name": "01_arera_extractor",
        "script": "tools/01_arera_extractor.py",
        "watch": [],
        "produces": [".tmp/arera_fixa_time.json"],
        "optional": False,
    },
    {
        "step": 2,
        "name": "02_competitor_scraper",
        "script": "tools/02_competitor_scraper.py",
        "watch": [],
        "produces": [".tmp/competitor_parsed.json"],
        "optional": False,
    },
    {
        "step": 3,
        "name": "03_keyword_merger",
        "script": "tools/03_keyword_merger.py",
        "watch": ["input/gsc_export.csv", "input/ahrefs_keywords.csv", "input/ahrefs_content_gap.csv"],
        "produces": [".tmp/keyword_master.json"],
        "optional": False,
    },
    {
        "step": 4,
        "name": "04_content_analyzer",
        "script": "tools/04_content_analyzer.py",
        "watch": [".tmp/keyword_master.json", ".tmp/competitor_parsed.json"],
        "produces": [".tmp/content_structure.json"],
        "optional": False,
    },
    {
        "step": 5,
        "name": "05_jsonld_generator",
        "script": "tools/05_jsonld_generator.py",
        "watch": [".tmp/arera_fixa_time.json", ".tmp/content_structure.json"],
        "produces": [],
        "optional": False,
    },
    {
        "step": 6,
        "name": "06_xlsx_builder",
        "script": "tools/06_xlsx_builder.py",
        "watch": [".tmp/keyword_master.json"],
        "produces": [],
        "optional": False,
    },
    {
        "step": 7,
        "name": "07_content_brief_generator",
        "script": "tools/07_content_brief_generator.py",
        "watch": [".tmp/content_structure.json", ".tmp/keyword_master.json"],
        "produces": [],
        "optional": False,
    },
    {
        "step": 8,
        "name": "08_operational_report",
        "script": "tools/08_operational_report.py",
        "watch": [],
        "produces": [],
        "optional": False,
    },
    {
        "step": 9,
        "name": "09_reflection_gate",
        "script": "tools/09_reflection_gate.py",
        "watch": [],
        "produces": [".tmp/reflection_scores.json"],
        "optional": False,
    },
]

MAX_RETRIES = 3
BACKOFF_SECONDS = [2, 4, 8]


def file_hash(path):
    """SHA-256 di un file. Ritorna None se il file non esiste."""
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def load_checkpoints():
    if not os.path.exists(CHECKPOINT_FILE):
        return {}
    with open(CHECKPOINT_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_checkpoints(data):
    os.makedirs(TMP_DIR, exist_ok=True)
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_checkpoint_valid(step_cfg, checkpoints):
    """Controlla se il checkpoint per questo step è ancora valido."""
    name = step_cfg["name"]
    if name not in checkpoints:
        return False

    cp = checkpoints[name]

    # Controlla che gli input non siano cambiati
    for watched in step_cfg["watch"]:
        current_hash = file_hash(watched)
        saved_hash = cp.get("input_hashes", {}).get(watched)
        if current_hash != saved_hash:
            return False

    # Controlla che gli output esistano ancora
    for output in step_cfg["produces"]:
        if not os.path.exists(output):
            return False

    return True


def save_step_checkpoint(step_cfg, checkpoints):
    """Salva il checkpoint dopo un'esecuzione riuscita."""
    name = step_cfg["name"]
    checkpoints[name] = {
        "timestamp": datetime.now().isoformat(),
        "input_hashes": {
            path: file_hash(path) for path in step_cfg["watch"]
        },
        "exit_code": 0,
    }
    save_checkpoints(checkpoints)


def run_step(step_cfg, checkpoints):
    """Esegue uno step con retry e backoff. Ritorna True se ok, False se fallito."""
    name = step_cfg["name"]
    step_num = step_cfg["step"]
    script = step_cfg["script"]

    # Check checkpoint
    if is_checkpoint_valid(step_cfg, checkpoints):
        ts = checkpoints[name]["timestamp"]
        print(f"  ⏭️  Step {step_num} ({name}) — checkpoint valido ({ts}), salto")
        return True

    # Check che lo script esista
    if not os.path.exists(script):
        if step_cfg["optional"]:
            print(f"  ⏭️  Step {step_num} ({name}) — script non trovato, opzionale, salto")
            return True
        print(f"  ❌ Step {step_num} ({name}) — script non trovato: {script}")
        return False

    # Esegui con retry
    for attempt in range(MAX_RETRIES):
        attempt_label = f"tentativo {attempt + 1}/{MAX_RETRIES}" if MAX_RETRIES > 1 else ""
        print(f"  ▶️  Step {step_num} ({name}) — {attempt_label}")

        result = subprocess.run(
            [sys.executable, script],
            capture_output=False,
        )

        if result.returncode == 0:
            save_step_checkpoint(step_cfg, checkpoints)
            print(f"  ✅ Step {step_num} ({name}) — completato")
            return True

        # Fallito
        if attempt < MAX_RETRIES - 1:
            wait = BACKOFF_SECONDS[attempt]
            print(f"  ⚠️  Step {step_num} ({name}) — fallito (exit {result.returncode}), riprovo tra {wait}s...")
            time.sleep(wait)
        else:
            print(f"  ❌ Step {step_num} ({name}) — fallito dopo {MAX_RETRIES} tentativi")
            return False

    return False


def main():
    fresh = "--fresh" in sys.argv
    start_from = 0

    for i, arg in enumerate(sys.argv):
        if arg == "--from" and i + 1 < len(sys.argv):
            start_from = int(sys.argv[i + 1])

    os.makedirs(TMP_DIR, exist_ok=True)
    checkpoints = {} if fresh else load_checkpoints()

    if fresh:
        print("🔄 Fresh run — checkpoint ignorati\n")
    elif start_from > 0:
        # Invalida checkpoint dallo step indicato in poi
        for step_cfg in PIPELINE:
            if step_cfg["step"] >= start_from:
                checkpoints.pop(step_cfg["name"], None)
        save_checkpoints(checkpoints)
        print(f"🔄 Ripartenza dallo step {start_from} — checkpoint precedenti preservati\n")

    print("=" * 60)
    print("PIPELINE SCHEDA-OFFERTA")
    print(f"Avviata: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    failed_step = None
    for step_cfg in PIPELINE:
        if step_cfg["step"] < start_from:
            continue

        ok = run_step(step_cfg, checkpoints)
        if not ok:
            failed_step = step_cfg
            break

    print("\n" + "=" * 60)
    if failed_step:
        step_num = failed_step["step"]
        print(f"❌ PIPELINE INTERROTTA allo step {step_num} ({failed_step['name']})")
        print(f"\nPer riprovare da questo step:")
        print(f"  python3 tools/run_pipeline.py --from {step_num}")
    else:
        print("✅ PIPELINE COMPLETATA — tutti gli step eseguiti con successo")

    # Riepilogo
    print(f"\nCheckpoint salvati in: {CHECKPOINT_FILE}")
    print("=" * 60)

    sys.exit(1 if failed_step else 0)


if __name__ == "__main__":
    main()
