#!/bin/sh
set -eu
tool_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -ne 1 ]; then
    echo 'Usage: bootstrap.sh NEW_CANDIDATE_ROOT; builds separately without activation' >&2
    exit 2
fi
exec python3 "$tool_dir/native/build.py" --root "$1"
