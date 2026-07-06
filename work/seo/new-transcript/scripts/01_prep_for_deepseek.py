"""Genera INSTRUCTIONS_FOR_DEEPSEEK.md + prompt template deterministico per cleaning transcript via DeepSeek V4 Flash.

Sostituisce il vecchio handoff Cline+Qwen (agentico) con loop bash deterministico:
- Un prompt template applicato per ogni file
- Temperature 0
- Few-shot examples che ancorano comportamento
- Length sanity check post-call
- Output token [END] per detect truncation
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text


# Prompt applicato a ogni transcript (DeepSeek V4 Flash, temperature 0)
PROMPT_TEMPLATE = '''Sei un correttore ortografico per transcript italiani da ASR. Compito DETERMINISTICO.

# REGOLE STRETTE

DEVI fare SOLO:
1. Fix typo ASR ovvi (es. "buong giorno" -> "buongiorno", "all'oda" -> "all'ora")
2. Fix accenti (e'/e, a, o, u, perche, se, gia)
3. Fix punteggiatura: split frasi attaccate, virgole base, punti, capitalize inizio frase
4. Normalizza turni: prefissa con "Operatore:" o "Cliente:" SOLO se chiaramente distinguibili dal contesto. Se ambiguo -> usa "-"

VIETATO:
- Aggiungere parole non presenti nell'input
- Rimuovere parole presenti (anche se ridondanti)
- Inferire nomi propri non esplicitamente scritti (es. "a a" NON diventa "A2A", "e n l" NON diventa "ENEL", "e n i" NON diventa "ENI")
- Espandere acronimi non scritti per esteso
- Parafrasare o riassumere
- Tradurre

# FEW-SHOT EXAMPLES

## Esempio 1 (semplice)
INPUT:
pronto buon giorno sono alessandra come posso essere ut le

OUTPUT:
Operatore: Pronto, buongiorno, sono Alessandra, come posso essere utile?
[END]

## Esempio 2 (turni)
INPUT:
pronto buonasera sono il signor rossi vorrei disdire il contratto perche non lo uso piu

OUTPUT:
Cliente: Pronto, buonasera, sono il signor Rossi, vorrei disdire il contratto perche non lo uso piu.
[END]

## Esempio 3 (token ambiguo -- NON inferire)
INPUT:
ho un problema con il contratto a a

OUTPUT:
Cliente: Ho un problema con il contratto a a.
[END]

NB: "a a" NON e' stato espanso ad "A2A" perche' non chiaro nel transcript originale.

## Esempio 4 (acronimo gia' scritto, capitalize ok)
INPUT:
chiamo per la mia bolletta enel ma non riesco a pagare

OUTPUT:
Cliente: Chiamo per la mia bolletta Enel ma non riesco a pagare.
[END]

NB: "enel" era gia' scritto, basta capitalizzare. Se fosse stato "e n e l" NON andava espanso.

# OUTPUT FORMAT (obbligatorio)

- Output SOLO il testo pulito (no preambolo, no commenti, no markdown extra)
- Terminare SEMPRE con token `[END]` su nuova riga (sentinella per truncation detection)
- Mantenere lingua italiana (input italiano -> output italiano)

# TRANSCRIPT DA PULIRE

{transcript}

# OUTPUT
'''


HANDOFF_TEMPLATE = """# Cleaning Transcript Centralino -- DeepSeek V4 Flash

**Working dir**: `/Users/alessandro.noto/pursuance-hub/work/new-transcript/`

## Obiettivo

Riscrivere {n_files} transcript italiani sporchi (output ASR centralino) in italiano corretto, **mantenendo identico il contenuto**.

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
    prompt=$(awk -v t="$transcript" '{{gsub(/\\{{TRANSCRIPT\\}}/, t); print}}' "$PROMPT_FILE")

    # === SCEGLI UN BACKEND (commenta l'altro) ===

    # OPZIONE A: Ollama locale
    output=$(echo "$prompt" | ollama run deepseek-v4-flash --temperature 0 2>/dev/null || echo "")

    # OPZIONE B: DeepSeek API
    # output=$(curl -s https://api.deepseek.com/v1/chat/completions \\
    #     -H "Authorization: Bearer $DEEPSEEK_API_KEY" \\
    #     -H "Content-Type: application/json" \\
    #     -d "$(jq -nc --arg p "$prompt" '{{model:"deepseek-v4-flash",temperature:0,messages:[{{role:"user",content:$p}}]}}')" \\
    #     | jq -r '.choices[0].message.content')

    # === VALIDAZIONE (guardrails) ===

    # Check 1: output non vuoto
    if [[ -z "$output" ]]; then
        echo "$(date -Iseconds) $basename empty_output" >> "$ERRORS_FILE"
        count_fail=$((count_fail + 1))
        continue
    fi

    # Check 2: termina con [END] (truncation detection)
    if ! tail -c 100 <<< "$output" | grep -q "\\[END\\]"; then
        echo "$(date -Iseconds) $basename missing_end_token" >> "$ERRORS_FILE"
        count_fail=$((count_fail + 1))
        continue
    fi

    # Check 3: length sanity 50%-200% (anti rewrite massiccio / summarization)
    output_clean=$(echo "$output" | sed 's/\\[END\\]//g')
    in_len=${{#transcript}}
    out_len=${{#output_clean}}
    if [[ $in_len -gt 50 ]]; then
        if awk -v i=$in_len -v o=$out_len 'BEGIN {{r=o/i; exit !(r<0.5 || r>2.0)}}'; then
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

Soglia accettabile: coverage >= 95% (= almeno {n_files_min}/{n_files} file).

Se coverage < 95%:

```bash
# Vedi tipologia errori
cat data/cleaning_errors.log | awk '{{print $3}}' | sort | uniq -c | sort -rn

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
"""


def main():
    project_root = Path(__file__).parent.parent
    raw_dir = project_root / "data" / "00_raw_transcripts"
    cleaned_dir = project_root / "data" / "01_cleaned"
    instructions_out = project_root / "INSTRUCTIONS_FOR_DEEPSEEK.md"
    prompt_file = Path(__file__).parent / "prompts" / "cleaning_prompt.txt"

    cleaned_dir.mkdir(parents=True, exist_ok=True)
    prompt_file.parent.mkdir(parents=True, exist_ok=True)

    raw_files = list(raw_dir.glob("*.txt"))
    if not raw_files:
        print(f"ERROR: nessun file in {raw_dir}. Lanciare prima `00_load_split.py`.", file=sys.stderr)
        sys.exit(1)

    n_files = len(raw_files)
    n_files_min = int(n_files * 0.95)

    # Scrivi prompt template (per bash loop)
    # Il placeholder Python `{transcript}` diventa `{TRANSCRIPT}` per bash awk substitution
    bash_friendly_prompt = PROMPT_TEMPLATE.replace("{transcript}", "{TRANSCRIPT}")
    atomic_write_text(prompt_file, bash_friendly_prompt)

    # Scrivi handoff doc
    instructions = HANDOFF_TEMPLATE.format(n_files=n_files, n_files_min=n_files_min)
    atomic_write_text(instructions_out, instructions)

    print(f"OK: handoff generato.")
    print(f"  - prompt template: {prompt_file}")
    print(f"  - handoff doc:     {instructions_out}")
    print(f"  - target:          {n_files} file in {raw_dir}")
    print(f"  - soglia minima:   {n_files_min} (95%)")
    print(f"\nNext: leggi {instructions_out.name}, scegli backend (Ollama vs API), salva run_cleaning.sh e lancia.")


if __name__ == "__main__":
    main()
