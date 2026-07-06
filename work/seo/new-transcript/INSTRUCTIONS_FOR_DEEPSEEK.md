# Cleaning Transcript Centralino -- DeepSeek V4 Flash

**Working dir**: `/Users/alessandro.noto/pursuance-hub/work/new-transcript/`

## Obiettivo

Riscrivere 1936 transcript italiani sporchi (output ASR centralino) in italiano corretto, **mantenendo identico il contenuto**.

Differenza vs vecchio setup Cline+Qwen: questo e' loop bash deterministico. Stesso prompt applicato a ogni file. Niente agent decisions. Temperature 0 = zero creativita' = zero invention.

## Setup DeepSeek V4 Flash

### Opzione A -- Ollama locale (consigliato per overnight)

```bash
# 1. Verifica modello installato
ollama list | grep deepseek

# 2. Se mancante, pull (~6GB, una tantum)
ollama pull deepseek-v4-flash
```

### Opzione B -- API (DeepSeek native / OpenRouter)

```bash
export DEEPSEEK_API_KEY=...
# oppure
export OPENROUTER_API_KEY=...
```

## Script bash di cleaning

Salva come `run_cleaning.sh` nella root `work/new-transcript/` ed eseguilo:

```bash
#!/usr/bin/env bash
# run_cleaning.sh -- DeepSeek V4 Flash cleaning loop
# Resumable: skip file gia esistenti in data/01_cleaned/

set -euo pipefail
cd "$(dirname "$0")"

PROMPT_FILE="scripts/prompts/cleaning_prompt.txt"
RAW_DIR="data/00_raw_transcripts"
OUT_DIR="data/01_cleaned"
ERRORS_FILE="data/cleaning_errors.log"

mkdir -p "$OUT_DIR"

count_total=0
count_done=0
count_skip=0
count_fail=0

for raw_file in "$RAW_DIR"/*.txt; do
    count_total=$((count_total + 1))
    basename=$(basename "$raw_file")
    out_file="$OUT_DIR/$basename"

    # resume: skip se esiste e non vuoto
    if [[ -f "$out_file" && -s "$out_file" ]]; then
        count_skip=$((count_skip + 1))
        continue
    fi

    transcript=$(cat "$raw_file")
    # build prompt inline (replace placeholder)
    prompt=$(awk -v t="$transcript" '{gsub(/\{TRANSCRIPT\}/, t); print}' "$PROMPT_FILE")

    # === SCEGLI UN BACKEND (commenta l'altro) ===

    # OPZIONE A: Ollama locale
    output=$(echo "$prompt" | ollama run deepseek-v4-flash --temperature 0 2>/dev/null || echo "")

    # OPZIONE B: DeepSeek API
    # output=$(curl -s https://api.deepseek.com/v1/chat/completions \
    #     -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
    #     -H "Content-Type: application/json" \
    #     -d "$(jq -nc --arg p "$prompt" '{model:"deepseek-v4-flash",temperature:0,messages:[{role:"user",content:$p}]}')" \
    #     | jq -r '.choices[0].message.content')

    # === VALIDAZIONE (guardrails) ===

    # Check 1: output non vuoto
    if [[ -z "$output" ]]; then
        echo "$(date -Iseconds) $basename empty_output" >> "$ERRORS_FILE"
        count_fail=$((count_fail + 1))
        continue
    fi

    # Check 2: termina con [END] (truncation detection)
    if ! tail -c 100 <<< "$output" | grep -q "\[END\]"; then
        echo "$(date -Iseconds) $basename missing_end_token" >> "$ERRORS_FILE"
        count_fail=$((count_fail + 1))
        continue
    fi

    # Check 3: length sanity 50%-200% (anti rewrite massiccio / summarization)
    output_clean=$(echo "$output" | sed 's/\[END\]//g')
    in_len=${#transcript}
    out_len=${#output_clean}
    if [[ $in_len -gt 50 ]]; then
        if awk -v i=$in_len -v o=$out_len 'BEGIN {r=o/i; exit !(r<0.5 || r>2.0)}'; then
            echo "$(date -Iseconds) $basename length_anomaly in=$in_len out=$out_len" >> "$ERRORS_FILE"
            count_fail=$((count_fail + 1))
            continue
        fi
    fi

    # Tutto ok: atomic write (no half-written file su Ctrl-C)
    printf '%s' "$output_clean" > "$out_file.tmp" && mv "$out_file.tmp" "$out_file"
    count_done=$((count_done + 1))

    # Progress ogni 50 file
    if [[ $((count_done % 50)) -eq 0 ]]; then
        echo "[$(date -Iseconds)] processed=$count_done skipped=$count_skip failed=$count_fail / total=$count_total"
    fi
done

echo "=== FINE ==="
echo "Processed:  $count_done"
echo "Skipped:    $count_skip (gia esistenti)"
echo "Failed:     $count_fail (vedi $ERRORS_FILE)"
echo "Total:      $count_total"
```

Lancia overnight:

```bash
chmod +x run_cleaning.sh
nohup bash run_cleaning.sh > cleaning.log 2>&1 &
disown
```

Resumable: crash o Ctrl-C -> rilancia, skip automatico dei file gia in `data/01_cleaned/`.

## Verifica mattina

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/99_check_errors.py
```

Soglia accettabile: coverage >= 95% (= almeno 1839/1936 file).

Se coverage < 95%:

```bash
# Vedi tipologia errori
cat data/cleaning_errors.log | awk '{print $3}' | sort | uniq -c | sort -rn

# Rilancia (skippa quelli gia ok, riprova i falliti)
bash run_cleaning.sh
```

## Guardrails attivi

| Guardrail | Difesa contro |
|---|---|
| Temperature 0 | Variabilita output, creativita non desiderata |
| Few-shot esempi 1-4 nel prompt | Drift comportamentale, hallucination acronimi |
| Token `[END]` obbligatorio | Truncation silente da context window |
| Length check 50%-200% | Rewrite massiccio, summarization accidentale, output vuoto |
| Atomic write `.tmp` + `mv` | File half-written su Ctrl-C |
| Skip-if-exists | Doppio processing, race condition resume |
| `set -euo pipefail` | Loop runaway su bash bug |

## Prompt template (snapshot)

Il prompt completo (con few-shot examples e regole) e' in `scripts/prompts/cleaning_prompt.txt`. Lo script Python `01_prep_for_deepseek.py` lo rigenera ogni volta che lo lanci. Puoi anche modificarlo a mano se serve aggiungere casi limite.
