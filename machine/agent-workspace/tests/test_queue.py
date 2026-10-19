"""Durability/context invariants. Fake transports are explicitly not provider evidence."""
import json
import sqlite3
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker

ORIGIN = 'http://127.0.0.1:4736'

class Fake:
    def __init__(self): self.prompts=[]
    def execute(self,prompt,on_event,stop_event,timeout):
        self.prompts.append(prompt)
        on_event('thread.started',{'provider_thread_id':'fixture-thread'})
        return {'state':'completed','text':'Risposta fixture trasporto, non reale.','usage':{'input_tokens':1},'provider_thread_id':'fixture-thread'}

class QueueTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.data=Path(self.temp.name)/'data'
        self.app=create_app(self.data,ORIGIN,runtime_enabled=True);self.client=self.app.test_client()
        self.csrf=self.call('POST','/login',{'token':(self.data/'owner.token').read_text()}).json['csrf']
        self.db=self.data/'workspace.sqlite3';self.fake=Fake();self.worker=Worker(self.db,self.fake)
    def tearDown(self):self.temp.cleanup()
    def call(self,method,path,payload=None):
        return self.client.open(path,method=method,base_url=ORIGIN,json=payload,headers={'Origin':ORIGIN,'X-CSRF-Token':getattr(self,'csrf','')})
    def send(self,rid='q',cid='dm-product',**kw):
        return self.call('POST','/api/conversations/'+cid+'/messages',{'request_id':rid,'text':'Domanda neutra','mode':'real',**kw})
    def test_durable_queue_dedup_and_manifest_actual_dispatch(self):
        first=self.send().json;run=first['runs'][0]
        self.assertEqual(run['state'],'queued');self.assertEqual(self.fake.prompts,[])
        self.assertEqual(self.send().json,first)
        self.assertEqual(self.send(text='Diverso').status_code,409)
        self.worker.recover();self.worker.tick();self.worker.tick()
        self.assertEqual(len(self.fake.prompts),1)
        actual=self.fake.prompts[0];manifest=run['manifest']
        import hashlib
        self.assertEqual(hashlib.sha256(actual.encode()).hexdigest(),manifest['prompt_sha256'])
        self.assertTrue(any('/knowledge/product.md' in p['path'] for p in manifest['loaded']))
        self.assertEqual(self.call('GET','/api/requests/q').json['runs'][0]['state'],'completed')
        self.assertEqual(len(self.call('GET','/api/requests/q').json['messages']),2)
    def test_crash_unknown_never_replayed_and_queue_blocks(self):
        first=self.send().json
        with closing(store.connect(self.db)) as db,db:db.execute("UPDATE run SET state='running' WHERE id=?",(first['runs'][0]['id'],))
        self.worker.recover();self.send('later','dm-ux');self.assertFalse(self.worker.tick())
        r=self.call('POST','/api/runs/'+first['runs'][0]['id']+'/reconcile',{}).json
        self.assertEqual(r['runs'][0]['state'],'needs_reconciliation');self.assertEqual(self.fake.prompts,[])
    def test_legacy_collapsed_error_blocks_without_rewriting_history(self):
        from operational_tasks import TaskWorker
        first = self.send().json['runs'][0]
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run SET state='failed',error='provider_error' WHERE id=?", (first['id'],))
            db.execute("INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)",
                       (first['id'], 'failed', store.encoded({'submitted': True, 'error': 'provider_error', 'exit_code': -15}), store.now()))
        self.send('later', 'dm-ux')
        self.assertFalse(self.worker.tick())
        self.assertFalse(TaskWorker(self.db).tick())
        self.assertEqual(self.fake.prompts, [])
        with closing(store.connect(self.db)) as db:
            self.assertTrue(store.remote_outcome_unknown(db))
            self.assertEqual(db.execute('SELECT state FROM run WHERE id=?', (first['id'],)).fetchone()[0], 'failed')
        # A new explicitly terminal failure is distinct from legacy collapsed events.
        with closing(store.connect(self.db)) as db, db:
            db.execute("UPDATE run_event SET data=? WHERE run_id=? AND kind='failed'",
                       (store.encoded({'submitted': True, 'terminal_event': 'turn.failed'}), first['id']))
            self.assertFalse(store.remote_outcome_unknown(db))
        self.assertTrue(self.worker.tick())
        self.assertEqual(len(self.fake.prompts), 1)

    def test_private_context_group_tools_caps_and_brief_revocation(self):
        self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'PRIVATE_SENTINEL_P3'})
        p={'name':'Neutro','brief':'Brief fixture','conversations':['dm-product']}
        pid=self.call('POST','/api/projects',p).json['id'];r=self.send().json
        with closing(store.connect(self.db)) as db:
            prompt=db.execute('SELECT prompt FROM run WHERE id=?',(r['runs'][0]['id'],)).fetchone()[0]
        self.assertNotIn('PRIVATE_SENTINEL_P3',prompt)
        self.assertEqual(self.send('group','product-room').status_code,201)
        group=self.call('GET','/api/requests/group').json['runs'][0]
        self.call('POST','/api/runs/'+group['id']+'/cancel',{})
        self.assertEqual(self.send('tools',tools=['shell']).status_code,400)
        self.call('PUT','/api/projects/'+pid,{**p,'brief':'Changed','expected_revision':1,'conversations':[]})
        self.assertTrue(self.call('GET','/api/requests/q').json['runs'][0]['context_stale'])
        self.worker.tick();self.assertEqual(self.fake.prompts,[])
        self.assertEqual(self.call('GET','/api/requests/q').json['runs'][0]['error'],'context_changed')
        with patch('context.MAX_CONTEXT_BYTES',1): self.assertEqual(self.send('oversize').status_code,413)
        self.assertEqual(self.call('GET','/api/requests/oversize').status_code,404)
    def test_queued_cancel_confirmed_before_dispatch(self):
        run=self.send().json['runs'][0]
        self.call('POST','/api/runs/'+run['id']+'/cancel',{})
        self.assertFalse(self.worker.tick());self.assertEqual(self.fake.prompts,[])
        self.assertEqual(self.call('GET','/api/requests/q').json['runs'][0]['state'],'cancelled')
    def test_actual_oversize_context_rejected_without_acceptance(self):
        for i in range(4):
            self.assertEqual(self.call('POST','/api/projects',{'name':'Fixture '+str(i),'brief':'x'*24000,'conversations':['dm-product']}).status_code,200)
        r=self.send('large')
        self.assertEqual(r.status_code,413);self.assertEqual(r.json['error']['code'],'context_limit')
        self.assertEqual(self.call('GET','/api/requests/large').status_code,404)
        self.assertFalse(self.worker.tick())
    def test_cancel_and_reconcile_enforce_auth_and_csrf(self):
        run=self.send().json['runs'][0]
        anonymous=self.app.test_client()
        for action in ['cancel','reconcile']:
            path='/api/runs/'+run['id']+'/'+action
            self.assertEqual(anonymous.post(path,base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,401)
            self.assertEqual(self.client.post(path,base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,403)
        self.assertEqual(self.call('GET','/api/requests/q').json['runs'][0]['state'],'queued')
    def test_close_keeps_lock_until_worker_really_stops(self):
        from unittest.mock import Mock
        self.worker.acquire()
        self.worker.thread=Mock();self.worker.thread.is_alive.return_value=True
        self.worker.close()
        self.assertFalse(self.worker.lock.closed)
        with self.assertRaises(RuntimeError):Worker(self.db,Fake()).acquire()
        self.worker.thread.is_alive.return_value=False;self.worker.close()
        self.assertTrue(self.worker.lock.closed)
    def test_cancel_active_and_partial_never_final(self):
        owner=self
        class Slow:
            def execute(self,prompt,on_event,stop_event,timeout):
                on_event('partial',{'text':'Fixture incompleta'})
                run=owner.call('GET','/api/requests/q').json['runs'][0]
                owner.assertEqual(run['partial_text'],'Fixture incompleta')
                owner.call('POST','/api/runs/'+run['id']+'/cancel',{})
                owner.assertTrue(stop_event.wait(2))
                return {'state':'needs_reconciliation','text':'Fixture incompleta','error':'stop_requested'}
        self.send();Worker(self.db,Slow()).tick()
        r=self.call('GET','/api/requests/q').json
        self.assertEqual(r['runs'][0]['state'],'needs_reconciliation');self.assertEqual(len(r['messages']),1)
    def test_migrate_v1_backup_integrity_and_lock(self):
        old=Path(self.temp.name)/'old.sqlite3'
        with closing(store.connect(old)) as db:db.executescript((store.ROOT/'migrations/001.sql').read_text())
        store.initialize(old)
        self.assertTrue(list(old.parent.glob('pre-v2-*')))
        with closing(store.connect(old)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
        self.worker.acquire()
        try:
            with self.assertRaises(RuntimeError):Worker(self.db,Fake()).acquire()
        finally:self.worker.close()

if __name__=='__main__': unittest.main()
