"""Single allowlisted local artifact executor. No model tools, paths, provider or replay."""
import hashlib
import json
import threading
import re
import fcntl
from contextlib import closing
from flask import jsonify, request, Response
import store
import council
from secretary_documents import council_scope, fingerprint

ACTION='export_product_room_markdown'
VERSION=1
ACCEPTANCE=['Brief e verbale corrispondono alle versioni registrate.',
            'Stato, verdetto, blocker, dissensi e fonti sono conservati integralmente.',
            'Artefatto Markdown interno verificato per SHA256; nessuna autorizzazione operativa dal verdetto.']
TERMINAL=('completed','failed','cancelled','needs_reconciliation')


class Error(ValueError):
    def __init__(self,message,status=400):
        super().__init__(message);self.status=status


def fail(message,status=400):raise Error(message,status)


def digest(text):return hashlib.sha256(text.encode()).hexdigest()


def event(db,tid,kind,data=None):
    db.execute('INSERT INTO task_event(task_id,kind,data,created_at) VALUES (?,?,?,?)',(tid,kind,store.encoded(data or {}),store.now()))


def render(inputs):
    # JSON attachments inside Markdown preserve every source byte without interpreting instructions.
    brief,minutes=inputs['brief'],inputs['minutes']
    chunks=['# Pacchetto Product Room','Esecuzione locale reale · esportazione estrattiva, nessuna nuova risposta AI.',
            'Autorizzazione del consiglio: planning_only. L’esportazione non autorizza gli incarichi proposti.',
            '## Provenienza',store.encoded(inputs['provenance']),
            '## Brief',brief['objective'],'## Stato e verdetto',
            'Stato: '+minutes['council_state']+' · verdetto: '+(minutes['verdict'] or 'non disponibile'),
            '## Verbale',minutes['summary']]
    for title,value in [('Brief integrale',brief),('Blocker finali',minutes['blockers']),
                        ('Dissensi e riserve integrali',minutes['dissents']),('Fonti condivise',brief['sources']),
                        ('Carte e riferimenti integrali',minutes['evidence']),('Domande owner',minutes['questions']),
                        ('Verbale integrale',minutes)]:
        raw=json.dumps(value,ensure_ascii=False,indent=2)
        fence='`'*max(3,max((len(x) for x in re.findall(r'`+',raw)),default=0)+1)
        chunks.extend(['## '+title,fence+'json\n'+raw+'\n'+fence])
    return '\n\n'.join(chunks)+'\n'


def build(db,p):
    keys={'action','action_version','owner','objective','council_id','minutes_id','acceptance','scope'}
    if not isinstance(p,dict) or set(p)-keys:fail('Specifica o destinazione fuori ambito.')
    if p.get('action')!=ACTION or p.get('action_version')!=VERSION or type(p.get('action_version')) is not int or p.get('owner')!='secretary':
        fail('Azione/versione/responsabile fuori allowlist.',403)
    objective=p.get('objective')
    if not isinstance(objective,str) or not objective.strip() or len(objective)>8000:fail('Obiettivo esplicito richiesto, massimo8000 caratteri.')
    cid,mid=p.get('council_id'),p.get('minutes_id')
    if not isinstance(cid,str) or not isinstance(mid,str):fail('Consiglio e verbale richiesti.')
    s=council.get(db,cid)
    row=db.execute("SELECT * FROM secretary_document WHERE id=? AND council_id=? AND kind='minutes'",(mid,cid)).fetchone()
    if not row or not s['brief']['secretary'] or row['scope']!=council_scope(s):fail('Verbale assente, estraneo o superato.',409)
    projects=store.project_context(db,s['source_conversation_id'])
    scope={'read_council_id':cid,'read_minutes_id':mid,'project_ids':sorted(x['project_id'] for x in projects),
           'write':'one_private_markdown_artifact','policy_version':VERSION}
    if ('scope' in p and p['scope']!=scope) or ('acceptance' in p and p['acceptance']!=ACCEPTANCE):fail('Scope o acceptance diversi: nuova anteprima richiesta.',409)
    spec={k:p[k] for k in ('action','action_version','owner','objective','council_id','minutes_id')}
    spec.update(scope=scope,acceptance=ACCEPTANCE)
    inputs={'brief':s['brief'],'minutes':json.loads(row['document']),
            'provenance':{'council_id':cid,'revision_id':s['revision_id'],'minutes_id':mid,
                          'source_scope':row['scope'],'projects':projects,'minutes_sha256':digest(row['document'])}}
    content=render(inputs)
    if len(content.encode())>2_000_000:fail('Pacchetto troppo grande; nessuna accettazione.',413)
    content_hash=digest(content)
    action_hash=fingerprint({'specification':spec,'input_sha256':fingerprint(inputs),'content_sha256':content_hash})
    return spec,inputs,content_hash,action_hash,s['conversation_id']


def task(db,tid):
    row=db.execute('SELECT * FROM operational_task WHERE id=?',(tid,)).fetchone()
    if not row:fail('Incarico non trovato.',404)
    r=dict(row);r.pop('payload');r.pop('inputs')
    r['specification']=json.loads(r['specification'])
    r['run']=dict(db.execute('SELECT * FROM task_run WHERE task_id=?',(tid,)).fetchone())
    r['approval']=dict(db.execute('SELECT * FROM task_approval WHERE task_id=?',(tid,)).fetchone())
    a=db.execute('SELECT id,filename,sha256,byte_length,created_at FROM task_artifact WHERE task_id=?',(tid,)).fetchone()
    r['artifact']=dict(a) if a else None
    r['events']=[{**dict(e),'data':json.loads(e['data'])} for e in db.execute('SELECT * FROM task_event WHERE task_id=? ORDER BY seq',(tid,))]
    return r


def current(db,row):
    try:return build(db,json.loads(row['specification']))[3]==row['action_hash']
    except (Error,council.Error):return False


def receipt_valid(db,row):
    a=db.execute('SELECT * FROM task_artifact WHERE task_id=?',(row['id'],)).fetchone()
    run=db.execute('SELECT * FROM task_run WHERE task_id=?',(row['id'],)).fetchone()
    approval=db.execute('SELECT * FROM task_approval WHERE task_id=?',(row['id'],)).fetchone()
    return bool(a and approval['decision']=='approved' and a['run_id']==run['id'] and
                a['action_hash']==row['action_hash']==approval['action_hash'] and
                a['filename']==row['id']+'.md' and a['sha256']==row['content_sha256']==digest(a['content']) and a['byte_length']==len(a['content'].encode()))


def register(app,database,body,Invalid):
    @app.errorhandler(Error)
    def operational_error(e):return jsonify(error={'code':'invalid_task','message':str(e)}),e.status

    @app.post('/api/tasks/preview')
    def preview_task():
        with closing(store.connect(database)) as db,db:
            spec,inputs,sha,action_hash,cid=build(db,body())
            return jsonify(specification=spec,action_hash=action_hash,content_sha256=sha,conversation_id=cid,
                           input_sources=inputs['provenance'],output='Un file Markdown nel DB privato, scaricabile con sessione owner.')

    @app.post('/api/tasks')
    def assign_task():
        p=body();rid=p.get('request_id')
        if set(p)-{'request_id','specification','action_hash','authorize'} or not isinstance(rid,str) or not rid.strip() or len(rid)>120 or type(p.get('authorize')) is not bool:fail('Chiave, specifica e autorizzazione esplicita richieste.')
        canonical=store.encoded(p)
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE')
            old=db.execute('SELECT * FROM operational_task WHERE request_id=?',(rid,)).fetchone()
            if old:
                if old['payload']!=canonical:fail('Chiave già usata per un altro incarico.',409)
                return jsonify(task(db,old['id']))
            spec,inputs,sha,ah,cid=build(db,p.get('specification'))
            if p.get('action_hash')!=ah:fail('Autorizzazione superata o azione diversa. Nuova anteprima richiesta.',409)
            tid,runid,now=store.uid(),store.uid(),store.now()
            db.execute('INSERT INTO operational_task VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                       (tid,rid,canonical,cid,spec['council_id'],spec['minutes_id'],store.encoded(spec),ah,store.encoded(inputs),sha,now))
            decision,state=('approved','queued') if p['authorize'] else ('pending','waiting_for_approval')
            db.execute('INSERT INTO task_approval VALUES (?,?,?,?)',(tid,ah,decision,now if p['authorize'] else None))
            db.execute('INSERT INTO task_run(id,task_id,state) VALUES (?,?,?)',(runid,tid,state))
            event(db,tid,'accepted',{'action_hash':ah,'authorization':decision})
            return jsonify(task(db,tid)),201

    @app.get('/api/tasks')
    def task_list():
        cid=request.args.get('conversation_id')
        with closing(store.connect(database)) as db:
            rows=db.execute('SELECT id FROM operational_task WHERE (? IS NULL OR conversation_id=?) ORDER BY created_at DESC,id',(cid,cid)).fetchall()
            return jsonify(tasks=[task(db,r[0]) for r in rows])

    @app.get('/api/tasks/<tid>')
    def get_task(tid):
        with closing(store.connect(database)) as db:return jsonify(task(db,tid))

    @app.post('/api/tasks/<tid>/approval')
    def approve_task(tid):
        p=body()
        if p.get('decision') not in ('approve','deny'):fail('Scelta approva/rifiuta richiesta.')
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE');t=task(db,tid)
            if p.get('action_hash')!=t['action_hash']:fail('Approval per un’altra azione/versione.',409)
            decision,state=('approved','queued') if p['decision']=='approve' else ('denied','cancelled')
            if t['approval']['decision']==decision:return jsonify(t)
            if t['run']['state']!='waiting_for_approval':fail('Decisione già acquisita; nessuna riattivazione.',409)
            row=db.execute('SELECT * FROM operational_task WHERE id=?',(tid,)).fetchone()
            if decision=='approved' and not current(db,row):fail('Fonti o scope cambiati; nuovo incarico richiesto.',409)
            db.execute('UPDATE task_approval SET decision=?,decided_at=? WHERE task_id=?',(decision,store.now(),tid))
            db.execute('UPDATE task_run SET state=?,finished_at=? WHERE task_id=?',(state,store.now() if state=='cancelled' else None,tid))
            event(db,tid,'approval_'+decision,{'action_hash':t['action_hash']})
            return jsonify(task(db,tid))

    @app.post('/api/tasks/<tid>/cancel')
    def cancel_task(tid):
        body()
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE');t=task(db,tid);state=t['run']['state']
            if state in ('queued','waiting_for_approval'):
                db.execute("UPDATE task_run SET state='cancelled',finished_at=? WHERE task_id=?",(store.now(),tid))
                event(db,tid,'cancelled',{'evidence':'not_dispatched'})
            elif state=='running':
                db.execute("UPDATE task_run SET state='cancel_requested' WHERE task_id=?",(tid,));event(db,tid,'cancel_requested')
            return jsonify(task(db,tid))

    @app.post('/api/tasks/<tid>/reconcile')
    def reconcile_task(tid):
        body()
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE');t=task(db,tid)
            row=db.execute('SELECT * FROM operational_task WHERE id=?',(tid,)).fetchone()
            if t['run']['state']=='needs_reconciliation':
                if receipt_valid(db,row):
                    db.execute("UPDATE task_run SET state='completed',error=NULL,finished_at=? WHERE task_id=?",(store.now(),tid))
                    event(db,tid,'reconciled',{'evidence':'matching_artifact_receipt','replayed':False})
                else:event(db,tid,'reconciliation_unresolved',{'replayed':False,'reason':'no_valid_receipt'})
            return jsonify(task(db,tid))

    @app.get('/api/tasks/<tid>/artifact')
    def download_task(tid):
        with closing(store.connect(database)) as db:
            t=task(db,tid);row=db.execute('SELECT * FROM operational_task WHERE id=?',(tid,)).fetchone()
            if t['run']['state']!='completed' or not receipt_valid(db,row):fail('Nessun artefatto completato e verificato.',409)
            a=db.execute('SELECT * FROM task_artifact WHERE task_id=?',(tid,)).fetchone()
            return Response(a['content'],content_type='text/markdown; charset=utf-8',headers={
                'Content-Disposition':'attachment; filename="'+a['filename']+'"','X-Artifact-SHA256':a['sha256']})


class TaskWorker:
    """Local single consumer; completion receipt committed before terminal state."""
    def __init__(self,database,checkpoint=None):
        self.database=database;self.checkpoint=checkpoint or (lambda stage,tid:None)
        self.stop=threading.Event();self.thread=None;self.lock=None

    def acquire(self):
        self.lock=self.database.with_suffix('.tasks.lock').open('a')
        try:fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:
            self.lock.close();self.lock=None;raise RuntimeError('Task consumer already active')

    def recover(self):
        with closing(store.connect(self.database)) as db,db:
            for r in db.execute("SELECT * FROM task_run WHERE state IN ('running','cancel_requested')").fetchall():
                db.execute("UPDATE task_run SET state='needs_reconciliation',error='executor_restarted' WHERE id=?",(r['id'],))
                event(db,r['task_id'],'needs_reconciliation',{'replayed':False})

    def start(self):
        self.acquire();self.recover();self.thread=threading.Thread(target=self.loop,name='studio-local-tasks',daemon=True);self.thread.start()

    def close(self):
        self.stop.set()
        if self.thread:self.thread.join(timeout=10)
        if self.lock and not (self.thread and self.thread.is_alive()):self.lock.close();self.lock=None

    def loop(self):
        while not self.stop.is_set():
            try:
                if not self.tick():self.stop.wait(.2)
            except Exception:
                self.recover();self.stop.set();return

    def tick(self):
        if self.stop.is_set():return False
        with closing(store.connect(self.database)) as db,db:
            db.execute('BEGIN IMMEDIATE')
            if store.remote_outcome_unknown(db) or db.execute("SELECT 1 FROM run WHERE mode='real' AND state IN ('running','cancel_requested','needs_reconciliation')").fetchone() or db.execute("SELECT 1 FROM task_run WHERE state IN ('running','cancel_requested','needs_reconciliation')").fetchone():return False
            r=db.execute("SELECT t.*,r.id AS run_id FROM operational_task t JOIN task_run r ON r.task_id=t.id WHERE r.state='queued' ORDER BY t.rowid LIMIT 1").fetchone()
            if not r:return False
            row=dict(r);approval=db.execute('SELECT * FROM task_approval WHERE task_id=?',(row['id'],)).fetchone()
            if approval['decision']!='approved' or approval['action_hash']!=row['action_hash'] or not current(db,row):
                db.execute("UPDATE task_run SET state='failed',error='authorization_or_sources_changed',finished_at=? WHERE id=?",(store.now(),row['run_id']))
                event(db,row['id'],'failed',{'reason':'authorization_or_sources_changed'});return True
            db.execute("UPDATE task_run SET state='running',started_at=? WHERE id=?",(store.now(),row['run_id']));event(db,row['id'],'running')
        try:
            self.checkpoint('after_dispatch',row['id'])
            content=render(json.loads(row['inputs']))
            if digest(content)!=row['content_sha256']:raise ValueError('Renderer version changed')
            self.checkpoint('before_publish',row['id'])
            with closing(store.connect(self.database)) as db,db:
                db.execute('BEGIN IMMEDIATE')
                r=db.execute('SELECT state FROM task_run WHERE id=?',(row['run_id'],)).fetchone()
                if self.stop.is_set() or r['state']=='cancel_requested':
                    db.execute("UPDATE task_run SET state='cancelled',finished_at=? WHERE id=?",(store.now(),row['run_id']))
                    event(db,row['id'],'cancelled',{'evidence':'local_executor_stopped_before_publish'});return True
                if not current(db,row):
                    db.execute("UPDATE task_run SET state='failed',error='sources_changed',finished_at=? WHERE id=?",(store.now(),row['run_id']))
                    event(db,row['id'],'failed',{'reason':'sources_changed'});return True
                db.execute('INSERT INTO task_artifact VALUES (?,?,?,?,?,?,?,?,?)',(store.uid(),row['id'],row['run_id'],row['action_hash'],row['id']+'.md',content,digest(content),len(content.encode()),store.now()))
                event(db,row['id'],'artifact_receipt',{'sha256':digest(content),'action_hash':row['action_hash']})
            self.checkpoint('after_publish',row['id'])
            with closing(store.connect(self.database)) as db,db:
                db.execute("UPDATE task_run SET state='completed',finished_at=? WHERE id=?",(store.now(),row['run_id']))
                event(db,row['id'],'completed',{'evidence':'matching_artifact_receipt'})
        except Exception:
            with closing(store.connect(self.database)) as db,db:
                db.execute("UPDATE task_run SET state='needs_reconciliation',error='local_executor_interrupted' WHERE id=?",(row['run_id'],))
                event(db,row['id'],'needs_reconciliation',{'replayed':False})
        return True
