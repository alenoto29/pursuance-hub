#!/bin/sh
set -eu
tool_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
launcher_dir="$HOME/.local/bin"
mkdir -p "$launcher_dir"
if [ -e "$launcher_dir/duocodex" ] || [ -L "$launcher_dir/duocodex" ]; then
    if [ "$(readlink "$launcher_dir/duocodex" || true)" != "$tool_dir/duocodex.py" ]; then
        echo "Esiste già $launcher_dir/duocodex; installazione interrotta." >&2
        exit 1
    fi
else
    ln -s "$tool_dir/duocodex.py" "$launcher_dir/duocodex"
fi
echo "Installato: $launcher_dir/duocodex"
