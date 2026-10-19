"""Explicit owner-managed conversation memory. No provider, tools or auto-confirmation."""
import json
from contextlib import closing
from flask import jsonify, request
import store
from queue_worker import event


def register(app, database, body, Invalid):
    def fail(message, status=400):
        raise Invalid('invalid_memory', message, status)

    def snapshot(db, ident):
        row = db.execute('SELECT * FROM memory WHERE id=?', (ident,)).fetchone()
        if not row:
            fail('Memoria non trovata.', 404)
        revisions = [dict(r) for r in db.execute('SELECT version,text,state,created_at FROM memory_revision WHERE memory_id=? ORDER BY version', (ident,))]
        source = db.execute('SELECT id,conversation_id,author,mode,created_at FROM message WHERE id=?', (row['source_message_id'],)).fetchone()
        return {'id': ident, 'conversation_id': row['conversation_id'], 'source': dict(source),
                **revisions[-1], 'revisions': revisions}

    def changed(db, cid):
        db.execute('INSERT INTO memory_scope VALUES (?,1) ON CONFLICT(conversation_id) DO UPDATE SET generation=generation+1', (cid,))
        for r in db.execute("SELECT * FROM run WHERE mode='real' AND state IN ('running','cancel_requested')").fetchall():
            if store.context_stale(db, json.loads(r['manifest'])):
                db.execute("UPDATE run SET state='cancel_requested',cancel_requested=1 WHERE id=?", (r['id'],))
                event(db, r, 'context_changed', {'stop_requested': True, 'remote_cancel_verified': False})

    @app.get('/api/memories')
    def memories():
        cid = request.args.get('conversation_id')
        if not cid:
            fail('Conversazione richiesta.')
        with closing(store.connect(database)) as db:
            return jsonify(memories=[snapshot(db, r[0]) for r in db.execute('SELECT id FROM memory WHERE conversation_id=? ORDER BY rowid', (cid,))])

    @app.post('/api/memories')
    def propose():
        p = body()
        rid, mid, cid, text = [p.get(k) for k in ('request_id','source_message_id','conversation_id','text')]
        if (not all(isinstance(v, str) and v.strip() for v in (rid,mid,cid,text)) or len(rid)>120 or len(text)>8000):
            fail('Fonte, conversazione, chiave e testo richiesti; massimo 8000 caratteri.')
        payload = store.encoded({'source_message_id':mid,'conversation_id':cid,'text':text})
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT id,payload FROM memory WHERE request_id=?', (rid,)).fetchone()
            if old:
                if old['payload'] != payload:
                    fail('Chiave già usata con un altro intento.', 409)
                return jsonify(snapshot(db, old['id']))
            if not db.execute('SELECT 1 FROM message WHERE id=? AND conversation_id=?', (mid,cid)).fetchone():
                fail('La fonte deve appartenere alla conversazione scelta.')
            if db.execute('SELECT 1 FROM council WHERE conversation_id=?', (cid,)).fetchone():
                fail('Il consiglio usa un flusso distinto.')
            ident, now = store.uid(), store.now()
            db.execute('INSERT INTO memory VALUES (?,?,?,?,?,1,?)', (ident,rid,payload,cid,mid,now))
            db.execute("INSERT INTO memory_revision VALUES (?,1,?,'draft',?)", (ident,text,now))
            return jsonify(snapshot(db, ident)), 201

    def transition(ident, action):
        p = body()
        expected = p.get('expected_version')
        if type(expected) is not int or expected < 1:
            fail('Versione attesa richiesta.')
        if action == 'confirm' and p.get('confirm') is not True:
            fail('Conferma esplicita richiesta.')
        text = p.get('text') if action == 'correct' else None
        if action == 'correct' and (not isinstance(text,str) or not text.strip() or len(text)>8000):
            fail('Correzione richiesta, massimo 8000 caratteri.')
        state = {'confirm':'confirmed','correct':'draft','delete':'deleted'}[action]
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old = snapshot(db, ident)
            newtext = text if action == 'correct' else ('' if action == 'delete' else old['text'])
            if old['version'] == expected+1 and old['state'] == state and old['text'] == newtext:
                return jsonify(old)
            if old['version'] != expected or old['state'] == 'deleted':
                fail('Memoria aggiornata o eliminata: ricarica.', 409)
            if action == 'confirm' and old['state'] != 'draft':
                fail('Solo una proposta può essere confermata.', 409)
            version = expected+1
            db.execute('INSERT INTO memory_revision VALUES (?,?,?,?,?)', (ident,version,newtext,state,store.now()))
            db.execute('UPDATE memory SET active_version=? WHERE id=?', (version,ident))
            if action in ('correct','delete'):
                first = db.execute('SELECT seq FROM message WHERE id=?', (old['source']['id'],)).fetchone()[0]
                last = db.execute('SELECT max(seq) FROM message WHERE conversation_id=?', (old['conversation_id'],)).fetchone()[0]
                db.execute('INSERT INTO memory_exclusion VALUES (?,?,?,?)', (ident,version,first,last))
            changed(db, old['conversation_id'])
            return jsonify(snapshot(db, ident))

    @app.post('/api/memories/<ident>/confirm', endpoint='memory_confirm')
    def confirm(ident): return transition(ident, 'confirm')

    @app.post('/api/memories/<ident>/correct', endpoint='memory_correct')
    def correct(ident): return transition(ident, 'correct')

    @app.post('/api/memories/<ident>/delete', endpoint='memory_delete')
    def delete(ident): return transition(ident, 'delete')
