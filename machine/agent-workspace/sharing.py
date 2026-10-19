"""Owner previews and confirms exact DM excerpts. No dispatch or history grant."""
import json
from contextlib import closing
from flask import jsonify
import store
from queue_worker import event


def register(app, database, body, Invalid):
    def fail(message, status=400, code='invalid_share'):
        raise Invalid(code, message, status)

    def audience(db, kind, ident):
        if kind == 'group':
            rows = db.execute("SELECT id AS conversation_id,NULL AS grant_id,name FROM conversation WHERE id=? AND kind='group'", (ident,)).fetchall()
        elif kind == 'project':
            if not db.execute('SELECT 1 FROM project WHERE id=?', (ident,)).fetchone():
                fail('Progetto non trovato.', 404)
            rows = db.execute('''SELECT c.id AS conversation_id,g.id AS grant_id,c.name
                FROM context_grant g JOIN conversation c ON c.id=g.conversation_id
                WHERE g.project_id=? AND g.active=1 ORDER BY c.id''', (ident,)).fetchall()
        else:
            fail('Scegli un gruppo o progetto.')
        result = []
        for r in rows:
            if db.execute('SELECT 1 FROM council WHERE conversation_id=?', (r['conversation_id'],)).fetchone():
                continue
            result.append({**dict(r), 'members': [m[0] for m in db.execute(
                'SELECT worker_id FROM membership WHERE conversation_id=? ORDER BY worker_id', (r['conversation_id'],))]})
        if not result:
            fail('Destinazione senza conversazioni autorizzate. I consigli usano un flusso distinto.')
        return result

    def snapshot(row):
        return {'id': row['id'], 'state': row['state'], **json.loads(row['preview']),
                'confirmed_at': row['confirmed_at']}

    def find(db, ident):
        row = db.execute('SELECT * FROM shared_excerpt WHERE id=?', (ident,)).fetchone()
        if not row:
            fail('Condivisione non trovata.', 404)
        return row

    def changed(db):
        # Never mutate pinned prompts. Stop any running work now using older scope;
        # queued work fails the same check before dispatch. Unknown stays blocking.
        for r in db.execute("SELECT * FROM run WHERE mode='real' AND state IN ('running','cancel_requested')").fetchall():
            if store.context_stale(db, json.loads(r['manifest'])):
                db.execute("UPDATE run SET state='cancel_requested',cancel_requested=1 WHERE id=?", (r['id'],))
                event(db, r, 'context_changed', {'stop_requested': True, 'remote_cancel_verified': False})

    @app.post('/api/shares/preview')
    def preview():
        p = body()
        rid, mid, excerpt = p.get('request_id'), p.get('source_message_id'), p.get('excerpt')
        kind, ident = p.get('destination_kind'), p.get('destination_id')
        if (not isinstance(rid, str) or not 1 <= len(rid) <= 120 or not rid.strip() or
            not isinstance(mid, str) or not isinstance(ident, str) or
            not isinstance(excerpt, str) or not excerpt.strip() or len(excerpt) > 8000 or
            kind not in ('group', 'project')):
            fail('Estratto, fonte, destinazione e chiave richiesti; massimo 8000 caratteri.')
        canonical = store.encoded({'source_message_id': mid, 'excerpt': excerpt,
                                   'destination_kind': kind, 'destination_id': ident})
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT * FROM shared_excerpt WHERE request_id=?', (rid,)).fetchone()
            if old:
                if old['payload'] != canonical:
                    fail('Chiave usata con un altro estratto o destinazione.', 409, 'request_conflict')
                return jsonify(snapshot(old))
            source = db.execute('''SELECT m.*,c.name,c.kind FROM message m
                JOIN conversation c ON c.id=m.conversation_id WHERE m.id=?''', (mid,)).fetchone()
            if not source or source['kind'] != 'dm' or excerpt not in source['text']:
                fail('Seleziona un estratto esatto da un messaggio DM esistente.')
            viewers = audience(db, kind, ident)
            destname = db.execute('SELECT name FROM ' + ('project' if kind == 'project' else 'conversation') + ' WHERE id=?', (ident,)).fetchone()[0]
            data = {'excerpt': excerpt, 'source': {'message_id': mid, 'conversation_id': source['conversation_id'],
                    'conversation_name': source['name'], 'author': source['author'], 'mode': source['mode'],
                    'created_at': source['created_at']},
                    'destination': {'kind': kind, 'id': ident, 'name': destname}, 'audience': viewers}
            sid = store.uid()
            db.execute('''INSERT INTO shared_excerpt(id,request_id,payload,source_message_id,excerpt,
                destination_kind,destination_id,preview,state,created_at) VALUES (?,?,?,?,?,?,?,?,'preview',?)''',
                (sid, rid, canonical, mid, excerpt, kind, ident, store.encoded(data), store.now()))
            return jsonify(snapshot(find(db, sid))), 201

    @app.post('/api/shares/<sid>/confirm')
    def confirm(sid):
        if body().get('confirm') is not True:
            fail('Conferma esplicita richiesta.')
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = find(db, sid)
            if row['state'] == 'revoked':
                fail('Condivisione revocata: crea una nuova anteprima.', 409)
            if row['state'] == 'preview':
                expected = json.loads(row['preview'])['audience']
                if audience(db, row['destination_kind'], row['destination_id']) != expected:
                    fail('Destinatari cambiati: crea una nuova anteprima.', 409, 'share_scope_changed')
                db.execute("UPDATE shared_excerpt SET state='confirmed',confirmed_at=? WHERE id=?", (store.now(), sid))
                changed(db)
            return jsonify(snapshot(find(db, sid)))

    @app.post('/api/shares/<sid>/revoke')
    def revoke(sid):
        body()
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            find(db, sid)
            db.execute("UPDATE shared_excerpt SET state='revoked' WHERE id=?", (sid,))
            changed(db)
            return jsonify(snapshot(find(db, sid)))

    @app.get('/api/shares')
    def shares():
        with closing(store.connect(database)) as db:
            return jsonify(shares=[snapshot(r) for r in db.execute('SELECT * FROM shared_excerpt ORDER BY rowid')])
