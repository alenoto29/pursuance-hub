"""Local fixture chat. Every reply is simulated, atomic and without external effects."""
import argparse
import hmac
import json
import re
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, jsonify, request, session, send_from_directory
from werkzeug.exceptions import HTTPException

import store
import council
import sharing
import memory
import summaries
import inbox
import secretary_documents
import operational_tasks
import context as prompt_context
from queue_worker import event as run_event


class Invalid(Exception):
    def __init__(self, code, message, status=400):
        self.code, self.message, self.status = code, message, status


def text(value, label, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Invalid('invalid_input', f'{label}: richiesto testo da 1 a {limit} caratteri.')
    return value.strip()


def string_list(value):
    if not isinstance(value, list) or any(not isinstance(v, str) for v in value) or len(value) != len(set(value)):
        raise Invalid('invalid_input', 'Selezione non valida.')
    return value


def create_app(data_dir=None, origin='http://127.0.0.1:4736', runtime_enabled=False, tailscale_owner=None):
    remote = tailscale_owner is not None
    if remote:
        host = urlsplit(origin).hostname or ''
        if (not isinstance(tailscale_owner, str) or not tailscale_owner.strip()
                or tailscale_owner != tailscale_owner.strip() or not tailscale_owner.isascii()
                or any(c.isspace() for c in tailscale_owner)
                or not re.fullmatch(r'[a-z0-9-]+\.[a-z0-9-]+\.ts\.net', host)
                or origin != 'https://' + host):
            raise ValueError('Remote access requires exact HTTPS ts.net origin and owner login.')
    elif not re.fullmatch(r'http://127\.0\.0\.1:[0-9]{1,5}', origin):
        raise ValueError('Local access requires loopback HTTP; remote access requires tailscale_owner.')
    data = Path(data_dir or store.ROOT / 'data').resolve()
    data.mkdir(parents=True, exist_ok=True, mode=0o700)
    data.chmod(0o700)
    database = data / 'workspace.sqlite3'
    store.initialize(database)
    for name in ('session.key', 'owner.token'):
        target = data / name
        if not target.exists():
            with target.open('x') as stream:
                stream.write(secrets.token_urlsafe(48))
        target.chmod(0o600)
    app = Flask(__name__, static_folder=None)
    app.config.update(SECRET_KEY=(data / 'session.key').read_text(), MAX_CONTENT_LENGTH=128_000,
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Strict',
                      SESSION_COOKIE_SECURE=remote,
                      SESSION_COOKIE_NAME='__Host-agent_workspace' if remote else 'agent_workspace_' + origin.rsplit(':', 1)[-1], PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
                      DATABASE=database, ORIGIN=origin)

    def body():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            raise Invalid('invalid_json', 'JSON object richiesto.')
        return payload

    @app.before_request
    def authorize():
        if remote:
            # Only Serve on this host is trusted. No X-Forwarded-For/Host trust.
            # Processes under the same Mac account remain outside this boundary.
            if request.remote_addr != '127.0.0.1':
                raise Invalid('untrusted_proxy', 'Ingresso privato non valido.', 403)
            identity = request.headers.get('Tailscale-User-Login', '')
            if not hmac.compare_digest(identity.encode('utf-8'), tailscale_owner.encode('utf-8')):
                raise Invalid('owner_denied', 'Identità privata non autorizzata.', 403)
        if request.host_url.rstrip('/') != origin:
            raise Invalid('untrusted_host', 'Host non consentito.', 403)
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            if request.headers.get('Origin') != origin:
                raise Invalid('origin_denied', 'Origine non consentita.', 403)
        public = request.path in ('/', '/login') or request.path.startswith('/static/')
        if not public:
            with closing(store.connect(database)) as db:
                valid = db.execute('SELECT 1 FROM owner_session WHERE id=? AND expires_at>?', (session.get('sid', ''), time.time())).fetchone()
            if not valid:
                session.clear()
                raise Invalid('unauthorized', 'Accedi con il token locale.', 401)
        if not public and request.method not in ('GET', 'HEAD', 'OPTIONS'):
            if not hmac.compare_digest(request.headers.get('X-CSRF-Token', ''), session.get('csrf', '-')):
                raise Invalid('csrf_denied', 'Sessione non valida. Accedi di nuovo.', 403)

    @app.after_request
    def headers(response):
        response.headers.update({'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
            'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"})
        return response

    @app.errorhandler(Invalid)
    def invalid(error):
        return jsonify(error={'code': error.code, 'message': error.message}), error.status

    @app.errorhandler(council.Error)
    def council_error(error):
        return jsonify(error={'code': error.code, 'message': error.message}), error.status

    @app.errorhandler(sqlite3.IntegrityError)
    def constraint(error):
        return jsonify(error={'code': 'constraint_conflict', 'message': 'Riferimento o versione non valido.'}), 409

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error={'code': 'http_error', 'message': error.description}), error.code

    @app.get('/')
    def index():
        return send_from_directory(store.ROOT / 'static', 'index.html')

    @app.get('/static/<path:name>')
    def static(name):
        return send_from_directory(store.ROOT / 'static', name)

    @app.post('/login')
    def login():
        token = body().get('token')
        if not isinstance(token, str) or not hmac.compare_digest(token, (data / 'owner.token').read_text()):
            raise Invalid('unauthorized', 'Token non valido.', 401)
        session.clear()
        session.update(sid=secrets.token_urlsafe(32), csrf=secrets.token_urlsafe(32))
        with closing(store.connect(database)) as db, db:
            db.execute('DELETE FROM owner_session WHERE expires_at<?', (time.time(),))
            db.execute('INSERT INTO owner_session VALUES (?,?)', (session['sid'], time.time() + 8 * 3600))
        session.permanent = True
        return jsonify(csrf=session['csrf'])

    @app.post('/logout')
    def logout():
        with closing(store.connect(database)) as db, db:
            db.execute('DELETE FROM owner_session WHERE id=?', (session.get('sid', ''),))
        session.clear()
        return jsonify(ok=True)

    @app.get('/api/bootstrap')
    def bootstrap():
        with closing(store.connect(database)) as db:
            workers = [dict(r) for r in db.execute('SELECT * FROM worker ORDER BY rowid')]
            for worker in workers:
                p = db.execute('SELECT * FROM profile WHERE worker_id=? AND version=?', (worker['id'], worker['active_profile'])).fetchone()
                worker.update(instructions=p['instructions'], manifest=json.loads(p['manifest']))
            conversations = [dict(r) for r in db.execute('SELECT * FROM conversation ORDER BY rowid')]
            for c in conversations:
                c['members'] = [r[0] for r in db.execute('SELECT worker_id FROM membership WHERE conversation_id=? ORDER BY rowid', (c['id'],))]
            return jsonify(workers=workers, conversations=conversations, csrf=session['csrf'], mode='mixed' if runtime_enabled else 'simulation', capabilities={'real_dm': runtime_enabled, 'real_group': runtime_enabled, 'council': runtime_enabled, 'tools': False, 'remote_cancel': False})

    def conversation(db, cid):
        row = db.execute('SELECT * FROM conversation WHERE id=?', (cid,)).fetchone()
        if not row:
            raise Invalid('not_found', 'Conversazione non trovata.', 404)
        return row

    @app.post('/api/conversations')
    def create_group():
        payload = body()
        members = string_list(payload.get('members'))
        coordinator = payload.get('coordinator')
        name = text(payload.get('name'), 'Nome', 120)
        if not members or not set(members) <= set(store.WORKERS) or coordinator not in members:
            raise Invalid('invalid_members', 'Membri e coordinatore devono appartenere al gruppo.')
        cid = store.uid()
        with closing(store.connect(database)) as db, db:
            db.execute('INSERT INTO conversation VALUES (?,?,?,?)', (cid, name, 'group', coordinator))
            db.executemany('INSERT INTO membership VALUES (?,?)', [(cid, m) for m in members])
        return jsonify(id=cid), 201

    def number(name, default):
        try:
            value = int(request.args.get(name, default))
            if value < 0:
                raise ValueError()
            return value
        except ValueError:
            raise Invalid('invalid_cursor', 'Cursor non valido.')

    @app.get('/api/conversations/<cid>/messages')
    def messages(cid):
        before, limit = number('before', 2**63-1), min(number('limit', 30), 100)
        if limit == 0:
            raise Invalid('invalid_cursor', 'limit deve essere positivo.')
        with closing(store.connect(database)) as db:
            db.execute('BEGIN')  # Page and event cursor must refer to one snapshot.
            conversation(db, cid)
            rows = [dict(r) for r in db.execute('SELECT * FROM message WHERE conversation_id=? AND seq<? ORDER BY seq DESC LIMIT ?', (cid, before, limit))][::-1]
            cursor = db.execute('SELECT coalesce(max(cursor),0) FROM event WHERE conversation_id=?', (cid,)).fetchone()[0]
            return jsonify(messages=rows, before=rows[0]['seq'] if len(rows) == limit and rows else None, cursor=cursor,
                           context=store.project_context(db, cid), shared_excerpts=store.shared_context(db, cid), memories=store.memory_context(db, cid))

    @app.get('/api/events')
    def events():
        after = number('after', 0)
        cid = request.args.get('conversation_id', '')
        with closing(store.connect(database)) as db:
            conversation(db, cid)
            rows = [dict(r) for r in db.execute('SELECT * FROM event WHERE cursor>? AND conversation_id=? ORDER BY cursor LIMIT 100', (after, cid))]
            return jsonify(events=rows, cursor=rows[-1]['cursor'] if rows else after)

    def result(db, rid):
        runs = []
        for row in db.execute('SELECT * FROM run WHERE request_id=? ORDER BY rowid', (rid,)):
            r = dict(row)
            r.pop('prompt', None)
            r['manifest'] = json.loads(r['manifest'])
            r['usage'] = json.loads(r['usage']) if r['usage'] else None
            r['unknown_archive'] = store.unknown_archive(db, r['id'])
            r['context_stale'] = store.context_stale(db, r['manifest'])
            r['events'] = [{**dict(e), 'data': json.loads(e['data'])} for e in db.execute('SELECT * FROM run_event WHERE run_id=? ORDER BY seq', (r['id'],))]
            runs.append(r)
        return {'request_id': rid, 'messages': [dict(r) for r in db.execute('SELECT * FROM message WHERE request_id=? ORDER BY seq', (rid,))],
                'runs': runs, 'expected': len(runs), 'completed': sum(r['state'] == 'completed' for r in runs),
                'failed': sum(r['state'] in ('failed', 'cancelled', 'needs_reconciliation') for r in runs), 'mode': runs[0]['mode'] if runs else 'simulation'}

    @app.post('/api/conversations/<cid>/messages')
    def send(cid, payload=None, secretary_mode=None):
        p = body() if payload is None else payload
        rid = text(p.get('request_id'), 'request_id', 120)
        message = text(p.get('text'), 'Messaggio', 8000)
        recipients = string_list(p.get('recipients', []))
        reply = p.get('reply_to')
        if reply is not None and not isinstance(reply, str):
            raise Invalid('invalid_reply', 'reply_to non valido.')
        fixture = p.get('fixture', 'success')
        if fixture not in ('success', 'error', 'interrupt'):
            raise Invalid('invalid_fixture', 'Fixture non valida.')
        canonical = store.encoded({'conversation_id': cid, 'text': message, 'recipients': sorted(recipients), 'reply_to': reply, 'fixture': fixture})
        if secretary_mode:
            canonical = store.encoded({**json.loads(canonical), 'secretary_mode':secretary_mode})
        mode = p.get('mode', 'simulation')
        if mode not in ('simulation', 'real'):
            raise Invalid('invalid_mode', 'Modalità non valida.')
        if p.get('tools'):
            raise Invalid('unsupported_capability', 'Strumenti non disponibili: nessuna esecuzione avviata.')
        if mode == 'real':
            canonical = store.encoded({**json.loads(canonical), 'mode': 'real'})
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT payload FROM request WHERE id=?', (rid,)).fetchone()
            if old:
                if old[0] != canonical:
                    raise Invalid('request_conflict', 'Chiave già usata con un altro messaggio.', 409)
                return jsonify(result(db, rid))
            c = conversation(db, cid)
            if db.execute('SELECT 1 FROM council WHERE conversation_id=?', (cid,)).fetchone():
                raise Invalid('unsupported_capability', 'Usa la vista consiglio per risposte e revisioni.')
            if mode == 'real' and (not runtime_enabled or fixture != 'success'):
                raise Invalid('unsupported_capability', 'Runtime reale non abilitato oppure fixture incompatibile.')
            members = [r[0] for r in db.execute('SELECT worker_id FROM membership WHERE conversation_id=? ORDER BY rowid', (cid,))]
            targets = [wid for wid in members if wid in recipients] if recipients else [c['coordinator']]
            if not set(recipients) <= set(members):
                raise Invalid('invalid_recipient', 'Destinatario esterno alla conversazione.')
            if reply and not db.execute('SELECT 1 FROM message WHERE id=? AND conversation_id=?', (reply, cid)).fetchone():
                raise Invalid('invalid_reply', 'Rispondi a un messaggio di questa conversazione.')
            try:
                manifests = {w: store.validate_sources(db, w) for w in targets}
            except ValueError as e:
                raise Invalid('profile_unavailable', str(e), 409)
            contexts = store.project_context(db, cid)
            real_context = {}
            if mode == 'real':
                try:
                    real_context = {w: prompt_context.assemble(db, cid, w, message, reply, secretary_mode=secretary_mode) for w in targets}
                except OverflowError as e:
                    raise Invalid('context_limit', str(e), 413)
                except (ValueError, OSError) as e:
                    raise Invalid('profile_unavailable', str(e), 409)
            mid = store.uid()
            db.execute('INSERT INTO request VALUES (?,?,?,?)', (rid, cid, canonical, store.now()))
            db.execute('INSERT INTO message(id,conversation_id,author,text,reply_to,request_id,mode,created_at) VALUES (?,?,NULL,?,?,?,?,?)', (mid, cid, message, reply, rid, 'owner', store.now()))
            for wid in targets:
                if mode == 'real':
                    prompt, manifest = real_context[wid]
                    run_id = store.uid()
                    db.execute('INSERT INTO run(id,request_id,worker_id,profile_version,state,manifest,mode,prompt) VALUES (?,?,?,?,?,?,?,?)', (run_id, rid, wid, manifest['profile_version'], 'queued', store.encoded(manifest), 'real', prompt))
                    run_event(db, {'id': run_id, 'request_id': rid}, 'queued')
                    continue
                manifest = {**manifests[wid], 'conversation_id': cid, 'reply_to': reply, 'projects': contexts, 'shared_excerpts': store.shared_context(db, cid), 'memories': store.memory_context(db, cid), 'memory_generation': store.memory_generation(db,cid), 'mode': 'simulation', 'history_scope': cid}
                answer_id = None
                state = {'success': 'completed', 'error': 'failed', 'interrupt': 'cancelled'}[fixture]
                if fixture == 'success':
                    answer_id = store.uid()
                    name = db.execute('SELECT name FROM worker WHERE id=?', (wid,)).fetchone()[0]
                    answer = f'Risposta simulata · {name}. Messaggio ricevuto. Nessun modello o strumento eseguito.'
                    db.execute('INSERT INTO message(id,conversation_id,author,text,reply_to,request_id,mode,created_at) VALUES (?,?,?,?,?,?,?,?)', (answer_id, cid, wid, answer, mid, rid, 'simulation', store.now()))
                db.execute('INSERT INTO run(id,request_id,worker_id,profile_version,state,manifest,message_id,mode) VALUES (?,?,?,?,?,?,?,?)', (store.uid(), rid, wid, manifest['profile_version'], state, store.encoded(manifest), answer_id, 'simulation'))
            db.execute('INSERT INTO event(conversation_id,request_id) VALUES (?,?)', (cid, rid))
            return jsonify(result(db, rid)), 201

    @app.get('/api/requests/<rid>')
    def get_request(rid):
        with closing(store.connect(database)) as db:
            if not db.execute('SELECT 1 FROM request WHERE id=?', (rid,)).fetchone():
                raise Invalid('not_found', 'Richiesta non trovata.', 404)
            return jsonify(result(db, rid))

    @app.post('/api/runs/<run_id>/cancel')
    def cancel(run_id):
        body()
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            r = db.execute('SELECT * FROM run WHERE id=?', (run_id,)).fetchone()
            if not r:
                raise Invalid('not_found', 'Run non trovata.', 404)
            if r['mode'] == 'real' and r['state'] in ('queued', 'running', 'cancel_requested'):
                state = 'cancelled' if r['state'] == 'queued' else 'cancel_requested'
                db.execute('UPDATE run SET state=?,cancel_requested=1 WHERE id=?', (state, run_id))
                run_event(db, r, state, {'remote_cancel_verified': False, 'before_dispatch': state == 'cancelled'})
            return jsonify(result(db, r['request_id']))

    @app.post('/api/runs/<run_id>/archive-unknown')
    def archive_unknown(run_id):
        p = body()
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            try:
                archival = store.abandon_legacy_unknown(db, run_id, p.get('reason'),
                    p.get('acknowledge_remote_unknown'), p.get('allow_new_work'), p.get('confirm_run_id'))
            except ValueError as error:
                raise Invalid('archive_denied', str(error), 409)
            return jsonify(archive=archival)

    @app.post('/api/runs/<run_id>/reconcile')
    def reconcile(run_id):
        body()
        with closing(store.connect(database)) as db, db:
            r = db.execute('SELECT * FROM run WHERE id=?', (run_id,)).fetchone()
            if not r:
                raise Invalid('not_found', 'Run non trovata.', 404)
            if not store.unknown_archive(db, run_id):
                run_event(db, r, 'reconcile', {'remote_status_supported': False, 'replayed': False})
            return jsonify(result(db, r['request_id']))

    @app.get('/api/councils')
    def councils():
        with closing(store.connect(database)) as db, db:
            return jsonify(councils=council.list_councils(db))

    @app.get('/api/councils/<council_id>')
    def council_snapshot(council_id):
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            return jsonify(council.get(db, council_id))

    @app.post('/api/councils')
    def council_create():
        payload = body()
        if not runtime_enabled:
            raise Invalid('unsupported_capability', 'Consiglio reale non abilitato.')
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            return jsonify(council.create(db, payload)), 201

    @app.post('/api/councils/<council_id>/<action>')
    def council_action(council_id, action):
        payload = body()
        handler = {'answer': council.answer, 'revise': council.revise, 'cancel': council.stop}.get(action)
        if not handler:
            raise Invalid('not_found', 'Azione non trovata.', 404)
        if action != 'cancel' and not runtime_enabled:
            raise Invalid('unsupported_capability', 'Consiglio reale non abilitato.')
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            return jsonify(handler(db, council_id, payload))

    @app.get('/api/projects')
    def projects():
        with closing(store.connect(database)) as db:
            rows = [dict(r) for r in db.execute('SELECT * FROM project ORDER BY rowid')]
            for p in rows:
                p['revisions'] = [dict(r) for r in db.execute('SELECT * FROM brief_revision WHERE project_id=? ORDER BY revision', (p['id'],))]
                p['conversations'] = [r[0] for r in db.execute('SELECT conversation_id FROM context_grant WHERE project_id=? AND active=1', (p['id'],))]
            return jsonify(projects=rows)

    def save_project(pid=None):
        p = body()
        name, brief = text(p.get('name'), 'Nome', 120), text(p.get('brief'), 'Brief', 24000)
        grants = string_list(p.get('conversations', []))
        with closing(store.connect(database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            for cid in grants:
                conversation(db, cid)
            if pid is None:
                pid = store.uid()
                db.execute('INSERT INTO project VALUES (?,?)', (pid, name))
                revision = 1
            else:
                if not db.execute('SELECT 1 FROM project WHERE id=?', (pid,)).fetchone():
                    raise Invalid('not_found', 'Progetto non trovato.', 404)
                revision = db.execute('SELECT max(revision) FROM brief_revision WHERE project_id=?', (pid,)).fetchone()[0] + 1
                if p.get('expected_revision') != revision - 1:
                    raise Invalid('revision_conflict', 'Brief aggiornato altrove: ricarica.', 409)
                db.execute('UPDATE project SET name=? WHERE id=?', (name, pid))
            db.execute('INSERT INTO brief_revision VALUES (?,?,?,?,?)', (store.uid(), pid, revision, brief, store.now()))
            existing = {r[0] for r in db.execute('SELECT conversation_id FROM context_grant WHERE project_id=? AND active=1', (pid,))}
            for cid in existing - set(grants):
                db.execute('UPDATE context_grant SET active=0 WHERE project_id=? AND conversation_id=? AND active=1', (pid, cid))
            for cid in set(grants) - existing:
                db.execute('INSERT INTO context_grant(project_id,conversation_id,active) VALUES (?,?,1)', (pid, cid))
            for run in db.execute("SELECT * FROM run WHERE mode='real' AND state IN ('running','cancel_requested')").fetchall():
                manifest = json.loads(run['manifest'])
                if any(p['project_id'] == pid for p in manifest['projects']):
                    db.execute("UPDATE run SET state='cancel_requested',cancel_requested=1 WHERE id=?", (run['id'],))
                    run_event(db, run, 'context_changed', {'stop_requested': True, 'remote_cancel_verified': False})
        return jsonify(id=pid, revision=revision)

    app.add_url_rule('/api/projects', 'create_project', save_project, methods=['POST'])
    app.add_url_rule('/api/projects/<pid>', 'update_project', save_project, methods=['PUT'])
    @app.post('/api/secretary/<mode>')
    def secretary_recap(mode):
        if mode not in ('scan','wrap','review'):
            raise Invalid('invalid_mode','Scegli scan, wrap o review.')
        p=body()
        return send('dm-secretary', {'request_id':p.get('request_id'), 'text':'Richiesta segretaria: '+mode+'. Usa soltanto i record app autorizzati, con fonti e limiti espliciti.', 'mode':'real'}, secretary_mode=mode)

    sharing.register(app, database, body, Invalid)
    inbox.register(app, database, body, Invalid)
    secretary_documents.register(app, database, body, Invalid)
    operational_tasks.register(app, database, body, Invalid)
    memory.register(app, database, body, Invalid)
    summaries.register(app, database, body, Invalid)
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['serve', 'backup', 'restore', 'daily-backup', 'export'])
    parser.add_argument('--data-dir', type=Path, default=store.ROOT / 'data')
    parser.add_argument('--port', type=int, default=4736)
    parser.add_argument('--destination', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--mirror', type=Path, help='daily-backup: second destination (e.g. iCloud Drive folder)')
    parser.add_argument('--keep', type=int, default=14, help='daily-backup: newest backups kept in each destination')
    parser.add_argument('--force', action='store_true', help='daily-backup: create one even if today already has one')
    parser.add_argument('--runtime', choices=['simulation', 'codex'], default='simulation')
    parser.add_argument('--remote-origin', help='Exact private HTTPS ts.net origin; requires --tailscale-owner')
    parser.add_argument('--tailscale-owner', help='Exact Tailscale owner login; still requires owner token/session')
    args = parser.parse_args()
    if bool(args.remote_origin) != bool(args.tailscale_owner):
        parser.error('--remote-origin and --tailscale-owner must be supplied together')
    if args.command != 'serve' and (args.remote_origin or args.tailscale_owner):
        parser.error('Remote options apply only to serve')
    if args.command == 'serve':
        import fcntl
        import signal
        from waitress import serve
        args.data_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with (args.data_dir / 'instance.lock').open('w') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print(f'Studio già attivo su {args.data_dir.resolve()}: nessuna seconda istanza avviata.', flush=True)
                raise SystemExit(75)
            # SIGTERM (launchctl bootout/kill) → shutdown Waitress, then finally closes both workers.
            def terminate(*_):
                raise SystemExit(0)
            signal.signal(signal.SIGTERM, terminate)
            origin = args.remote_origin or f'http://127.0.0.1:{args.port}'
            app = create_app(args.data_dir, origin, runtime_enabled=args.runtime == 'codex', tailscale_owner=args.tailscale_owner)
            local_worker = operational_tasks.TaskWorker(app.config['DATABASE'])
            worker = None
            print(f'Studio · {args.runtime} · {origin}', flush=True)
            print(f'Token accesso: file {args.data_dir.resolve() / "owner.token"} (non salvare nel browser)', flush=True)
            try:
                local_worker.start()
                if args.runtime == 'codex':
                    from queue_worker import Worker
                    worker = Worker(app.config['DATABASE'])
                    worker.start()
                proxy = dict(trusted_proxy='127.0.0.1', trusted_proxy_count=1,
                             trusted_proxy_headers={'x-forwarded-proto'}, clear_untrusted_proxy_headers=True) if args.remote_origin else {}
                serve(app, host='127.0.0.1', port=args.port, threads=4, **proxy)
            finally:
                if worker:
                    worker.close()
                local_worker.close()
    elif args.command == 'backup':
        if args.destination is None or not (args.data_dir / 'workspace.sqlite3').is_file():
            parser.error('Existing DB and --destination required')
        store.backup(args.data_dir / 'workspace.sqlite3', args.destination)
    elif args.command in ('daily-backup', 'export'):
        import backup_ops
        if args.destination is None or not (args.data_dir / 'workspace.sqlite3').is_file() or args.keep < 1:
            parser.error('Existing DB, --destination and --keep >= 1 required')
        if args.command == 'export':
            backup_ops.export(args.data_dir / 'workspace.sqlite3', args.destination)
        else:
            backup_ops.daily(args.data_dir, args.destination, args.mirror, args.keep, args.force)
    else:
        if args.source is None or not args.source.is_file() or args.destination is None:
            parser.error('Existing --source and new --destination directory required')
        args.destination.mkdir(parents=True, exist_ok=False, mode=0o700)
        store.backup(args.source, args.destination / 'workspace.sqlite3')
        print('Restore completato. Nessun processo o dispatch avviato; credenziali nuove al prossimo serve.')


if __name__ == '__main__':
    main()
