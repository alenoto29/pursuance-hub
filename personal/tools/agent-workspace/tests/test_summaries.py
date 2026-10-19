"""Extractive coverage, cap and withdrawn-source regression; no provider calls."""
import json
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker
from test_queue import Fake

ORIGIN='http://127.0.0.1:4736'
class SummaryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.data=Path(self.temp.name)/'data'
        self.app=create_app(self.data,ORIGIN,runtime_enabled=True);self.client=self.app.test_client()
        self.csrf=self.call('POST','/login',{'token':(self.data/'owner.token').read_text()}).json['csrf']
        self.db=self.data/'workspace.sqlite3';self.fake=Fake();self.worker=Worker(self.db,self.fake)
    def tearDown(self):self.temp.cleanup()
    def call(self,method,path,payload=None):
        return self.client.open(path,method=method,json=payload,base_url=ORIGIN,headers={'Origin':ORIGIN,'X-CSRF-Token':getattr(self,'csrf','')})
    def history(self,n=24,text='Neutro'):
        for i in range(n):self.call('POST','/api/conversations/dm-product/messages',{'request_id':f'h{i}','text':text+str(i)})
    def generate(self,rid='summary',cid='dm-product'):
        return self.call('POST','/api/conversations/'+cid+'/summaries',{'request_id':rid})
    def send(self,rid='real',cid='dm-product'):
        return self.call('POST','/api/conversations/'+cid+'/messages',{'request_id':rid,'text':'Domanda neutra','mode':'real'})
    def prompt(self,rid):
        with closing(store.connect(self.db)) as db:return db.execute('SELECT prompt FROM run WHERE request_id=?',(rid,)).fetchone()[0]
    def test_coverage_hashes_dedup_omissions_and_manifest(self):
        self.history();s=self.generate();self.assertEqual(s.status_code,201);s=s.json
        self.assertEqual(self.generate().json,s);self.assertEqual(len(s['covered_message_ids']),12)
        self.assertEqual(len(s['omitted_message_ids']),28);self.assertEqual(len(s['retained_message_ids']),8)
        self.assertEqual(self.generate(cid='dm-ux').status_code,409)
        r=self.send().json;manifest=r['runs'][0]['manifest'];data=json.loads(self.prompt('real'))['authorized_data']
        self.assertEqual(manifest['summary_id'],s['id']);self.assertEqual(len(data['history']),8)
        self.assertEqual(set(manifest['history_ids']),set(s['retained_message_ids']))
        self.worker.tick();self.assertEqual(len(self.fake.prompts),1)
        self.assertEqual(self.fake.prompts[0],self.prompt('real'))
        self.assertTrue(all(len(e['source_sha256'])==64 for e in s['excerpts']))
    def test_cap_fail_then_explicit_summary_recovers_without_silent_truncation(self):
        self.history(35,'x'*4000)
        self.assertEqual(self.send().status_code,413)
        self.assertEqual(self.fake.prompts,[])
        s=self.generate().json;self.assertGreater(len(s['omitted_message_ids']),0)
        self.assertTrue(any(e['partial'] for e in s['excerpts']))
        self.assertEqual(self.send('bounded').status_code,201)
        self.assertLess(len(self.prompt('bounded').encode()),96000)
    def test_memory_correction_delete_invalidates_and_refresh_excludes_fact(self):
        self.history(12,'OLD_SENTINEL_711')
        source=self.call('GET','/api/conversations/dm-product/messages').json['messages'][0]['id']
        m=self.call('POST','/api/memories',{'request_id':'m','source_message_id':source,'conversation_id':'dm-product','text':'OLD_SENTINEL_711'}).json
        m=self.call('POST','/api/memories/'+m['id']+'/confirm',{'expected_version':1,'confirm':True}).json
        first=self.generate().json
        self.send('queued')
        m=self.call('POST','/api/memories/'+m['id']+'/correct',{'expected_version':m['version'],'text':'NEW_SENTINEL_911'}).json
        self.assertEqual(self.call('GET','/api/conversations/dm-product/summaries').json['summaries'][0]['state'],'stale')
        self.worker.tick();self.assertEqual(self.fake.prompts,[])
        self.generate('corrected');self.send('after')
        self.assertNotIn('OLD_SENTINEL_711',self.prompt('after'))
        self.call('POST','/api/memories/'+m['id']+'/delete',{'expected_version':m['version']})
        s=self.generate('deleted').json;self.assertEqual(s['excerpts'],[])
        self.send('removed');self.assertNotIn('NEW_SENTINEL_911',self.prompt('removed'))
        self.assertNotIn('OLD_SENTINEL_711',self.prompt('removed'))
    def test_revoked_share_and_derivatives_excluded_on_refresh(self):
        source=self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'source','text':'SECRET_SHARED_918'}).json['messages'][0]['id']
        p=self.call('POST','/api/projects',{'name':'Test','brief':'Neutral','conversations':['dm-product']}).json['id']
        share=self.call('POST','/api/shares/preview',{'request_id':'s','source_message_id':source,'excerpt':'SECRET_SHARED_918','destination_kind':'project','destination_id':p}).json['id']
        self.call('POST','/api/shares/'+share+'/confirm',{'confirm':True})
        self.send('shared')
        with closing(store.connect(self.db)) as db,db:
            run=db.execute("SELECT * FROM run WHERE request_id='shared'").fetchone();mid=store.uid()
            db.execute("INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,'dm-product','product','SECRET_SHARED_918','shared','real',?)",(mid,store.now()))
            db.execute("UPDATE run SET state='completed',message_id=? WHERE id=?",(mid,run['id']))
        self.generate('before-revoke')
        self.call('POST','/api/shares/'+share+'/revoke',{})
        self.generate('after-revoke');self.send('private-after')
        self.assertNotIn('SECRET_SHARED_918',self.prompt('private-after'))
        self.send('secretary','dm-secretary');self.assertNotIn('SECRET_SHARED_918',self.prompt('secretary'))
    def test_empty_summary_restart_backup_schema_and_auth(self):
        s=self.generate().json;self.assertEqual(s['excerpts'],[]);self.assertEqual(s['retained_message_ids'],[])
        self.assertEqual(self.generate(rid=[]).status_code,400)
        path='/api/conversations/dm-product/summaries'
        self.assertEqual(self.app.test_client().get(path,base_url=ORIGIN).status_code,401)
        self.assertEqual(self.client.post(path,base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,403)
        copy=Path(self.temp.name)/'copy.sqlite3';store.backup(self.db,copy)
        create_app(self.data,ORIGIN)
        with closing(store.connect(copy)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(store.summary_context(db,'dm-product')['id'],s['id'])
        self.assertEqual(self.fake.prompts,[])

if __name__=='__main__':unittest.main()
