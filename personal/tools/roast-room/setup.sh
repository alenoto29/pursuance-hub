#!/bin/bash
set -euo pipefail

tool_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="$(cd "$tool_dir/../../.." && pwd)"
revision=f5e7b631a172ecc8ef5488760654ad37f24204b0

if [ ! -d "$tool_dir/upstream/.git" ]; then
  git clone https://github.com/nateherkai/roast-room.git "$tool_dir/upstream"
  git -C "$tool_dir/upstream" checkout --detach "$revision"
fi
if [ "$(git -C "$tool_dir/upstream" rev-parse HEAD)" != "$revision" ]; then
  echo "Unexpected upstream revision; inspect upstream before changing it." >&2
  exit 1
fi

mkdir -p "$repo_root/.agents/skills"
link="$repo_root/.agents/skills/roast-room"
if [ ! -e "$link" ] && [ ! -L "$link" ]; then
  ln -s ../../personal/skills/roast-room "$link"
fi
test "$link/SKILL.md" -ef "$repo_root/personal/skills/roast-room/SKILL.md"
echo 'Ready. In Codex: $roast-room --quick <decision>'
echo "Start viewer: bash personal/tools/roast-room/start.sh"
