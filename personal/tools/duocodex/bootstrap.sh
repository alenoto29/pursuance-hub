#!/bin/sh
set -eu
tool_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
sh "$tool_dir/native/setup.sh"
"$HOME/.local/share/duocodex/native/runtime/venv/bin/python" "$tool_dir/native/build.py"
sh "$tool_dir/install.sh"
echo "Pronto. Su questo laptop esegui una volta: duocodex login A; duocodex login B"
