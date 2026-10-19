#!/usr/bin/env python3
"""Built candidate integration; synthetic state only and no inference/login."""
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'native'))
from release import activate, command_wrapper, rollback, verify, write_manifest

root = Path(sys.argv[1]).resolve()
candidates = list((root / 'releases').iterdir())
if len(candidates) != 1:
    raise RuntimeError('Expected exactly one freshly built candidate')
first = candidates[0]
verify(first)
(root / 'state').mkdir(exist_ok=True); marker = root / 'state/synthetic-state'; marker.write_text('preserve')
activate(root, first)
command_wrapper(root, root / 'commands')
subprocess.run([str(root / 'commands/duocodex'), '--help'], check=True, timeout=15)
# Upgrade an intact complete unit with a reviewed fixture-only generation change.
second = root / 'releases/upgrade-fixture'
shutil.copytree(first, second, symlinks=True)
manifest = verify(second)
write_manifest(second, {**manifest['provenance'], 'fixtureGeneration':2})
activate(root, second); rollback(root)
assert (root / 'current').resolve() == first
moved = root.with_name(root.name + '-relocated'); shutil.move(root, moved)
verify(moved / 'current')
subprocess.run([str(moved / 'commands/duocodex'), '--help'], check=True, timeout=15)
subprocess.run([sys.executable, str(moved / 'current/native/release.py'), '--root', str(moved), 'uninstall'], check=True)
assert (moved / 'state/synthetic-state').read_text() == 'preserve'
print('Built-release clean install, coherent upgrade/rollback, relocation, uninstall-preserves-state passed')
