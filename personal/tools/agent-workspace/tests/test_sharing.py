"""Excerpt privacy and durable confirmation; fake dispatch is not provider evidence."""
import hashlib
import json
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker
from test_queue import Fake

ORIGIN = 'http://127.0.0.1:4736'

class SharingTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name)/'data'
        self.app = create_app(self.data, ORIGIN, runtime_enabled=True)
        self.client = self.app.test_client()
        self.csrf = self.call('POST', '/login', {'token': (self.data/'owner.token').read_text()}).json['csrf']
        self.db = self.data/'workspace.sqlite3'
        self.fake = Fake(); self.worker = Worker(self.db, self.fake)
        self.source = self.call('POST', '/api/conversations/dm-ux/messages', {
            'request_id': 'source', 'text': 'PRIVATE_BEFORE. Estratto scelto è pubblico. PRIVATE_AFTER.'}).json['messages'][0]['id']

    def tearDown(self): self.temp.cleanup()
    def call(self, method, path, payload=None):
        return self.client.open(path, method=method, json=payload, base_url=ORIGIN,
                                headers={'Origin': ORIGIN, 'X-CSRF-Token': getattr(self, 'csrf', '')})
    def preview(self, **extra):
        return self.call('POST', '/api/shares/preview', {'request_id': 'share',
            'source_message_id': self.source, 'excerpt': 'Estratto scelto è pubblico.',
            'destination_kind': 'group', 'destination_id': 'product-room', **extra})
    def confirm(self, sid): return self.call('POST', '/api/shares/'+sid+'/confirm', {'confirm': True})
    def revoke(self, sid): return self.call('POST', '/api/shares/'+sid+'/revoke', {})
    def send(self, rid='group', cid='product-room', mode='real'):
        return self.call('POST', '/api/conversations/'+cid+'/messages', {'request_id': rid, 'text': 'Domanda neutra', 'mode': mode})
    def prompt(self, rid):
        with closing(store.connect(self.db)) as db:
            return db.execute('SELECT prompt FROM run WHERE request_id=?', (rid,)).fetchone()[0]
    def context(self, cid='product-room'):
        return self.call('GET', '/api/conversations/'+cid+'/messages').json['shared_excerpts']
    def project(self, conversations):
        p = {'name': 'Fixture', 'brief': 'Brief neutro', 'conversations': conversations}
        return self.call('POST', '/api/projects', p).json['id']
    def update(self, pid, revision, conversations):
        return self.call('PUT', '/api/projects/'+pid, {'name': 'Fixture', 'brief': 'Brief neutro',
            'expected_revision': revision, 'conversations': conversations})

    def test_preview_confirm_exact_excerpt_and_private_history_isolation(self):
        p = self.preview(); self.assertEqual(p.status_code, 201); s = p.json
        self.assertEqual(s['source']['message_id'], self.source)
        self.assertEqual(len(s['audience']), 1); self.assertEqual(len(s['audience'][0]['members']), 7)
        self.assertEqual(self.context(), [])
        self.send('before'); self.assertNotIn('Estratto scelto', self.prompt('before'))
        self.assertEqual(self.confirm(s['id']).status_code, 200)
        self.assertEqual(self.confirm(s['id']).status_code, 200)
        self.assertEqual(len(self.context()), 1)
        r = self.send('after').json; raw = self.prompt('after'); data = json.loads(raw)['authorized_data']
        self.assertIn('Estratto scelto è pubblico.', raw)
        self.assertNotIn('PRIVATE_BEFORE', raw); self.assertNotIn('PRIVATE_AFTER', raw)
        self.assertEqual(data['history'], [{'id': m['id'], 'author': m['author'], 'text': m['text'], 'mode': m['mode']} for m in self.call('GET', '/api/requests/before').json['messages']])
        self.assertEqual(r['runs'][0]['manifest']['prompt_sha256'], hashlib.sha256(raw.encode()).hexdigest())
        self.assertEqual(r['runs'][0]['manifest']['shared_excerpts'], self.context())
        self.send('other', 'dm-secretary'); self.assertNotIn('Estratto scelto', self.prompt('other'))
        self.worker.tick()  # Old queued scope fails locally, no dispatch.
        self.assertEqual(self.fake.prompts, [])
        self.worker.tick(); self.assertEqual(len(self.fake.prompts), 1)
        self.assertEqual(self.fake.prompts[0], raw)

    def test_no_implicit_messages_runs_or_confirmation_on_preview(self):
        with closing(store.connect(self.db)) as db:
            before = [db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in ['message','request','run']]
        s = self.preview().json
        self.assertEqual(self.call('POST', '/api/shares/'+s['id']+'/confirm', {}).status_code, 400)
        self.revoke(s['id']); self.assertEqual(self.confirm(s['id']).status_code, 409)
        self.assertEqual(self.context(), [])
        with closing(store.connect(self.db)) as db:
            self.assertEqual(before, [db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in ['message','request','run']])

    def test_dedup_conflict_invalid_input_and_exact_source(self):
        first = self.preview().json; self.assertEqual(self.preview().json, first)
        self.assertEqual(self.preview(excerpt='PRIVATE_AFTER.').status_code, 409)
        for extra in [{'excerpt': ''}, {'excerpt': 'not a source substring'}, {'excerpt': 'x'*8001},
                      {'destination_kind': []}, {'destination_id': []}, {'source_message_id': 'missing'},
                      {'destination_id': 'dm-secretary'}, {'request_id': None}]:
            payload = {'request_id': store.uid(), **extra}
            self.assertEqual(self.preview(**payload).status_code, 400)
        group = self.send('sim', mode='simulation').json['messages'][0]['id']
        self.assertEqual(self.preview(request_id='group-source', source_message_id=group).status_code, 400)

    def test_project_audience_is_pinned_and_revoked_grant_never_reappears(self):
        pid = self.project(['product-room', 'dm-secretary'])
        s = self.preview(destination_kind='project', destination_id=pid).json
        self.assertEqual(self.confirm(s['id']).status_code, 200)
        self.assertEqual(len(self.context('dm-secretary')), 1)
        self.update(pid, 1, ['product-room', 'dm-secretary', 'dm-tech'])
        self.assertEqual(self.context('dm-tech'), [])
        self.update(pid, 2, ['product-room', 'dm-tech']); self.assertEqual(self.context('dm-secretary'), [])
        self.update(pid, 3, ['product-room', 'dm-tech', 'dm-secretary'])
        self.assertEqual(self.context('dm-secretary'), [])
        self.assertEqual(len(self.context()), 1)

    def test_changed_audience_rejects_old_preview_before_confirmation(self):
        pid = self.project(['product-room'])
        s = self.preview(destination_kind='project', destination_id=pid).json
        self.update(pid, 1, ['product-room', 'dm-secretary'])
        self.assertEqual(self.confirm(s['id']).status_code, 409)
        self.assertEqual(self.context(), []); self.assertEqual(self.context('dm-secretary'), [])

    def test_revoke_blocks_queued_marks_active_stale_and_preserves_unknown(self):
        s = self.preview().json; self.confirm(s['id'])
        run = self.send().json['runs'][0]; self.revoke(s['id']); self.revoke(s['id'])
        self.assertTrue(self.call('GET', '/api/requests/group').json['runs'][0]['context_stale'])
        self.worker.tick(); self.assertEqual(self.fake.prompts, [])
        self.assertEqual(self.call('GET', '/api/requests/group').json['runs'][0]['error'], 'context_changed')
        s2 = self.preview(request_id='new').json; self.confirm(s2['id'])
        active = self.send('active').json['runs'][0]
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='running' WHERE id=?", (active['id'],))
        self.revoke(s2['id'])
        self.assertEqual(self.call('GET', '/api/requests/active').json['runs'][0]['state'], 'cancel_requested')
        self.worker.recover(); self.send('later')
        self.assertFalse(self.worker.tick()); self.assertEqual(self.fake.prompts, [])
        self.assertEqual(self.call('GET', '/api/requests/active').json['runs'][0]['state'], 'needs_reconciliation')
        self.assertIn('Estratto scelto', self.prompt('active'))  # Immutable historical evidence.
        self.assertNotIn('Estratto scelto', self.prompt('later'))

    def test_restart_backup_restore_schema_and_no_dispatch(self):
        s = self.preview().json; self.confirm(s['id'])
        backup = Path(self.temp.name)/'copy.sqlite3'; store.backup(self.db, backup)
        create_app(self.data, ORIGIN, runtime_enabled=True)
        self.assertEqual(len(self.context()), 1)
        with closing(store.connect(backup)) as db:
            self.assertEqual(len(store.shared_context(db, 'product-room')), 1)
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0], 9)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])
        legacy = Path(self.temp.name)/'legacy.sqlite3'
        with closing(store.connect(legacy)) as db:
            db.executescript((store.ROOT/'migrations/001.sql').read_text())
            db.execute('PRAGMA foreign_keys=OFF')
            db.executescript((store.ROOT/'migrations/002.sql').read_text())
            db.executescript((store.ROOT/'migrations/003.sql').read_text())
        store.initialize(legacy)
        copies = list(legacy.parent.glob('pre-v4-*')); self.assertEqual(len(copies), 1)
        with closing(store.connect(copies[0])) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0], 3)
        self.assertEqual(self.fake.prompts, [])

    def test_shares_respect_context_cap_and_simulation_manifest(self):
        s = self.preview().json; self.confirm(s['id'])
        with patch('context.MAX_CONTEXT_BYTES', 1): self.assertEqual(self.send().status_code, 413)
        self.assertEqual(self.call('GET', '/api/requests/group').status_code, 404)
        r = self.send('sim', mode='simulation').json
        self.assertEqual(r['runs'][0]['manifest']['shared_excerpts'], self.context())

    def test_auth_csrf_origin_and_no_global_secretary_or_council_access(self):
        s = self.preview().json
        for path in ['/api/shares/preview', '/api/shares/'+s['id']+'/confirm', '/api/shares/'+s['id']+'/revoke']:
            anonymous = self.app.test_client()
            self.assertEqual(anonymous.post(path, base_url=ORIGIN, json={}, headers={'Origin': ORIGIN}).status_code, 401)
            self.assertEqual(self.client.post(path, base_url=ORIGIN, json={}, headers={'Origin': ORIGIN}).status_code, 403)
            self.assertEqual(self.client.post(path, base_url=ORIGIN, json={}, headers={'Origin': 'https://evil.test', 'X-CSRF-Token': self.csrf}).status_code, 403)
        self.assertEqual(self.app.test_client().get('/api/shares', base_url=ORIGIN).status_code, 401)
        self.confirm(s['id'])
        self.assertEqual(self.context('dm-secretary'), [])

if __name__ == '__main__': unittest.main()
