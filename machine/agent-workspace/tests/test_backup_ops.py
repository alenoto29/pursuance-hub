"""8.2: daily backup, verified mirror, retention and readable export. Fixture data only, no provider."""
import json
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backup_ops
import store
from app import create_app

ORIGIN = 'http://127.0.0.1:4736'


class BackupOpsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.data, self.local, self.mirror = root / 'data', root / 'backups', root / 'mirror'
        app = create_app(self.data, ORIGIN)
        client = app.test_client()
        csrf = client.post('/login', json={'token': (self.data / 'owner.token').read_text()}, base_url=ORIGIN,
                           headers={'Origin': ORIGIN}).json['csrf']
        r = client.post('/api/conversations/dm-product/messages', json={'request_id': 'r1', 'text': 'Testo fittizio export'},
                        base_url=ORIGIN, headers={'Origin': ORIGIN, 'X-CSRF-Token': csrf})
        self.assertEqual(r.status_code, 201)

    def tearDown(self):
        self.temp.cleanup()

    def test_daily_skip_mirror_and_retention(self):
        day = datetime(2026, 10, 1, 3, 15)
        first = backup_ops.daily(self.data, self.local, self.mirror, keep=3, clock=lambda: day)
        info = json.loads(first['created'].with_suffix('.json').read_text())
        self.assertEqual(info['schema'], 9)
        self.assertEqual(info['sha256'], backup_ops.sha256(first['created']))
        self.assertGreaterEqual(info['counts']['message'], 2)
        self.assertNotIn('owner_session', info['counts'])
        self.assertEqual(oct(first['created'].stat().st_mode & 0o777), '0o600')
        # Same day: no second copy unless forced.
        self.assertIsNone(backup_ops.daily(self.data, self.local, self.mirror, keep=3, clock=lambda: day + timedelta(hours=1))['created'])
        for n in range(1, 5):
            backup_ops.daily(self.data, self.local, self.mirror, keep=3, clock=lambda n=n: day + timedelta(days=n))
        for directory in (self.local, self.mirror):
            names = [p.name for p in backup_ops.backups(directory)]
            self.assertEqual(names, [f'studio-2026100{d}T031500.sqlite3' for d in (3, 4, 5)])
            self.assertEqual(len(list(directory.glob('studio-*.json'))), 3)
        for item in backup_ops.backups(self.local):
            self.assertEqual(backup_ops.sha256(item), backup_ops.sha256(self.mirror / item.name))
        # Files outside the naming pattern are never pruned.
        foreign = self.local / 'pre-8.1.sqlite3'
        foreign.write_text('x')
        backup_ops.daily(self.data, self.local, None, keep=1, clock=lambda: day + timedelta(days=9))
        self.assertTrue(foreign.exists())
        self.assertEqual(len(backup_ops.backups(self.local)), 1)

    def test_unreadable_existing_mirror_copy_is_not_reread(self):
        # iCloud evicts old mirror copies (dataless); a background read fails, so they must not be re-read.
        day = datetime(2026, 10, 1, 3, 15)
        first = backup_ops.daily(self.data, self.local, self.mirror, keep=3, clock=lambda: day)['created']
        (self.mirror / first.name).chmod(0o000)
        try:
            second = backup_ops.daily(self.data, self.local, self.mirror, keep=3, clock=lambda: day + timedelta(days=1))['created']
            self.assertEqual(backup_ops.sha256(self.mirror / second.name), backup_ops.sha256(second))
        finally:
            (self.mirror / first.name).chmod(0o600)

    def test_backup_restores_and_does_not_dispatch(self):
        made = backup_ops.daily(self.data, self.local, keep=2)['created']
        restored = Path(self.temp.name) / 'restored'
        restored.mkdir()
        store.backup(made, restored / 'workspace.sqlite3')
        with closing(store.connect(restored / 'workspace.sqlite3')) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM message WHERE text='Testo fittizio export'").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT count(*) FROM run WHERE state IN ('queued','running')").fetchone()[0], 0)

    def test_export_is_readable_and_excludes_sessions(self):
        out = Path(self.temp.name) / 'export'
        manifest = backup_ops.export(self.data / 'workspace.sqlite3', out)
        dm = next((out / 'conversations').glob('*.md')).parent
        self.assertTrue(any('Testo fittizio export' in p.read_text() for p in dm.glob('*.md')))
        self.assertFalse((out / 'tables/owner_session.json').exists())
        self.assertTrue((out / 'tables/message.json').exists())
        for rel, digest in manifest['files'].items():
            self.assertEqual(backup_ops.sha256(out / rel), digest)
        self.assertNotIn((self.data / 'owner.token').read_text(), ''.join(p.read_text() for p in out.rglob('*') if p.is_file()))
        with self.assertRaises(FileExistsError):
            backup_ops.export(self.data / 'workspace.sqlite3', out)


if __name__ == '__main__':
    unittest.main()
