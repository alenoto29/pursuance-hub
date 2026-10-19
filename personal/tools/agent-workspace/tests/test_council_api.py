"""Council HTTP authorization, identity, caps and isolated migration/restore checks."""
import json
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
import test_queue
from test_council import brief, FixtureAdapter
from queue_worker import Worker
from app import create_app
import store

class CouncilApiTest(unittest.TestCase):
    setUp=test_queue.QueueTest.setUp
    tearDown=test_queue.QueueTest.tearDown
    call=test_queue.QueueTest.call
    def create(self,rid='c'):
        return self.call('POST','/api/councils',{'request_id':rid,'conversation_id':'product-room','brief':brief()})
    def test_council_auth_identity_and_readonly_conversation(self):
        anonymous=self.app.test_client();origin=test_queue.ORIGIN
        self.assertEqual(anonymous.get('/api/councils',base_url=origin).status_code,401)
        self.assertEqual(self.client.post('/api/councils',base_url=origin,json={},headers={'Origin':origin}).status_code,403)
        s=self.create().json;self.assertEqual(self.create().json['id'],s['id'])
        r=self.call('POST','/api/councils',{'request_id':'c','conversation_id':'product-room','brief':brief(scope='Changed')})
        self.assertEqual(r.status_code,409)
        self.assertEqual(self.call('POST','/api/conversations/'+s['conversation_id']+'/messages',{'request_id':'bypass','text':'Bypass','mode':'real'}).status_code,400)
        self.assertEqual(self.call('GET','/api/requests/bypass').status_code,404)
        self.assertEqual(self.call('GET','/api/councils/'+s['id']).json['attempts'],0)
    def test_context_cap_does_not_rollback_known_result_or_dispatch(self):
        s=self.create().json;fake=FixtureAdapter();worker=Worker(self.db,fake)
        worker.tick()
        with patch('context.MAX_CONTEXT_BYTES',1):worker.tick()
        snapshot=self.call('GET','/api/councils/'+s['id']).json
        self.assertEqual(snapshot['state'],'incomplete');self.assertIsNone(snapshot['completion_marker'])
        self.assertEqual(snapshot['completed'],2);self.assertEqual(len(fake.prompts),2)
        self.assertFalse(worker.tick())
    def test_v2_migration_backup_restore_council_no_dispatch(self):
        old=Path(self.temp.name)/'legacy.sqlite3'
        with closing(store.connect(old)) as db:
            db.executescript((store.ROOT/'migrations/001.sql').read_text())
            db.execute('PRAGMA foreign_keys=OFF');db.executescript((store.ROOT/'migrations/002.sql').read_text())
        store.initialize(old)
        copies=list(old.parent.glob('pre-v3-*'));self.assertTrue(copies)
        with closing(store.connect(copies[0])) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],2)
        s=self.create().json;backup=Path(self.temp.name)/'backup.sqlite3';store.backup(self.db,backup)
        with closing(store.connect(backup)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('SELECT attempts FROM council WHERE id=?',(s['id'],)).fetchone()[0],0)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])

    def test_unlabelled_unknown_or_discovery_ruin_cannot_be_averaged_away(self):
        class Unknown(FixtureAdapter):
            def execute(self,prompt,**kwargs):
                result=super().execute(prompt,**kwargs)
                body=json.loads(result['text'])
                if body['round']==1 and body['role']=='qa':
                    body['unknowns']=['U1: missing prerequisite; owner qa; resolve observe acceptance']
                    body['ruin_risk']='likely'
                result['text']=json.dumps(body)
                return result
        s=self.create().json;worker=Worker(self.db,Unknown())
        for _ in range(21):worker.tick()
        result=self.call('GET','/api/councils/'+s['id']).json
        self.assertEqual(result['state'],'completed')
        self.assertEqual(result['report']['status'],'REVISE')
        self.assertTrue(any('unresolved unknown' in b for b in result['handoff']['blockers']))
        self.assertTrue(any('irreversible' in b for b in result['handoff']['blockers']))

    def test_revision_cannot_hide_unknown_council_outcome(self):
        s=self.create().json;worker=Worker(self.db,FixtureAdapter())
        # Stage without dispatch, then inject a crash-like outcome in the durable queue.
        import council
        from queue_worker import enqueue_council
        with closing(store.connect(self.db)) as db,db:
            council.pump(db,enqueue_council)
            db.execute("UPDATE run SET state='needs_reconciliation' WHERE mode='real'")
        worker.tick()
        s=self.call('GET','/api/councils/'+s['id']).json
        response=self.call('POST','/api/councils/'+s['id']+'/revise',{'request_id':'hide-unknown','expected_revision':s['revision_id'],'brief':brief(scope='Changed'),'reason':'Fixture','impacted_roles':['product']})
        self.assertEqual(response.status_code,409)
        self.assertEqual(response.json['error']['code'],'needs_reconciliation')
        self.assertFalse(worker.tick())
        self.assertEqual(self.call('GET','/api/councils/'+s['id']).json['state'],'needs_reconciliation')
