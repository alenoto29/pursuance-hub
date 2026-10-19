"""Bounded extractive summaries with explicit coverage; no AI or external sources."""
import json
import hashlib
from contextlib import closing
from flask import jsonify
import store
from queue_worker import event


def register(app,database,body,Invalid):
    def conversation(db,cid):
        if not db.execute('SELECT 1 FROM conversation WHERE id=?',(cid,)).fetchone():
            raise Invalid('not_found','Conversazione non trovata.',404)
        if db.execute('SELECT 1 FROM council WHERE conversation_id=?',(cid,)).fetchone():
            raise Invalid('invalid_summary','Il consiglio usa carte e sintesi proprie.')

    def snapshot(db,row):
        return {'id':row['id'],'version':row['version'],'created_at':row['created_at'],
                'state':'active' if row['scope']==store.summary_scope(db,row['conversation_id']) else 'stale',
                **json.loads(row['payload'])}

    @app.get('/api/conversations/<cid>/summaries')
    def summary_list(cid):
        with closing(store.connect(database)) as db:
            conversation(db,cid)
            rows=db.execute('SELECT * FROM conversation_summary WHERE conversation_id=? ORDER BY version',(cid,)).fetchall()
            return jsonify(summaries=[{**snapshot(db,r),'current':i==len(rows)-1} for i,r in enumerate(rows)])

    @app.post('/api/conversations/<cid>/summaries')
    def regenerate(cid):
        rid=body().get('request_id')
        if not isinstance(rid,str) or not rid.strip() or len(rid)>120:
            raise Invalid('invalid_summary','Chiave richiesta.')
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE')
            conversation(db,cid)
            old=db.execute('SELECT * FROM conversation_summary WHERE request_id=?',(rid,)).fetchone()
            if old:
                if old['conversation_id']!=cid:
                    raise Invalid('request_conflict','Chiave usata in un’altra conversazione.',409)
                return jsonify(snapshot(db,old))
            history,excluded=store.authorized_history(db,cid)
            older=history[:-8]
            selected=older[-12:]
            excerpts=[{'message_id':m['id'],'author':m['author'],'mode':m['mode'],
                       'text':m['text'][:240], 'partial':len(m['text'])>240,
                       'source_sha256':hashlib.sha256(m['text'].encode()).hexdigest()} for m in selected]
            payload={'method':'extractive-v1','coverage':'At most 12 older messages, first 240 characters each; newest 8 retained in full. No semantic synthesis or confirmed decisions.',
                     'excerpts':excerpts,'covered_message_ids':[m['id'] for m in selected],
                     'omitted_message_ids':[m['id'] for m in older[:-12]],
                     'excluded_history':excluded,'retained_message_ids':[m['id'] for m in history[-8:]]}
            version=db.execute('SELECT coalesce(max(version),0)+1 FROM conversation_summary WHERE conversation_id=?',(cid,)).fetchone()[0]
            ident=store.uid()
            db.execute('INSERT INTO conversation_summary VALUES (?,?,?,?,?,?,?)',(ident,rid,cid,version,store.summary_scope(db,cid),store.encoded(payload),store.now()))
            for run in db.execute("SELECT * FROM run WHERE mode='real' AND state IN ('running','cancel_requested')").fetchall():
                if store.context_stale(db,json.loads(run['manifest'])):
                    db.execute("UPDATE run SET state='cancel_requested',cancel_requested=1 WHERE id=?",(run['id'],))
                    event(db,run,'context_changed',{'stop_requested':True,'remote_cancel_verified':False})
            return jsonify(snapshot(db,db.execute('SELECT * FROM conversation_summary WHERE id=?',(ident,)).fetchone())),201
