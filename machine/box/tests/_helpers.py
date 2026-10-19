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


class Script:
    """Returns/raises the scripted items in order; records every call."""

    def __init__(self, *items):
        self.items, self.calls = list(items), []

    def __call__(self, *args, **kw):
        self.calls.append((args, kw))
        if not self.items:
            raise AssertionError('unexpected extra call')
        item = self.items.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


class FakeOllama:
    def __init__(self, chat=(), decide=()):
        self.chat_s, self.decide_s = Script(*chat), Script(*decide)

    def chat(self, model, num_ctx, system, prompt, think=False, want_json=False):
        return self.chat_s(model=model, num_ctx=num_ctx, think=think, want_json=want_json)

    def decide(self, model, num_ctx, state, question, criteria, instructions):
        return self.decide_s(model=model, state=state, criteria=criteria)


class FakeCodex:
    def __init__(self, *items):
        self.s = Script(*items)

    def call(self, home, system, prompt, model=''):
        return self.s(home=home, model=model)


class FakeClaude:
    def __init__(self, *items):
        self.s = Script(*items)

    def call(self, system, prompt, model):
        return self.s(model=model)


def make_box(tmp, ollama=None, codex=None, claude=None, text=EXAMPLE, clock=None):
    """A Box on a temp config + temp DB, with fake providers."""
    from box import classes
    from box.ledger import Ledger
    from box.router import Box
    clock = clock or Clock(1_800_000_000)
    cfg = classes.load(write_config(tmp, text))
    ledger = Ledger(cfg.db, clock)
    return Box(cfg, ledger, clock=clock, timer=lambda: 0.0, ollama=ollama, codex=codex, claude=claude), ledger


class BoxCase:
    """Mixin: temp dir per test + make_box() whose ledgers are closed afterwards."""

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.ledgers = []

    def tearDown(self):
        for led in self.ledgers:
            led.close()
        self.tmp.cleanup()

    def box(self, **kw):
        b, led = make_box(self.tmp.name, **kw)
        self.ledgers.append(led)
        return b, led
