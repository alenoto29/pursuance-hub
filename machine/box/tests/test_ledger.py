import sqlite3
import tempfile
import unittest
from pathlib import Path

from _helpers import Clock
from box.credpool import CredPool
from box.ledger import Ledger


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'sub' / 'machine.sqlite'
        self.clk = Clock(1_800_000_000)

    def tearDown(self):
        self.tmp.cleanup()

    def test_first_start_creates_db_tables_wal(self):
        led = Ledger(self.path, self.clk)
        self.assertTrue(self.path.exists())
        names = {r[0] for r in led.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({'jobs', 'box_cache', 'box_cooldown'} <= names)
        self.assertEqual(led.db.execute('PRAGMA journal_mode').fetchone()[0], 'wal')
        led.close()

    def test_other_tables_untouched(self):
        self.path.parent.mkdir(parents=True)
        db = sqlite3.connect(str(self.path))
        db.execute('CREATE TABLE studio_x (a TEXT)')
        db.execute("INSERT INTO studio_x VALUES ('keep')")
        db.commit(); db.close()
        Ledger(self.path, self.clk).close()
        Ledger(self.path, self.clk).close()   # idempotent second start
        db = sqlite3.connect(str(self.path))
        self.assertEqual(db.execute('SELECT a FROM studio_x').fetchall(), [('keep',)])
        db.close()

    def test_prompt_never_in_jobs(self):
        secret = 'il mio segreto personale 12345'
        led = Ledger(self.path, self.clk)
        led.record('r1', 1, 'ok', cls='personal', tier='T1', provider='ollama', account='', model='m',
                   tokens_in=10, tokens_out=5, duration_ms=7, prompt_hash='abc')
        led.record('r1', 2, 'error', cls='personal', tier='T3', provider='codex', account='A',
                   error_reason='auth', error='x' * 900, prompt_hash='abc')
        led.close()
        raw = self.path.read_bytes() + (self.path.with_name(self.path.name + '-wal').read_bytes()
                                        if self.path.with_name(self.path.name + '-wal').exists() else b'')
        self.assertNotIn(secret.encode(), raw)
        led = Ledger(self.path, self.clk)
        self.addCleanup(led.close)
        rows = led.rows('r1')
        self.assertEqual([r['attempt'] for r in rows], [1, 2])
        self.assertEqual(len(rows[1]['error']), 500)
        self.assertEqual(rows[0]['created_at'], '2027-01-15T08:00:00+00:00')

    def test_invalid_status_refused(self):
        led = Ledger(self.path, self.clk)
        self.addCleanup(led.close)
        with self.assertRaises(ValueError):
            led.record('r', 1, 'okk')

    def test_cache_ttl(self):
        led = Ledger(self.path, self.clk)
        self.addCleanup(led.close)
        led.cache_put('k', 'summarize', 'T1', 'ollama', 'ciao')
        self.assertEqual(led.cache_get('k', 100)['output'], 'ciao')
        self.clk.t += 101
        self.assertIsNone(led.cache_get('k', 100))

    def test_cooldown_persists_between_instances(self):
        led1 = Ledger(self.path, self.clk)
        CredPool(self.clk, store=led1).penalize('codex:A', 600)
        led1.close()
        self.clk.t += 10
        led2 = Ledger(self.path, self.clk)
        self.addCleanup(led2.close)
        pool2 = CredPool(self.clk, store=led2)
        self.assertEqual(pool2.order(['codex:A', 'codex:B']), ['codex:B', 'codex:A'])
        self.clk.t += 600
        self.assertEqual(CredPool(self.clk, store=led2).order(['codex:A', 'codex:B']), ['codex:A', 'codex:B'])

    def test_quota_store(self):
        led = Ledger(self.path, self.clk)
        self.addCleanup(led.close)
        self.assertIsNone(led.get_quota('codex:A'))
        led.set_cooldown('codex:A', 5)
        led.set_quota('codex:A', {'primary': {'used_percent': 85}})
        self.assertEqual(led.get_quota('codex:A')['quota']['primary']['used_percent'], 85)
        self.assertEqual(led.get_cooldowns(), {'codex:A': 5})


if __name__ == '__main__':
    unittest.main()
