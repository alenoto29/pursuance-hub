#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON_BIN="${PYTHON_BIN:-python3}"
CODEX_RUNTIME_DIR="${CODEX_RUNTIME_DIR:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies}"
CODEX_NODE_BIN="${CODEX_NODE_BIN:-$CODEX_RUNTIME_DIR/node/bin/node}"
CODEX_NODE_MODULES="${CODEX_NODE_MODULES:-$CODEX_RUNTIME_DIR/node/node_modules}"

required_dirs=(
  "assets/templates"
  "data/raw"
  "data/clustered"
  "runs/_combined/scoring"
  "output"
  "reports"
  "tmp"
)

required_files=(
  "SKILL.md"
  "guardrails/review-page-guardrails.md"
  "references/page-structure-spec.md"
  "references/template-map.md"
  "references/comments-input-format.md"
  "references/scoring-method.md"
  "references/offers-source-guidelines.md"
  "instructions/linee_guida_clustering_commenti_fornitori.md"
  "instructions/linee_guida_sentiment_fornitori.md"
  "instructions/metodo_punteggio_commenti_operativo.md"
  "assets/templates/intro-recensioni.html"
  "assets/templates/body-recensioni.html"
)

echo "Preparing review workspace in $ROOT"

for dir in "${required_dirs[@]}"; do
  mkdir -p "$dir"
done

if [[ -d "$CODEX_NODE_MODULES" && ! -e node_modules ]]; then
  ln -s "$CODEX_NODE_MODULES" node_modules
fi

if ! "$PYTHON_BIN" -c "import openpyxl" >/dev/null 2>&1; then
  echo "openpyxl not found for $PYTHON_BIN; creating .venv"
  python3 -m venv .venv
  PYTHON_BIN="$ROOT/.venv/bin/python"
  "$PYTHON_BIN" -m pip install --upgrade pip openpyxl
fi

missing=()
for file in "${required_files[@]}"; do
  if [[ ! -f "$file" ]]; then
    missing+=("$file")
  fi
done

echo "Python: $("$PYTHON_BIN" --version)"
echo "openpyxl: $("$PYTHON_BIN" -c "import openpyxl; print(openpyxl.__version__)")"

if [[ -x "$CODEX_NODE_BIN" ]]; then
  echo "Node: $("$CODEX_NODE_BIN" --version)"
  "$CODEX_NODE_BIN" -e "import('@oai/artifact-tool').then(()=>console.log('@oai/artifact-tool: ok')).catch((error)=>{ console.error(error.message); process.exit(1); })"
else
  echo "Node runtime not found at $CODEX_NODE_BIN"
fi

if (( ${#missing[@]} )); then
  echo "Missing required files:"
  printf ' - %s\n' "${missing[@]}"
  exit 1
fi

echo "Workspace ready."
