#!/bin/bash
set -euo pipefail
tool_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="$(cd "$tool_dir/../../.." && pwd)"
mkdir -p "$repo_root/.agents/skills"
link="$repo_root/.agents/skills/product-room"
if [ ! -e "$link" ] && [ ! -L "$link" ]; then
  ln -s ../../personal/skills/product-room "$link"
fi
test "$link/SKILL.md" -ef "$repo_root/personal/skills/product-room/SKILL.md"
echo 'Ready. In Codex: $product-room <project or change>'
echo 'Start viewer: bash personal/tools/product-room/start.sh'

