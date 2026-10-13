#!/bin/sh
set -eu
native_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
native_runtime="$HOME/.local/share/duocodex/native/runtime"
mkdir -p "$native_runtime"
if [ ! -x "$native_runtime/venv/bin/python" ]; then
    python3 -m venv "$native_runtime/venv"
fi
"$native_runtime/venv/bin/python" -m pip install -r "$native_dir/requirements.txt"
cp "$native_dir/package.json" "$native_runtime/lsp-package.json"
mkdir -p "$native_runtime/lsp"
cp "$native_dir/package.json" "$native_runtime/lsp/package.json"
cp "$native_dir/package-lock.json" "$native_runtime/lsp/package-lock.json"
npm ci --prefix "$native_runtime/lsp" --no-audit --no-fund
echo "Runtime pronto. Compila con: $native_runtime/venv/bin/python $native_dir/build.py"
