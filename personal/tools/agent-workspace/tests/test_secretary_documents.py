"""Deterministic secretary documents, source consent and exact council state. No provider."""
import json
import sys
import unittest
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_inbox
import store
from queue_worker import Worker
from test_council import brief,FixtureAdapter

class SecretaryDocumentsTest(unittest.TestCase):
    setUp=test_inbox.InboxTest.setUp
    tearDown=test_inbox.InboxTest.tearDown
    call=test_inbox.InboxTest.call
    def sources(self):
        private=self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'NEVER_SHARED_771'}).json['messages'][0]
        source=self.call('POST','/api/conversations/dm-product/messages',{'request_id':'source','text':'Explicit excerpt only. PRIVATE_TAIL_182'}).json['messages'][0]
        project=self.call('POST','/api/projects',{'name':'Neutral','brief':'Brief autorizzato','conversations':['dm-secretary']}).json['id']
        share=self.call('POST','/api/shares/preview',{'request_id':'share','source_message_id':source['id'],'excerpt':'Explicit excerpt only.','destination_kind':'project','destination_id':project}).json
        self.call('POST','/api/shares/'+share['id']+'/confirm',{'confirm':True})
        return project,share
    def test_preparation_sources_selection_dedup_revoke_and_no_automatic_council(self):
        project,share=self.sources()
        sources=self.call('GET','/api/secretary/preparations').json['sources'];self.assertEqual(len(sources),2)
        p={'request_id':'prep','objective':'Nota neutra','source_ids':[share['id']]}
        r=self.call('POST','/api/secretary/preparations',p);self.assertEqual(r.status_code,201)
        doc=r.json;self.assertEqual(doc['state'],'active');self.assertNotIn('PRIVATE_TAIL_182',json.dumps(doc));self.assertNotIn('NEVER_SHARED_771',json.dumps(doc))
        self.assertEqual(self.call('POST','/api/secretary/preparations',p).json,doc)
        self.assertEqual(self.call('POST','/api/secretary/preparations',{**p,'objective':'altro'}).status_code,409)
        self.assertEqual(self.call('POST','/api/secretary/preparations',{**p,'request_id':'bad','source_ids':['dm-ux']}).status_code,409)
        with closing(store.connect(self.db)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM council').fetchone()[0],0)
            self.assertEqual(db.execute("SELECT count(*) FROM run WHERE mode='real'").fetchone()[0],0)
        self.call('POST','/api/shares/'+share['id']+'/revoke',{})
        self.assertEqual(self.call('GET','/api/secretary/preparations').json['preparations'][0]['state'],'stale')
        self.assertEqual(self.call('POST','/api/secretary/preparations',{**p,'request_id':'revoked'}).status_code,409)
    def test_minutes_explicit_inclusion_revise_blockers_dissents_and_stale(self):
        s=self.call('POST','/api/councils',{'request_id':'c','conversation_id':'product-room','brief':brief(secretary=False)}).json
        path='/api/councils/'+s['id']+'/minutes'
        self.assertEqual(self.call('POST',path,{'request_id':'denied'}).status_code,409)
        s=self.call('POST','/api/councils/'+s['id']+'/revise',{'request_id':'include','expected_revision':s['revision_id'],'brief':brief(secretary=True),'reason':'Owner include','impacted_roles':['product']}).json
        partial=self.call('POST',path,{'request_id':'partial'}).json
        self.assertIsNone(partial['document']['verdict']);self.assertIsNone(partial['document']['completion_marker'])
        fake=FixtureAdapter(changes={'readiness':'REVISE','vote':'Dissent','blockers':['BLOCKER_FIXTURE_771'],'amendments':['DISSENT_FIXTURE_991']});worker=Worker(self.db,fake)
        for _ in range(21):worker.tick()
        s=self.call('GET','/api/councils/'+s['id']).json;self.assertEqual(s['report']['status'],'REVISE')
        r=self.call('POST',path,{'request_id':'minutes'});self.assertEqual(r.status_code,201);doc=r.json['document']
        self.assertEqual(doc['verdict'],'REVISE');self.assertEqual(doc['council_state'],'completed')
        self.assertEqual(doc['blockers'],s['report']['blockers']);self.assertEqual(len(doc['source_card_ids']),21)
        self.assertIn('DISSENT_FIXTURE_991',json.dumps(doc['dissents']));self.assertIn('BLOCKER_FIXTURE_771',json.dumps(doc))
        self.assertLessEqual(len(doc['summary'].split()),500);self.assertFalse(doc['secretary_has_vote'])
        self.assertEqual(self.call('POST',path,{'request_id':'minutes'}).json,r.json);self.assertEqual(len(fake.prompts),21)
        self.assertEqual(next(x for x in self.call('GET',path).json['minutes'] if x['id']==partial['id'])['state'],'stale')
        self.call('POST','/api/councils/'+s['id']+'/revise',{'request_id':'remove','expected_revision':s['revision_id'],'brief':brief(secretary=False),'reason':'Owner excludes','impacted_roles':['qa']})
        self.assertTrue(all(x['state']=='stale' for x in self.call('GET',path).json['minutes']))
        self.assertEqual(self.call('POST',path,{'request_id':'no-longer-included'}).status_code,409)
        with closing(store.connect(self.db)) as db:self.assertEqual(db.execute("SELECT count(*) FROM membership WHERE conversation_id=? AND worker_id='secretary'",(s['conversation_id'],)).fetchone()[0],0)
    def test_empty_missing_sources_auth_and_v7_migration(self):
        p={'request_id':'empty','objective':'Senza fonti','source_ids':[]}
        r=self.call('POST','/api/secretary/preparations',p).json
        self.assertEqual(r['document']['sources'],[]);self.assertIn('Nessuna fonte selezionata.',r['document']['limits'])
        for extra in [{'source_ids':[[]]},{'source_ids':['x','x']},{'objective':''},{'request_id':[]}]:
            self.assertEqual(self.call('POST','/api/secretary/preparations',{**p,'request_id':'invalid',**extra}).status_code,400)
        self.assertEqual(self.app.test_client().get('/api/secretary/preparations',base_url=test_inbox.ORIGIN).status_code,401)
        self.assertEqual(self.client.post('/api/secretary/preparations',base_url=test_inbox.ORIGIN,json={},headers={'Origin':test_inbox.ORIGIN}).status_code,403)
        legacy=Path(self.tmp.name)/'v7.sqlite3'
        with closing(store.connect(legacy)) as db:
            for i in range(1,8):db.executescript((store.ROOT/f'migrations/{i:03}.sql').read_text())
        store.initialize(legacy)
        with closing(store.connect(next(legacy.parent.glob('pre-v8-*')))) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],7)
        copy=Path(self.tmp.name)/'docs.sqlite3';store.backup(self.db,copy)
        with closing(store.connect(copy)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM secretary_document').fetchone()[0],1)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])

if __name__=='__main__':unittest.main()
