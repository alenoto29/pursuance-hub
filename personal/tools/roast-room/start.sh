#!/bin/bash
set -euo pipefail
tool_dir="$(cd "$(dirname "$0")" && pwd)"
if [ ! -f "$tool_dir/upstream/app/server.mjs" ]; then
  echo "Run bash personal/tools/roast-room/setup.sh first." >&2
  exit 1
fi
cd "$tool_dir/upstream"
export COUNCIL_RUNNER=viewer
export PORT="${PORT:-4731}"
exec node app/server.mjs
