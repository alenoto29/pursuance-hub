#!/bin/sh
set -eu
tool_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -ne 2 ]; then
    echo 'Usage: install.sh INSTALL_ROOT CANDIDATE_BIN_DIR; prepares command only, does not activate' >&2
    exit 2
fi
exec python3 "$tool_dir/native/release.py" --root "$1" wrapper --bin-dir "$2"
