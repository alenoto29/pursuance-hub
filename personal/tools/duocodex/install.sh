#!/bin/sh
set -eu
tool_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
launcher_dir="$HOME/.local/bin"
mkdir -p "$launcher_dir"
if [ ! -x "$HOME/.local/share/duocodex/native/bin/codex" ]; then
    echo "Prima installa e compila il fork nativo:" >&2
    echo "sh $tool_dir/native/setup.sh" >&2
    echo "python3 $tool_dir/native/build.py" >&2
    exit 1
fi
if [ -e "$launcher_dir/duocodex" ] || [ -L "$launcher_dir/duocodex" ]; then
    previous_target=$(readlink "$launcher_dir/duocodex" || true)
    if [ "$previous_target" != "$tool_dir/duocodex.py" ] && [ "$previous_target" != "$tool_dir/native/launcher.py" ]; then
        echo "Esiste già $launcher_dir/duocodex; installazione interrotta." >&2
        exit 1
    fi
fi
ln -sfn "$tool_dir/native/launcher.py" "$launcher_dir/duocodex"
echo "Installato: $launcher_dir/duocodex"
