"""Shared test setup: puts machine/box on sys.path, offers a settable clock."""
import sys
from pathlib import Path

BOX_DIR = Path(__file__).resolve().parents[1]
if str(BOX_DIR) not in sys.path:
    sys.path.insert(0, str(BOX_DIR))


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


EXAMPLE = (BOX_DIR / 'config.example.toml').read_text()


def write_config(tmp, text=EXAMPLE, db='box.sqlite'):
    """Write a config into tmp (DB next to it) and return its path."""
    text = text.replace('db = "../data/machine.sqlite"', f'db = "{db}"')
    p = Path(tmp) / 'config.toml'
    p.write_text(text)
    return p
