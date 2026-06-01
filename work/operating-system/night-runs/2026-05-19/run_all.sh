#!/bin/bash
# Night-run launcher — itera prompts/ e salva output in raw/.
# Lanciare prima di dormire. Tempo stimato: ~1620s (54 fornitori × ~30s).
set -e
cd "$(dirname "$0")"
for p in prompts/*.txt; do
    slug=$(basename "$p" .txt)
    out="raw/$slug.txt"
    if [ -f "$out" ]; then
        echo "[skip] $slug (output già esistente)"
        continue
    fi
    echo "[run] $slug"
    ollama run deepseek-v4-flash:cloud < "$p" > "$out" 2>&1
done
echo "DONE — $(ls raw/ | wc -l) output in raw/"
