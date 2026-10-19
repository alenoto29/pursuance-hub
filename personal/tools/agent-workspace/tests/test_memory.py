"""Memory lifecycle and actual assembled prompts; no provider calls."""
import hashlib
import json
import sqlite3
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

ORIGIN='http://127.0.0.1:4736'

class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.data=Path(self.temp.name)/'data'
        self.app=create_app(self.data,ORIGIN,runtime_enabled=True); self.client=self.app.test_client()
        self.csrf=self.call('POST','/login',{'token':(self.data/'owner.token').read_text()}).json['csrf']
        self.db=self.data/'workspace.sqlite3'; self.fake=Fake(); self.worker=Worker(self.db,self.fake)
        self.source=self.call('POST','/api/conversations/dm-product/messages',{'request_id':'source','text':'OLD_FACT_191: valore precedente.'}).json['messages'][0]['id']
    def tearDown(self): self.temp.cleanup()
    def call(self,method,path,payload=None):
        return self.client.open(path,method=method,json=payload,base_url=ORIGIN,headers={'Origin':ORIGIN,'X-CSRF-Token':getattr(self,'csrf','')})
    def propose(self,**extra):
        return self.call('POST','/api/memories',{'request_id':'memory','source_message_id':self.source,'conversation_id':'dm-product','text':'OLD_FACT_191',**extra})
    def action(self,m,action,**extra):
        return self.call('POST','/api/memories/'+m['id']+'/'+action,{'expected_version':m['version'],**extra})
    def send(self,rid='q',cid='dm-product'):
        return self.call('POST','/api/conversations/'+cid+'/messages',{'request_id':rid,'text':'Domanda neutra','mode':'real'})
    def raw(self,rid):
        with closing(store.connect(self.db)) as db:return db.execute('SELECT prompt FROM run WHERE request_id=?',(rid,)).fetchone()[0]
    def test_proposal_confirmation_dedup_scope_and_no_dispatch(self):
        m=self.propose().json; self.assertEqual(m['state'],'draft'); self.assertEqual(m['version'],1)
        self.assertEqual(self.propose().json,m);self.assertEqual(self.propose(text='different').status_code,409)
        with closing(store.connect(self.db)) as db:self.assertEqual(store.memory_context(db,'dm-product'),[])
        self.assertEqual(self.action(m,'confirm').status_code,400)
        confirmed=self.action(m,'confirm',confirm=True).json
        self.assertEqual(self.action(m,'confirm',confirm=True).json,confirmed)
        self.assertEqual(confirmed['state'],'confirmed'); self.assertEqual(confirmed['source']['id'],self.source)
        r=self.send().json; raw=self.raw('q'); manifest=r['runs'][0]['manifest']
        self.assertEqual(manifest['memories'][0]['version'],2)
        self.assertEqual(manifest['prompt_sha256'],hashlib.sha256(raw.encode()).hexdigest())
        self.send('private','dm-secretary');self.assertNotIn('OLD_FACT_191',self.raw('private'))
        self.send('group','product-room');self.assertNotIn('OLD_FACT_191',self.raw('group'))
        self.assertEqual(self.fake.prompts,[]);self.worker.tick();self.assertEqual(self.fake.prompts,[raw])
    def test_correction_excludes_source_and_derived_history_then_reconfirm(self):
        m=self.action(self.propose().json,'confirm',confirm=True).json
        self.send('old'); self.worker.tick()
        corrected=self.action(m,'correct',text='NEW_FACT_918').json
        self.assertEqual(corrected['state'],'draft');self.assertEqual(corrected['version'],3)
        self.assertEqual(self.action(m,'correct',text='NEW_FACT_918').json,corrected)
        self.assertEqual(self.action(m,'correct',text='wrong').status_code,409)
        r=self.send('draft').json; raw=self.raw('draft')
        self.assertNotIn('OLD_FACT_191',raw);self.assertNotIn('NEW_FACT_918',raw)
        self.assertIn(self.source,r['runs'][0]['manifest']['history_omissions']['message_ids'])
        m=self.action(corrected,'confirm',confirm=True).json
        r=self.send('new').json;raw=self.raw('new')
        self.assertNotIn('OLD_FACT_191',raw); self.assertIn('NEW_FACT_918',raw)
        self.assertEqual(r['runs'][0]['manifest']['memories'][0]['version'],4)
        self.assertIn('OLD_FACT_191',self.raw('old')) # Evidence never rewritten.
    def test_delete_tombstone_excludes_future_prompts_and_preserves_versions(self):
        m=self.action(self.propose().json,'confirm',confirm=True).json
        self.send('old'); self.worker.tick(); deleted=self.action(m,'delete').json
        self.assertEqual(deleted['state'],'deleted');self.assertEqual(deleted['text'],'')
        self.assertEqual(self.action(m,'delete').json,deleted)
        self.assertEqual(self.action(deleted,'confirm',confirm=True).status_code,409)
        r=self.send('after').json;self.assertNotIn('OLD_FACT_191',self.raw('after'));self.assertEqual(r['runs'][0]['manifest']['memories'],[])
        self.assertEqual(deleted['revisions'][0]['text'],'OLD_FACT_191')
        self.assertIn('OLD_FACT_191',self.call('GET','/api/conversations/dm-product/messages').json['messages'][0]['text'])
    def test_queued_running_unknown_never_replayed_or_cleared(self):
        m=self.action(self.propose().json,'confirm',confirm=True).json
        self.send('queued');self.action(m,'correct',text='new')
        self.worker.tick();self.assertEqual(self.fake.prompts,[])
        self.assertEqual(self.call('GET','/api/requests/queued').json['runs'][0]['error'],'context_changed')
        run=self.send('active').json['runs'][0]
        with closing(store.connect(self.db)) as db,db:db.execute("UPDATE run SET state='running' WHERE id=?",(run['id'],))
        m=self.call('GET','/api/memories?conversation_id=dm-product').json['memories'][0]
        self.action(m,'delete');self.assertEqual(self.call('GET','/api/requests/active').json['runs'][0]['state'],'cancel_requested')
        self.worker.recover();self.send('later');self.assertFalse(self.worker.tick())
        self.assertEqual(self.call('GET','/api/requests/active').json['runs'][0]['state'],'needs_reconciliation')
        self.assertEqual(self.fake.prompts,[])
    def test_late_reply_from_old_scope_and_transitive_derivatives_excluded(self):
        m=self.action(self.propose().json,'confirm',confirm=True).json
        self.send('late')
        self.action(m,'delete')
        with closing(store.connect(self.db)) as db,db:
            mid=store.uid()
            parent=db.execute("SELECT id FROM message WHERE request_id='late' AND author IS NULL").fetchone()[0]
            db.execute("INSERT INTO message(id,conversation_id,author,text,reply_to,request_id,mode,created_at) VALUES (?,'dm-product','product','OLD_FACT_191 late',?,'late','real',?)",(mid,parent,store.now()))
            db.execute("UPDATE run SET state='completed',message_id=? WHERE request_id='late'",(mid,))
        self.send('after');self.assertNotIn('OLD_FACT_191',self.raw('after'))
    def test_invalid_scope_inputs_security_and_cap(self):
        for extra in [{'source_message_id':'missing'},{'conversation_id':'product-room'},{'text':''},{'text':'x'*8001},{'request_id':[]},{'conversation_id':[]}]:
            self.assertEqual(self.propose(**extra).status_code,400)
        m=self.propose().json
        for action in ['correct','confirm','delete']:
            path='/api/memories/'+m['id']+'/'+action
            self.assertEqual(self.app.test_client().post(path,base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,401)
            self.assertEqual(self.client.post(path,base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,403)
            self.assertEqual(self.client.post(path,base_url=ORIGIN,json={},headers={'Origin':'https://evil.test','X-CSRF-Token':self.csrf}).status_code,403)
        self.action(m,'confirm',confirm=True)
        with patch('context.MAX_CONTEXT_BYTES',1):self.assertEqual(self.send().status_code,413)
        self.assertEqual(self.call('GET','/api/requests/q').status_code,404)
    def test_restart_migration_backup_restore_and_immutable_revisions(self):
        m=self.action(self.propose().json,'confirm',confirm=True).json
        self.action(m,'correct',text='new')
        copy=Path(self.temp.name)/'backup.sqlite3';store.backup(self.db,copy)
        create_app(self.data,ORIGIN,runtime_enabled=True)
        with closing(store.connect(copy)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
            self.assertEqual(db.execute('SELECT count(*) FROM memory_revision').fetchone()[0],3)
            self.assertEqual(db.execute('SELECT count(*) FROM memory_exclusion').fetchone()[0],1)
            with self.assertRaises(sqlite3.IntegrityError):db.execute("UPDATE memory_revision SET text='poison'")
        legacy=Path(self.temp.name)/'legacy.sqlite3'
        with closing(store.connect(legacy)) as db:
            for n in range(1,5):db.executescript((store.ROOT/f'migrations/{n:03}.sql').read_text())
        store.initialize(legacy)
        with closing(store.connect(next(legacy.parent.glob('pre-v5-*')))) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],4)
        self.assertEqual(self.fake.prompts,[])

if __name__=='__main__':unittest.main()
