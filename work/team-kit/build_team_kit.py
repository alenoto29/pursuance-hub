#!/usr/bin/env python3
"""Rigenera i subtree di team-kit che sono copie di sorgenti canoniche nel repo.

I subtree elencati in COPIES non sono tracciati in git (vedi .gitignore):
la fonte di verità sono gli originali. Eseguire questo script prima di
condividere il kit col team (o dopo un pull su una macchina nuova).

Uso:  python3 work/team-kit/build_team_kit.py
"""

import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TEAM_KIT = Path(__file__).resolve().parent

# destinazione (relativa a team-kit/) -> sorgente canonica (relativa alla root repo)
COPIES = {
    "page-checker": "page-checker",
    "design-system": "work/design-system",
    "skills/arera-comparator": "work/skills/arera-comparator",
    "skills/ui-ux-pro-max": "personal/skills/ui-ux-pro-max",
}

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".tmp", "scratch")


def main() -> int:
    errors = 0
    for dest_rel, src_rel in COPIES.items():
        src = REPO_ROOT / src_rel
        dest = TEAM_KIT / dest_rel
        if not src.is_dir():
            print(f"ERRORE: sorgente mancante {src}")
            errors += 1
            continue
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest, ignore=IGNORE, symlinks=False)
        n_files = sum(1 for p in dest.rglob("*") if p.is_file())
        print(f"OK  {src_rel} -> work/team-kit/{dest_rel}  ({n_files} file)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
