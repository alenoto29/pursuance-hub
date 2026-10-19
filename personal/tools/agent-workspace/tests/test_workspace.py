import concurrent.futures
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store
from app import create_app

ORIGIN='http://127.0.0.1:4736'

class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.data=Path(self.temp.name)/'source'
        self.app=create_app(self.data, ORIGIN)
        self.app.testing=True
        self.client=self.app.test_client()
        self.token=(self.data/'owner.token').read_text()
        self.csrf=self.call('POST','/login',{'token':self.token}).json['csrf']

    def tearDown(self):
        self.temp.cleanup()

    def call(self,method,path,payload=None,client=None,headers=None):
        return (client or self.client).open(path,method=method,base_url=ORIGIN,json=payload,headers=headers or {'Origin':ORIGIN,'X-CSRF-Token':getattr(self,'csrf','')})

    def send(self, rid='fixture-request', cid='dm-product', **extra):
        return self.call('POST',f'/api/conversations/{cid}/messages',{'request_id':rid,'text':'Domanda fittizia',**extra})

    def test_01_bootstrap_schema_reopen_constraints(self):
        r=self.call('GET','/api/bootstrap').json
        self.assertEqual(len(r['workers']),8)
        self.assertEqual(len(r['conversations']),9)
        self.assertEqual(self.call('GET','/api/conversations/dm-product/messages').json['messages'],[])
        self.assertEqual(self.send().status_code,201)
        create_app(self.data,ORIGIN)
        self.assertEqual(len(self.call('GET','/api/conversations/dm-product/messages').json['messages']),2)
        with store.connect(self.data/'workspace.sqlite3') as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            with self.assertRaises(sqlite3.IntegrityError): db.execute("INSERT INTO membership VALUES ('dm-product','unknown')")
            with self.assertRaises(sqlite3.IntegrityError): db.execute("UPDATE message SET author='qa' WHERE mode='simulation'")

    def test_02_auth_origin_csrf_host_and_forged_identity(self):
        anonymous=self.app.test_client()
        for path in ['/api/bootstrap','/api/projects','/api/events?conversation_id=dm-product','/api/requests/x','/api/conversations/dm-product/messages']:
            self.assertEqual(self.call('GET',path,client=anonymous,headers={'Tailscale-User-Login':'owner'}).status_code,401)
        self.assertEqual(self.call('POST','/login',{'token':'bad'}).status_code,401)
        self.assertEqual(self.call('POST','/logout',{},headers={'Origin':'https://evil.test','X-CSRF-Token':self.csrf}).status_code,403)
        self.assertEqual(self.call('POST','/logout',{},headers={'Origin':ORIGIN}).status_code,403)
        self.assertEqual(self.client.get('/api/bootstrap',base_url='http://evil.test').status_code,403)
        cookie=self.client.get_cookie('agent_workspace_4736',domain='127.0.0.1')
        self.assertEqual(self.call('POST','/logout',{}).status_code,200)
        replay=self.app.test_client();replay.set_cookie('agent_workspace_4736',cookie.value,domain='127.0.0.1')
        self.assertEqual(self.call('GET','/api/bootstrap',client=replay).status_code,401)
        self.assertEqual(self.call('GET','/api/bootstrap').status_code,401)

    def test_03_dedup_conflict_and_concurrent_delivery(self):
        first=self.send().json
        self.assertEqual(self.send().json,first)
        self.assertEqual(self.send(text='Altra domanda').status_code,409)
        self.assertEqual(self.send(cid='dm-ux').status_code,409)
        def concurrent_send(_):
            c=self.app.test_client()
            csrf=self.call('POST','/login',{'token':self.token},client=c).json['csrf']
            return self.call('POST','/api/conversations/dm-qa/messages',{'request_id':'concurrent','text':'Fixture'},client=c,headers={'Origin':ORIGIN,'X-CSRF-Token':csrf}).json
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(concurrent_send,range(4)))
        self.assertTrue(all(r==results[0] for r in results))
        self.assertEqual(len(self.call('GET','/api/conversations/dm-qa/messages').json['messages']),2)

    def test_04_invalid_input_atomic_rollback(self):
        for extra in [{'text':''},{'text':' '*4},{'text':'a'*8001},{'text':[]},{'recipients':['qa']},{'recipients':['product','product']},{'reply_to':'missing'},{'fixture':'real'}]:
            self.assertEqual(self.send(**extra).status_code,400)
        self.assertEqual(self.call('GET','/api/conversations/dm-product/messages?before=no').status_code,400)
        with patch('pathlib.Path.is_file',return_value=False):
            self.assertEqual(self.send().status_code,409)
        self.assertEqual(self.call('GET','/api/conversations/dm-product/messages').json['messages'],[])
        with patch('store.uid',return_value='collision'):
            self.assertEqual(self.send().status_code,409)
        self.assertEqual(self.call('GET','/api/requests/fixture-request').status_code,404)

    def test_05_groups_fallback_selected_all_and_non_recursive(self):
        self.assertEqual(self.call('POST','/api/conversations',{'name':'x','members':['ux'],'coordinator':'product'}).status_code,400)
        cid=self.call('POST','/api/conversations',{'name':'Gruppo fixture','members':['ux','qa'],'coordinator':'ux'}).json['id']
        r=self.send(cid=cid,text='Citazione @qa @product').json
        self.assertEqual([r['worker_id'] for r in r['runs']],['ux'])
        r=self.send('two',cid,recipients=['ux','qa']).json
        self.assertEqual(len(r['runs']),2)
        self.assertEqual(self.send('three',cid,recipients=['product']).status_code,400)
        self.assertEqual(len(self.send('room','product-room').json['runs']),1)
        self.assertEqual(len(self.send('all','product-room',recipients=list(store.WORKERS[:-1])).json['runs']),7)

    def test_06_reply_pagination_and_event_replay(self):
        first=self.send().json['messages'][0]['id']
        self.assertEqual(self.send('reply',reply_to=first).status_code,201)
        self.assertEqual(self.send('cross','dm-ux',reply_to=first).status_code,400)
        for i in range(20): self.assertEqual(self.send(f'page-{i}').status_code,201)
        all_ids=[];before=''
        while True:
            page=self.call('GET','/api/conversations/dm-product/messages?limit=7'+before).json
            all_ids.extend(m['id'] for m in page['messages'])
            if page['before'] is None:break
            before='&before='+str(page['before'])
        self.assertEqual(len(all_ids),44)
        self.assertEqual(len(set(all_ids)),44)
        events=self.call('GET','/api/events?conversation_id=dm-product&after=0').json
        self.assertEqual(len(events['events']),22)
        self.assertEqual(self.call('GET',f"/api/events?conversation_id=dm-product&after={events['cursor']}").json['events'],[])
        self.assertEqual(events,self.call('GET','/api/events?conversation_id=dm-product&after=0').json)

    def test_07_project_versions_revocation_and_manifest_isolation(self):
        private='PRIVATE_DM_SENTINEL_FIXTURE'
        self.send('private','dm-ux',text=private)
        p={'name':'Progetto fixture','brief':'Brief v1','conversations':['dm-product','product-room']}
        pid=self.call('POST','/api/projects',p).json['id']
        first=self.send('with-project').json
        m=first['runs'][0]['manifest']
        self.assertEqual(m['projects'][0]['revision'],1)
        self.assertNotIn(private,json.dumps(m))
        self.assertEqual(self.send('no-project','dm-qa').json['runs'][0]['manifest']['projects'],[])
        self.assertEqual(self.call('PUT','/api/projects/'+pid,{**p,'brief':'Brief v2','conversations':['product-room'],'expected_revision':1}).status_code,200)
        self.assertEqual(self.call('PUT','/api/projects/'+pid,{**p,'expected_revision':1}).status_code,409)
        self.assertEqual(self.send('revoked').json['runs'][0]['manifest']['projects'],[])
        self.assertEqual(self.send('current','product-room').json['runs'][0]['manifest']['projects'][0]['revision'],2)
        updated=self.call('GET','/api/requests/with-project').json
        self.assertTrue(updated['runs'][0]['context_stale'])
        self.assertEqual(updated['runs'][0]['manifest'],first['runs'][0]['manifest'])
        with store.connect(self.data/'workspace.sqlite3') as db:
            with self.assertRaises(sqlite3.IntegrityError):db.execute("UPDATE brief_revision SET text='rewrite'")
        self.assertEqual(len(self.call('GET','/api/projects').json['projects'][0]['revisions']),2)

    def test_08_backup_restore_and_failure_interruption(self):
        self.call('POST','/api/projects',{'name':'Fixture','brief':'Brief','conversations':['dm-product']})
        for fixture in ['success','error','interrupt']:
            r=self.send(fixture,fixture=fixture).json
            self.assertEqual(r['runs'][0]['state'],{'success':'completed','error':'failed','interrupt':'cancelled'}[fixture])
            self.assertEqual(r,self.send(fixture,fixture=fixture).json)
        destination=Path(self.temp.name)/'backup.sqlite3'
        store.backup(self.data/'workspace.sqlite3',destination)
        restore=Path(self.temp.name)/'restore';restore.mkdir()
        store.backup(destination,restore/'workspace.sqlite3')
        with self.assertRaises(ValueError):store.backup(destination,restore/'workspace.sqlite3')
        restored=create_app(restore,ORIGIN)
        self.assertNotEqual((restore/'owner.token').read_text(),self.token)
        for table in ['worker','profile','project','brief_revision','context_grant','conversation','membership','message','request','run','event']:
            with store.connect(self.data/'workspace.sqlite3') as src, store.connect(restore/'workspace.sqlite3') as dst:
                self.assertEqual([tuple(r) for r in src.execute('SELECT * FROM '+table)],[tuple(r) for r in dst.execute('SELECT * FROM '+table)])

    def test_09_registry_sources_versions_and_eight_distinct_dm(self):
        snapshots=store.snapshots()
        self.assertEqual(len(snapshots),8)
        for wid in store.WORKERS:
            r=self.send(wid,'dm-'+wid).json
            self.assertEqual(r['runs'][0]['worker_id'],wid)
            self.assertEqual(r['messages'][1]['author'],wid)
            self.assertTrue(r['runs'][0]['manifest']['files'])
        w,files,instructions=snapshots[0]
        altered=[({**w,'display_name':'same'},[{**files[0],'sha256':'changed'}]+files[1:],instructions)]+snapshots[1:]
        with store.connect(self.data/'workspace.sqlite3') as db, patch('store.snapshots',return_value=altered):
            with self.assertRaises(ValueError):store.import_workers(db)

if __name__=='__main__':unittest.main()
