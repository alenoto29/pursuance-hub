"""Owner-authorized legacy text-only abandonment; no live provider calls."""
import json
import unittest
from contextlib import closing
import store
import council
from queue_worker import Worker, enqueue_council
import test_queue
import test_council
from test_council import brief

class OwnerArchiveTest(unittest.TestCase):
    setUp = test_queue.QueueTest.setUp
    tearDown = test_queue.QueueTest.tearDown
    call = test_queue.QueueTest.call
    send = test_queue.QueueTest.send

    def legacy(self):
        run = self.send().json['runs'][0]
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='failed',error='provider_error' WHERE id=?", (run['id'],))
            db.execute("INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)",
                       (run['id'], 'failed', store.encoded({'submitted': True, 'local_process_stopped': True, 'exit_code': -15}), store.now()))
        return run['id']

    def payload(self):
        return {'reason': 'Owner rinuncia al risultato; conserva storico e autorizza nuovo test.',
                'acknowledge_remote_unknown': True, 'allow_new_work': True}

    def test_authenticated_append_only_archive_deduplicated_and_new_work_allowed(self):
        rid = self.legacy()
        with closing(store.connect(self.db)) as db:
            before = dict(db.execute('SELECT * FROM run WHERE id=?', (rid,)).fetchone())
            events = [dict(x) for x in db.execute('SELECT * FROM run_event WHERE run_id=?', (rid,))]
            self.assertTrue(store.remote_outcome_unknown(db))
        path = '/api/runs/'+rid+'/archive-unknown'
        result = self.call('POST', path, self.payload())
        self.assertEqual(result.status_code, 200)
        archive = result.json['archive']
        self.assertEqual(archive['remote_outcome'], 'unknown')
        self.assertFalse(archive['remote_cancel_verified'])
        self.assertFalse(archive['replayed'])
        self.assertEqual(self.call('POST', path, self.payload()).json, result.json)
        with closing(store.connect(self.db)) as db:
            self.assertFalse(store.remote_outcome_unknown(db))
            self.assertEqual(dict(db.execute('SELECT * FROM run WHERE id=?', (rid,)).fetchone()), before)
            after = [dict(x) for x in db.execute('SELECT * FROM run_event WHERE run_id=? ORDER BY seq', (rid,))]
            self.assertEqual(after[:-1], events)
            self.assertEqual(after[-1]['kind'], 'owner_abandoned_unknown')
        self.assertTrue(self.call('GET','/api/requests/q').json['runs'][0]['unknown_archive'])
        self.send('new-authorized-work', 'dm-ux')
        self.assertTrue(self.worker.tick())
        self.assertEqual(len(self.fake.prompts), 1)
        self.assertEqual(self.call('GET','/api/requests/q').json['runs'][0]['state'], 'failed')

    def test_auth_csrf_explicit_ack_and_reason_required(self):
        rid = self.legacy();path = '/api/runs/'+rid+'/archive-unknown'
        self.assertEqual(self.app.test_client().post(path,base_url='http://127.0.0.1:4736',json=self.payload(),headers={'Origin':'http://127.0.0.1:4736'}).status_code,401)
        self.assertEqual(self.client.post(path,base_url='http://127.0.0.1:4736',json=self.payload(),headers={'Origin':'http://127.0.0.1:4736'}).status_code,403)
        for key in self.payload():
            payload = self.payload();payload.pop(key)
            self.assertEqual(self.call('POST',path,payload).status_code,409)
        with closing(store.connect(self.db)) as db:self.assertTrue(store.remote_outcome_unknown(db))

    def test_active_tool_unknown_and_missing_stop_evidence_cannot_archive(self):
        rid = self.legacy();path = '/api/runs/'+rid+'/archive-unknown'
        with closing(store.connect(self.db)) as db, db:
            original = db.execute('SELECT manifest FROM run WHERE id=?',(rid,)).fetchone()[0]
            manifest = json.loads(original);manifest['tools']=['shell']
            db.execute('UPDATE run SET manifest=? WHERE id=?',(store.encoded(manifest),rid))
        self.assertEqual(self.call('POST',path,self.payload()).status_code,409)
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET manifest=?,state='needs_reconciliation' WHERE id=?",(original,rid))
        self.assertEqual(self.call('POST',path,self.payload()).status_code,409)
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='failed' WHERE id=?",(rid,))
            db.execute("UPDATE run_event SET data=? WHERE run_id=? AND kind='failed'",(store.encoded({'submitted':True}),rid))
        self.assertEqual(self.call('POST',path,self.payload()).status_code,409)

    def test_exact_owner_stop_receipt_releases_only_that_run(self):
        rid = self.legacy();path = '/api/runs/'+rid+'/archive-unknown'
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='needs_reconciliation',error='local_stop_remote_unknown',cancel_requested=1 WHERE id=?",(rid,))
            db.execute("UPDATE run_event SET kind='needs_reconciliation',data=? WHERE run_id=? AND kind='failed'",
                (store.encoded({'submitted':True,'local_process_stopped':True,'error':'local_stop_remote_unknown'}),rid))
        # No implicit release without confirmation of the exact run ID.
        self.assertEqual(self.call('POST',path,self.payload()).status_code,409)
        self.assertEqual(self.call('POST',path,{**self.payload(),'confirm_run_id':'another-run'}).status_code,409)
        self.assertEqual(self.call('POST',path,{**self.payload(),'confirm_run_id':rid}).status_code,200)
        self.assertEqual(self.call('POST','/api/runs/'+rid+'/reconcile',{}).status_code,200)
        with closing(store.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM run_event WHERE run_id=? AND kind='reconcile'",(rid,)).fetchone()[0],0)
            self.assertFalse(store.runtime_dispatch_blocker(db))
            self.assertEqual(db.execute('SELECT state FROM run WHERE id=?',(rid,)).fetchone()[0],'needs_reconciliation')
        other = self.send('unrelated-unknown','dm-ux').json['runs'][0]['id']
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='needs_reconciliation' WHERE id=?",(other,))
            self.assertTrue(store.runtime_dispatch_blocker(db))
        self.assertFalse(self.worker.tick())
        self.assertEqual(self.fake.prompts,[])
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='cancelled' WHERE id=?",(other,))
        self.send('fresh-owner-work','dm-tech')
        self.assertTrue(self.worker.tick())
        self.assertEqual(len(self.fake.prompts),1)
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET partial_text='modified' WHERE id=?",(rid,))
            self.assertTrue(store.runtime_dispatch_blocker(db))

    def test_changed_evidence_and_another_unknown_still_block(self):
        rid = self.legacy()
        self.assertEqual(self.call('POST','/api/runs/'+rid+'/archive-unknown',self.payload()).status_code,200)
        other = self.send('another-unknown','dm-ux').json['runs'][0]['id']
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='needs_reconciliation' WHERE id=?",(other,))
            self.assertTrue(store.remote_outcome_unknown(db))
            db.execute("UPDATE run SET state='failed',error='test' WHERE id=?",(other,))
            self.assertFalse(store.remote_outcome_unknown(db))
            db.execute("UPDATE run SET partial_text='changed evidence' WHERE id=?",(rid,))
            self.assertIsNone(store.unknown_archive(db,rid))
            self.assertTrue(store.remote_outcome_unknown(db))

class ArchivedCouncilTest(unittest.TestCase):
    setUp = test_council.CouncilTest.setUp
    tearDown = test_council.CouncilTest.tearDown

    def test_original_council_frozen_no_replay_but_unrelated_council_can_enqueue(self):
        council.pump(self.db,enqueue_council)
        card = next(x for x in council.get(self.db,self.cid)['cards'] if x['run_id'])
        rid = card['run_id']
        self.db.execute("UPDATE run SET state='failed',error='provider_error' WHERE id=?",(rid,))
        self.db.execute("INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)",(rid,'failed',store.encoded({'submitted':True,'local_process_stopped':True}),store.now()))
        original = dict(self.db.execute('SELECT * FROM council WHERE id=?',(self.cid,)).fetchone())
        store.abandon_legacy_unknown(self.db,rid,'Owner archives old result',True,True)
        snapshot = council.get(self.db,self.cid)
        self.assertEqual(snapshot['state'],'archived_unknown')
        for action,payload in [(council.revise,{'request_id':'do-not-revise'}),(council.answer,{'request_id':'do-not-answer'})]:
            with self.assertRaises(council.Error) as error:action(self.db,self.cid,payload)
            self.assertEqual(error.exception.code,'archived_unknown')
        council.stop(self.db,self.cid)
        council.pump(self.db,enqueue_council)
        self.assertEqual(dict(self.db.execute('SELECT * FROM council WHERE id=?',(self.cid,)).fetchone()),original)
        self.assertEqual(self.db.execute('SELECT count(*) FROM run').fetchone()[0],1)
        new = council.create(self.db,{'request_id':'new-owner-test','conversation_id':'product-room','brief':brief(objective='A new independent test')})
        council.pump(self.db,enqueue_council)
        self.assertEqual(self.db.execute('SELECT count(*) FROM run').fetchone()[0],2)
        self.assertNotEqual(new['id'],self.cid)
