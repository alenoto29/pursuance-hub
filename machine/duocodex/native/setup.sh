#!/bin/sh
set -eu
native_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -ne 2 ]; then
    echo 'Usage: setup.sh INSTALL_ROOT NEW_DEPENDENCY_DESTINATION (never the active runtime)' >&2
    exit 2
fi
exec python3 "$native_dir/release.py" --root "$1" dependencies "$2"
