#!/usr/bin/env python3
"""Read dependency package metadata only; no user configuration or credentials."""
import argparse
from importlib import metadata
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--lsp-root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
python = []
for distribution in metadata.distributions():
    package = distribution.metadata
    python.append({'name':package.get('Name'), 'version':distribution.version,
                   'licenseExpression':package.get('License-Expression'),
                   'license':package.get('License'),
                   'licenseFiles':package.get_all('License-File', [])})
node = []
for index, path in enumerate((args.lsp_root / 'node_modules').rglob('package.json')):
    if index >= 5000:
        raise RuntimeError('Dependency enumeration cap exceeded')
    if path.stat().st_size > 1024 * 1024:
        raise RuntimeError('Oversized dependency metadata')
    package = json.loads(path.read_text())
    if package.get('name') and package.get('version'):
        node.append({'name':package['name'], 'version':package['version'], 'license':package.get('license', 'unknown')})
result = {'schema':1, 'originalCodeLicense':'pending-owner', 'review':'required',
          'python':sorted(python, key=lambda p:p['name'] or ''),
          'node':sorted(node, key=lambda p:(p['name'], p['version']))}
args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
print('Dependency license inventory prepared; owner review required')
