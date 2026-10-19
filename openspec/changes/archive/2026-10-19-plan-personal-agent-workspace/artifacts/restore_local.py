"""Restore versioned workspace experiments into ignored .tmp; no installs or execution."""
import argparse
import shutil
from pathlib import Path


def restore(repo, apply=False):
    sources = Path(__file__).resolve().parent
    targets = {
        'prototype': 'workspace-prototype',
        'stack-spike': 'workspace-stack-spike',
        'runtime-spike': 'workspace-runtime-spike',
        'mobile-spike': 'workspace-mobile-spike',
    }
    repo = Path(repo).resolve()
    if not (repo / '.git').exists():
        raise ValueError('Select the repository checkout, not a temporary extraction directory.')
    scratch = repo / '.tmp'
    if scratch.is_symlink():
        raise ValueError('Refusing a symlinked .tmp directory.')
    pending, conflicts = [], []
    for source_dir, target_dir in targets.items():
        for source in sorted((sources / source_dir).rglob('*')):
            if not source.is_file():
                continue
            target = scratch / target_dir / source.relative_to(sources / source_dir)
            if any(parent.is_symlink() for parent in (target, *target.parents) if parent != repo.parent):
                raise ValueError(f'Refusing a symlink in destination path: {target}')
            if target.exists():
                if not target.is_file() or target.read_bytes() != source.read_bytes():
                    conflicts.append(target)
            else:
                pending.append((source, target))
    if conflicts:
        for path in conflicts:
            print('CONFLICT:', path.relative_to(repo))
        raise ValueError('Existing local files differ; reconcile them before applying. No files copied.')
    if apply:
        for source, target in pending:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    print(f"{'Restored' if apply else 'Would restore'} {len(pending)} files; existing identical files preserved.")
    print('No dependency installation, model request, VPN configuration or server startup performed.')
    return len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument('--apply', action='store_true', help='Copy missing files after conflict checks.')
    args = parser.parse_args()
    restore(args.repo, args.apply)
