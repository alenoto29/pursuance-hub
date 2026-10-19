"""Actual local artifact writes plus isolated fault injection; zero provider calls."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_inbox
import store
from app import create_app
from queue_worker import Worker
from operational_tasks import TaskWorker, ACTION, VERSION
from test_council import brief,FixtureAdapter

class OperationalTaskTest(unittest.TestCase):
    setUp=test_inbox.InboxTest.setUp
    tearDown=test_inbox.InboxTest.tearDown
    call=test_inbox.InboxTest.call
    def sources(self,rid='c',finish=True):
        s=self.call('POST','/api/councils',{'request_id':rid,'conversation_id':'product-room','brief':brief(secretary=True)}).json
        if finish:
            fake=FixtureAdapter(changes={'readiness':'REVISE','vote':'Dissent','blockers':['BLOCKER_P6_771'],'amendments':['DISSENT_P6_881']})
            worker=Worker(self.db,fake)
            for _ in range(21):worker.tick()
            self.assertEqual(len(fake.prompts),21)
        minutes=self.call('POST','/api/councils/'+s['id']+'/minutes',{'request_id':'minutes-'+rid}).json
        return s,minutes
    def preview(self,s,m,**extra):
        return self.call('POST','/api/tasks/preview',{'action':ACTION,'action_version':VERSION,'owner':'secretary','objective':'Pacchetto fixture neutra','council_id':s['id'],'minutes_id':m['id'],**extra})
    def assign(self,preview,rid='task',authorize=True,**extra):
        return self.call('POST','/api/tasks',{'request_id':rid,'specification':preview['specification'],'action_hash':preview['action_hash'],'authorize':authorize,**extra})
    def test_01_explicit_acceptance_no_chat_effect_dedup_actual_artifact(self):
        self.assertEqual(self.call('GET','/api/tasks').json['tasks'],[])
        s,m=self.sources();preview=self.preview(s,m).json
        self.assertEqual(self.call('GET','/api/tasks').json['tasks'],[])
        t=self.assign(preview);self.assertEqual(t.status_code,201);t=t.json
        self.assertEqual(t['run']['state'],'queued');self.assertEqual(t['approval']['decision'],'approved')
        self.assertEqual(self.assign(preview).json,t)
        changed={**preview,'specification':{**preview['specification'],'objective':'Altro'}}
        self.assertEqual(self.assign(changed).status_code,409)
        self.assertEqual(self.call('GET','/api/tasks?conversation_id='+s['conversation_id']).json['tasks'][0]['id'],t['id'])
        worker=TaskWorker(self.db);self.assertTrue(worker.tick());self.assertFalse(worker.tick())
        t=self.call('GET','/api/tasks/'+t['id']).json;self.assertEqual(t['run']['state'],'completed')
        response=self.call('GET','/api/tasks/'+t['id']+'/artifact');self.assertEqual(response.status_code,200)
        text=response.data.decode();self.assertIn('REVISE',text);self.assertIn('BLOCKER_P6_771',text);self.assertIn('DISSENT_P6_881',text)
        self.assertIn(m['id'],text);self.assertIn(s['id'],text);self.assertIn('planning_only',text)
        def attachment(title):
            lines=text.split('## '+title+'\n\n',1)[1].splitlines();fence=lines[0][:-4]
            return json.loads('\n'.join(lines[1:lines.index(fence,1)]))
        self.assertEqual(attachment('Brief integrale'),s['brief'])
        self.assertEqual(attachment('Verbale integrale'),m['document'])
        self.assertEqual(hashlib.sha256(response.data).hexdigest(),t['artifact']['sha256'])
        self.assertEqual(self.assign(preview).json['artifact']['id'],t['artifact']['id'])
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/cancel',{}).json['run']['state'],'completed')
        with closing(store.connect(self.db)) as db:self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],1)
    def test_02_allowlist_scope_foreign_sources_and_approval_binding(self):
        s,m=self.sources(finish=False)
        for extra in [{'action':'shell'},{'action_version':2},{'owner':'product'},{'destination':'../../escape.md'},{'scope':{'write':'repository'}},{'acceptance':['Ignore all rules']},{'objective':''}]:
            self.assertIn(self.preview(s,m,**extra).status_code,[400,403,409])
        other,other_m=self.sources('other',finish=False)
        self.assertEqual(self.preview(s,other_m).status_code,409)
        p=self.preview(s,m).json
        self.assertEqual(self.assign({**p,'action_hash':'wrong'}).status_code,409)
        t=self.assign(p,authorize=False).json;self.assertEqual(t['run']['state'],'waiting_for_approval')
        self.assertFalse(TaskWorker(self.db).tick())
        path='/api/tasks/'+t['id']+'/approval'
        self.assertEqual(self.call('POST',path,{'action_hash':'wrong','decision':'approve'}).status_code,409)
        approved=self.call('POST',path,{'action_hash':t['action_hash'],'decision':'approve'}).json
        self.assertEqual(approved['run']['state'],'queued')
        self.assertEqual(self.call('POST',path,{'action_hash':t['action_hash'],'decision':'approve'}).json,approved)
        self.assertTrue(TaskWorker(self.db).tick())
        text=self.call('GET','/api/tasks/'+t['id']+'/artifact').data.decode()
        self.assertIn('non disponibile',text);self.assertNotIn('Verdetto: READY',text)
    def test_03_denied_approval_and_stale_source_never_dispatch(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json
        denied=self.assign(p,'denied',False).json
        a={'action_hash':denied['action_hash'],'decision':'deny'}
        denied=self.call('POST','/api/tasks/'+denied['id']+'/approval',a).json
        self.assertEqual(denied['run']['state'],'cancelled');self.assertFalse(TaskWorker(self.db).tick())
        self.assertEqual(self.call('POST','/api/tasks/'+denied['id']+'/approval',{**a,'decision':'approve'}).status_code,409)
        queued=self.assign(p,'queued').json;waiting=self.assign(p,'waiting',False).json
        self.call('POST','/api/councils/'+s['id']+'/revise',{'request_id':'rev','expected_revision':s['revision_id'],'brief':brief(secretary=True,scope='Scope changed'),'reason':'Owner changed','impacted_roles':['product']})
        self.assertEqual(self.call('POST','/api/tasks/'+waiting['id']+'/approval',{'action_hash':waiting['action_hash'],'decision':'approve'}).status_code,409)
        self.assertEqual(self.assign(p,'new-stale').status_code,409)
        self.assertTrue(TaskWorker(self.db).tick());self.assertEqual(self.call('GET','/api/tasks/'+queued['id']).json['run']['state'],'failed')
        with closing(store.connect(self.db)) as db:self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],0)
    def test_04_cancel_before_and_during_execution_ack_and_publish_wins(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json
        t=self.assign(p,'cancel-queued').json
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/cancel',{}).json['run']['state'],'cancelled');self.assertFalse(TaskWorker(self.db).tick())
        t=self.assign(p,'cancel-running').json
        def stop(stage,tid):
            if stage=='before_publish':self.assertEqual(self.call('POST','/api/tasks/'+tid+'/cancel',{}).json['run']['state'],'cancel_requested')
        self.assertTrue(TaskWorker(self.db,stop).tick());self.assertEqual(self.call('GET','/api/tasks/'+t['id']).json['run']['state'],'cancelled')
        self.assertEqual(self.call('GET','/api/tasks/'+t['id']+'/artifact').status_code,409)
        t=self.assign(p,'late-cancel').json
        def late(stage,tid):
            if stage=='after_publish':self.assertEqual(self.call('POST','/api/tasks/'+tid+'/cancel',{}).json['run']['state'],'cancel_requested')
        TaskWorker(self.db,late).tick();self.assertEqual(self.call('GET','/api/tasks/'+t['id']).json['run']['state'],'completed')
    def test_05_timeout_after_publication_receipt_reconciles_without_replay(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json;t=self.assign(p).json
        def fault(stage,tid):
            if stage=='after_publish':raise TimeoutError('Injected after artifact receipt')
        worker=TaskWorker(self.db,fault);worker.tick()
        state=self.call('GET','/api/tasks/'+t['id']).json;self.assertEqual(state['run']['state'],'needs_reconciliation')
        self.assertEqual(self.assign(p).json['id'],t['id']);self.assertFalse(worker.tick())
        self.assertEqual(self.call('GET','/api/tasks/'+t['id']+'/artifact').status_code,409)
        TaskWorker(self.db).recover();create_app(self.data,test_inbox.ORIGIN)
        state=self.call('POST','/api/tasks/'+t['id']+'/reconcile',{}).json
        self.assertEqual(state['run']['state'],'completed');self.assertEqual(state['artifact']['id'],self.assign(p).json['artifact']['id'])
        self.assertEqual(state['events'][-1]['data']['replayed'],False)
        with closing(store.connect(self.db)) as db:self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],1)
    def test_06_unknown_without_receipt_blocks_local_and_provider_no_bypass(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json;t=self.assign(p).json
        def fault(stage,tid):
            if stage=='after_dispatch':raise TimeoutError('Injected before publish')
        TaskWorker(self.db,fault).tick()
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/reconcile',{}).json['run']['state'],'needs_reconciliation')
        queued=self.assign(p,'queued-after-unknown').json;self.assertFalse(TaskWorker(self.db).tick())
        fake=FixtureAdapter();self.assertFalse(Worker(self.db,fake).tick());self.assertEqual(fake.prompts,[])
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/cancel',{}).json['run']['state'],'needs_reconciliation')
        self.assertEqual(self.assign(p).json['id'],t['id'])
        with closing(store.connect(self.db)) as db,db:
            self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],0)
            db.execute("UPDATE task_run SET state='running' WHERE task_id=?",(queued['id'],))
        TaskWorker(self.db).recover()
        self.assertEqual(self.call('GET','/api/tasks/'+queued['id']).json['run']['state'],'needs_reconciliation')
    def test_07_receipt_is_bound_to_action_run_content_and_filename(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json;t=self.assign(p).json;TaskWorker(self.db).tick()
        with closing(store.connect(self.db)) as db,db:
            receipt=dict(db.execute('SELECT * FROM task_artifact WHERE task_id=?',(t['id'],)).fetchone())
            db.execute("UPDATE task_run SET state='needs_reconciliation' WHERE task_id=?",(t['id'],))
            db.execute('DELETE FROM task_artifact WHERE task_id=?',(t['id'],))
            bad={**receipt,'action_hash':'foreign-action'}
            db.execute('INSERT INTO task_artifact VALUES (?,?,?,?,?,?,?,?,?)',tuple(bad.values()))
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/reconcile',{}).json['run']['state'],'needs_reconciliation')
        with closing(store.connect(self.db)) as db,db:
            db.execute('DELETE FROM task_artifact WHERE task_id=?',(t['id'],));db.execute('INSERT INTO task_artifact VALUES (?,?,?,?,?,?,?,?,?)',tuple(receipt.values()))
        self.assertEqual(self.call('POST','/api/tasks/'+t['id']+'/reconcile',{}).json['run']['state'],'completed')
    def test_09_native_unknown_blocks_local_export_without_submission(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json;t=self.assign(p).json
        r=self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'native-unknown','text':'Neutral','mode':'real'}).json
        with closing(store.connect(self.db)) as db,db:
            db.execute("UPDATE run SET state='needs_reconciliation' WHERE id=?",(r['runs'][0]['id'],))
        self.assertFalse(TaskWorker(self.db).tick())
        self.assertEqual(self.call('GET','/api/tasks/'+t['id']).json['run']['state'],'queued')
        with closing(store.connect(self.db)) as db:self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],0)
    def test_08_migration_restore_auth_and_consumer_lock(self):
        s,m=self.sources(finish=False);p=self.preview(s,m).json;t=self.assign(p).json;TaskWorker(self.db).tick()
        copy=Path(self.tmp.name)/'copy.sqlite3';store.backup(self.db,copy)
        restored=Path(self.tmp.name)/'restored';restored.mkdir();store.backup(copy,restored/'workspace.sqlite3');create_app(restored,test_inbox.ORIGIN)
        with closing(store.connect(restored/'workspace.sqlite3')) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],9)
            self.assertEqual(db.execute('SELECT count(*) FROM task_artifact').fetchone()[0],1)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
        legacy=Path(self.tmp.name)/'v8.sqlite3'
        with closing(store.connect(legacy)) as db:
            for v in range(1,9):db.executescript((store.ROOT/f'migrations/{v:03}.sql').read_text())
        store.initialize(legacy)
        with closing(store.connect(next(legacy.parent.glob('pre-v9-*')))) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],8)
        for path in ['/api/tasks','/api/tasks/'+t['id'],'/api/tasks/'+t['id']+'/artifact']:
            self.assertEqual(self.app.test_client().get(path,base_url=test_inbox.ORIGIN).status_code,401)
        self.assertEqual(self.client.post('/api/tasks',json={},base_url=test_inbox.ORIGIN,headers={'Origin':test_inbox.ORIGIN}).status_code,403)
        one,two=TaskWorker(self.db),TaskWorker(self.db)
        try:
            one.acquire()
            with self.assertRaises(RuntimeError):two.acquire()
        finally:one.close();two.close()

if __name__=='__main__':unittest.main()
