"""Owner inbox lifecycle, dates, source isolation and migration. Zero provider calls."""
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import store
from app import create_app

ORIGIN='http://127.0.0.1:4736'
class InboxTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.data=Path(self.tmp.name)/'data'
        self.app=create_app(self.data,ORIGIN,runtime_enabled=True);self.client=self.app.test_client()
        self.csrf=self.call('POST','/login',{'token':(self.data/'owner.token').read_text()}).json['csrf']
        self.db=self.data/'workspace.sqlite3'
        self.source=self.call('POST','/api/conversations/dm-secretary/messages',{'request_id':'s','text':'Proposta neutra, verifica ancora aperta.'}).json['messages'][0]
    def tearDown(self):self.tmp.cleanup()
    def call(self,method,path,payload=None):
        return self.client.open(path,method=method,json=payload,base_url=ORIGIN,headers={'Origin':ORIGIN,'X-CSRF-Token':getattr(self,'csrf','')})
    def propose(self,**extra):
        return self.call('POST','/api/inbox',{'request_id':'item','source_message_id':self.source['id'],'text':'Verificare duplicati','kind':'pending',**extra})
    def test_explicit_states_dedup_version_and_no_dispatch(self):
        self.assertEqual(self.call('GET','/api/inbox').json['items'],[])
        item=self.propose();self.assertEqual(item.status_code,201);item=item.json
        self.assertEqual(item['state'],'proposed');self.assertIsNone(item['due_at'])
        self.assertEqual(self.propose().json,item);self.assertEqual(self.propose(text='diverso').status_code,409)
        path='/api/inbox/'+item['id']+'/state'
        self.assertEqual(self.call('POST',path,{'expected_version':1,'state':'completed','confirm':True}).status_code,409)
        self.assertEqual(self.call('POST',path,{'expected_version':1,'state':'confirmed'}).status_code,400)
        p={'expected_version':1,'state':'confirmed','confirm':True}
        confirmed=self.call('POST',path,p).json;self.assertEqual(confirmed['state'],'confirmed')
        self.assertEqual(self.call('POST',path,p).json,confirmed)
        completed=self.call('POST',path,{'expected_version':2,'state':'completed','confirm':True}).json
        self.assertEqual(completed['state'],'completed')
        self.assertEqual(self.call('POST',path,p).status_code,409)
        with closing(store.connect(self.db)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM request').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT count(*) FROM memory').fetchone()[0],0)
        self.assertEqual(self.call('GET','/api/messages/'+self.source['id']).json['text'],self.source['text'])
    def test_explicit_dates_dst_and_invalid_inputs(self):
        r=self.propose(due_at='2026-10-20T15:00:00+02:00',timezone='Europe/Madrid').json
        self.assertEqual(r['due_at'],'2026-10-20T13:00:00+00:00')
        for extra in [{'due_at':'2026-10-20T15:00:00','timezone':'Europe/Madrid'},
                      {'due_at':'2026-12-20T15:00:00+02:00','timezone':'Europe/Madrid'},
                      {'due_at':'2026-03-29T02:30:00+01:00','timezone':'Europe/Madrid'},
                      {'due_at':'bad','timezone':'No/Such'}, {'timezone':'Europe/Madrid'},
                      {'kind':[]},{'text':''},{'request_id':[]},{'source_message_id':'missing'}]:
            self.assertIn(self.propose(**{'request_id':'bad',**extra}).status_code,[400,404])
        self.assertEqual(self.propose(request_id='winter',due_at='2026-12-20T15:00:00+01:00',timezone='Europe/Madrid').status_code,201)
    def test_recap_sources_revocation_correction_and_private_ids(self):
        private=self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'PRIVATE_INBOX_917'}).json['messages'][0]
        project=self.call('POST','/api/projects',{'name':'Neutral','brief':'Neutral','conversations':['dm-secretary']}).json['id']
        share=self.call('POST','/api/shares/preview',{'request_id':'share','source_message_id':private['id'],'excerpt':'PRIVATE_INBOX_917','destination_kind':'project','destination_id':project}).json
        self.call('POST','/api/shares/'+share['id']+'/confirm',{'confirm':True})
        m=self.call('POST','/api/memories',{'request_id':'mem','conversation_id':'dm-secretary','source_message_id':self.source['id'],'text':'Memoria neutra'}).json
        m=self.call('POST','/api/memories/'+m['id']+'/confirm',{'expected_version':1,'confirm':True}).json
        recap=self.call('POST','/api/secretary/scan',{'request_id':'recap'}).json
        run=recap['runs'][0];mid=store.uid()
        with closing(store.connect(self.db)) as db,db:
            db.execute("INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,'dm-secretary','secretary','Recap fixture','recap','real',?)",(mid,store.now()))
            db.execute("UPDATE run SET state='completed',message_id=? WHERE id=?",(mid,run['id']))
        sources=self.call('GET','/api/messages/'+mid+'/sources').json['sources']
        self.assertNotIn(private['id'],[s['source_id'] for s in sources])
        self.assertIn(share['id'],[s['source_id'] for s in sources])
        self.call('POST','/api/shares/'+share['id']+'/revoke',{})
        self.call('POST','/api/memories/'+m['id']+'/correct',{'expected_version':m['version'],'text':'Nuova memoria'})
        sources=self.call('GET','/api/messages/'+mid+'/sources').json['sources']
        self.assertTrue(next(s for s in sources if s['source_id']==share['id'])['unavailable'])
        self.assertTrue(next(s for s in sources if s['source_id']==m['id'])['unavailable'])
        self.assertNotIn('PRIVATE_INBOX_917',json.dumps(sources))
    def test_v6_migration_backup_restart_restore_and_access(self):
        self.propose()
        fresh=Path(self.tmp.name)/'v6.sqlite3'
        with closing(store.connect(fresh)) as db:
            for version in range(1,7):db.executescript((store.ROOT/f'migrations/{version:03}.sql').read_text())
        store.initialize(fresh)
        copies=list(fresh.parent.glob('pre-v7-*'));self.assertEqual(len(copies),1)
        with closing(store.connect(copies[0])) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],6)
        copy=Path(self.tmp.name)/'copy.sqlite3';store.backup(self.db,copy)
        restored=Path(self.tmp.name)/'restored';restored.mkdir()
        store.backup(copy,restored/'workspace.sqlite3')
        create_app(restored,ORIGIN)
        create_app(self.data,ORIGIN)
        self.assertEqual(len(self.call('GET','/api/inbox').json['items']),1)
        for path in ['/api/inbox','/api/messages/'+self.source['id'],'/api/messages/'+self.source['id']+'/sources']:
            self.assertEqual(self.app.test_client().get(path,base_url=ORIGIN).status_code,401)
        self.assertEqual(self.client.post('/api/inbox',base_url=ORIGIN,json={},headers={'Origin':ORIGIN}).status_code,403)
        with closing(store.connect(copy)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])

if __name__=='__main__':unittest.main()
