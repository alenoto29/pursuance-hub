#!/bin/bash
set -euo pipefail
tool_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$tool_dir"
export PORT="${PORT:-4732}"
exec node app/server.mjs

