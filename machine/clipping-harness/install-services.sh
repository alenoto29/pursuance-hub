#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENTS="$HOME/Library/LaunchAgents"
mkdir -p "$AGENTS" "$ROOT/.tmp"
python3 - "$ROOT" "$AGENTS" <<'PY'
import plistlib, sys
from pathlib import Path
root, agents = Path(sys.argv[1]), Path(sys.argv[2])
python = sys.executable
services = {
    'com.pursuance.clipping-review': ['-s', python, '-u', str(root/'harness.py'), 'serve'],
    'com.pursuance.clipping-worker': ['-s', python, '-u', str(root/'worker.py')],
}
for label, args in services.items():
    worker = label.endswith('-worker')
    data = {
        'Label': label,
        'ProgramArguments': ['/usr/bin/caffeinate', *args],
        'WorkingDirectory': str(root),
        'RunAtLoad': True,
        'KeepAlive': True,
        'StandardOutPath': str(root/('.tmp/worker.log' if worker else '.tmp/dashboard.log')),
        'StandardErrorPath': str(root/('.tmp/worker-error.log' if worker else '.tmp/dashboard-error.log')),
    }
    (agents/f'{label}.plist').write_bytes(plistlib.dumps(data))
PY
for SERVICE in com.pursuance.clipping-review com.pursuance.clipping-worker; do
  launchctl bootout "gui/$(id -u)/$SERVICE" >/dev/null 2>&1 || true
  launchctl bootstrap "gui/$(id -u)" "$AGENTS/$SERVICE.plist"
  launchctl kickstart "gui/$(id -u)/$SERVICE"
done
echo "Dashboard and allowlisted local worker installed in $AGENTS."
