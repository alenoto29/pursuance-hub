#!/usr/bin/env bash
# install-commands.sh — registra /jarvis /radio /coffee come slash command su QUESTO laptop.
# Symlinka le skill del repo dentro ~/.claude/skills/ (machine-specific, va rifatto per ogni laptop).
# Eseguire 1 volta per macchina, poi riavviare la sessione Claude Code.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"

for s in jarvis radio coffee ppn-design-system; do
  ln -sf "$REPO/personal/skills/$s" "$DEST/$s"
  echo "✓ /$s registrato → $REPO/personal/skills/$s"
done

echo "Fatto. Riavvia la sessione Claude Code: /jarvis /radio /coffee /ppn-design-system saranno disponibili."
