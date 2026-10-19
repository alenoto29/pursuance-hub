"""Owner-curated inbox. Sources remain scoped; no provider calls or automatic tasks."""
import json
from contextlib import closing
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from flask import jsonify
import store


def register(app, database, body, Invalid):
    def fail(message, status=400):
        raise Invalid('invalid_inbox', message, status)

    def source(db, mid):
        row = db.execute('SELECT * FROM message WHERE id=?', (mid,)).fetchone()
        if not row:
            fail('Fonte non trovata.', 404)
        return dict(row)

    def snapshot(db, row):
        result = dict(row)
        result.pop('payload')
        result['source'] = source(db, row['source_message_id'])
        return result

    @app.get('/api/messages/<mid>')
    def message_source(mid):
        with closing(store.connect(database)) as db:
            return jsonify(source(db, mid))

    @app.get('/api/messages/<mid>/sources')
    def recap_sources(mid):
        with closing(store.connect(database)) as db:
            message = source(db, mid)
            run = db.execute("SELECT manifest FROM run WHERE message_id=? AND worker_id='secretary' AND state='completed'", (mid,)).fetchone()
            if not run:
                return jsonify(sources=[])
            manifest = json.loads(run['manifest'])
            cid = message['conversation_id']
            history, _ = store.authorized_history(db, cid)
            allowed = {m['id'] for m in history}
            allowed.update(s['id'] for s in store.shared_context(db, cid))
            memories = {m['id']:m for m in store.memory_context(db, cid)}
            allowed.update(memories)
            allowed.update(p['brief_id'] for p in store.project_context(db, cid))
            records = manifest.get('secretary_recap', {}).get('records', [])
            return jsonify(sources=[r if r['source_id'] in allowed and (r['kind']!='confirmed_memory' or memories[r['source_id']]['version']==r['version']) else
                {'source_id':r['source_id'], 'kind':r['kind'], 'unavailable':True} for r in records])

    @app.get('/api/inbox')
    def listing():
        with closing(store.connect(database)) as db:
            return jsonify(items=[snapshot(db, r) for r in db.execute('SELECT * FROM inbox_item ORDER BY created_at DESC,id')])

    @app.post('/api/inbox', endpoint='inbox_propose')
    def propose():
        p = body()
        rid, mid, text, kind = [p.get(k) for k in ('request_id','source_message_id','text','kind')]
        if (not all(isinstance(v, str) and v.strip() for v in (rid,mid,text)) or
            len(rid)>120 or len(text)>8000 or kind not in ('decision','pending')):
            fail('Fonte, testo, tipo e chiave richiesti; massimo 8000 caratteri.')
        due, zone = p.get('due_at'), p.get('timezone')
        if due is not None or zone is not None:
            try:
                if not isinstance(due,str) or not isinstance(zone,str):
                    raise ValueError()
                parsed = datetime.fromisoformat(due)
                target = ZoneInfo(zone)
                if parsed.utcoffset() is None or parsed.astimezone(target).utcoffset() != parsed.utcoffset():
                    raise ValueError()
                due = parsed.astimezone(timezone.utc).isoformat()
            except (ValueError, ZoneInfoNotFoundError):
                fail('Data ISO con offset e fuso IANA coerenti richiesti; nessuna data viene dedotta.')
        payload = store.encoded({'source_message_id':mid,'text':text,'kind':kind,'due_at':due,'timezone':zone})
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT * FROM inbox_item WHERE request_id=?', (rid,)).fetchone()
            if old:
                if old['payload'] != payload:
                    fail('Chiave usata con un altro intento.', 409)
                return jsonify(snapshot(db,old))
            message = source(db, mid)
            if db.execute('SELECT 1 FROM council WHERE conversation_id=?', (message['conversation_id'],)).fetchone():
                fail('Il consiglio conserva le proprie decisioni di pianificazione.')
            ident, now = store.uid(), store.now()
            db.execute('''INSERT INTO inbox_item(id,request_id,payload,source_message_id,kind,text,due_at,timezone,created_at,updated_at)
                VALUES (?,?,?,?,?,?,?,?,?,?)''', (ident,rid,payload,mid,kind,text,due,zone,now,now))
            return jsonify(snapshot(db,db.execute('SELECT * FROM inbox_item WHERE id=?',(ident,)).fetchone())),201

    @app.post('/api/inbox/<ident>/state')
    def transition(ident):
        p = body()
        expected, state = p.get('expected_version'), p.get('state')
        if type(expected) is not int or expected<1 or state not in ('confirmed','completed') or p.get('confirm') is not True:
            fail('Conferma esplicita, versione e stato richiesti.')
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM inbox_item WHERE id=?',(ident,)).fetchone()
            if not row:
                fail('Voce non trovata.',404)
            if row['version']==expected+1 and row['state']==state:
                return jsonify(snapshot(db,row))
            required = 'proposed' if state=='confirmed' else 'confirmed'
            if row['version']!=expected or row['state']!=required:
                fail('Stato o versione cambiati: ricarica. Conferma prima di completare.',409)
            db.execute('UPDATE inbox_item SET state=?,version=version+1,updated_at=? WHERE id=?',(state,store.now(),ident))
            return jsonify(snapshot(db,db.execute('SELECT * FROM inbox_item WHERE id=?',(ident,)).fetchone()))
