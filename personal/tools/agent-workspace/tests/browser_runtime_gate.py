"""Chrome + HTTP runtime UI gate with an injected TRANSPORT FIXTURE, never Codex.

The adapter below deliberately returns mode=real transport outcomes so the browser
exercises the production durable queue/UI contract. It is not live-provider evidence.
No production flag or adapter configuration is added. Temporary DB/server only.
"""
import argparse
import json
import os
import subprocess
import socket
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Match the existing browser gate: Playwright belongs to the calling Python;
# Flask/Waitress belong to the project's selected Python. No dependency install.
project_python = os.environ.get('WORKSPACE_PYTHON', str(ROOT / '.venv/bin/python'))
site_packages = subprocess.check_output([project_python, '-c', 'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True).strip()
sys.path.insert(0, site_packages)
sys.path.insert(0, str(ROOT))
from app import create_app
from queue_worker import Worker
import store
from waitress import create_server
from playwright.sync_api import sync_playwright, expect


class ControlledTransportFixture:
    def __init__(self):
        self.calls = []
        self.complete = threading.Event()
        self.finish_cancel = threading.Event()
        self.closed = threading.Event()

    def execute(self, prompt, on_event, stop_event, timeout):
        message = json.loads(prompt)['authorized_data']['current_message']
        self.calls.append(message)
        on_event({'type': 'thread.started', 'provider_thread_id': 'transport-fixture-thread'})
        if message == 'Transport fixture failure':
            return {'state': 'failed', 'error': 'fixture_transport_failure', 'text': ''}
        if message == 'Transport fixture partial':
            on_event({'type': 'text.partial', 'text': 'Frammento neutro della fixture di trasporto.'})
            # Hold the observable cancel_requested state until browser assertions finish.
            while not self.closed.wait(.02):
                if stop_event.is_set() and self.finish_cancel.is_set():
                    return {'state': 'needs_reconciliation', 'error': 'fixture_remote_stop_unverified',
                            'text': '', 'remote_cancel_verified': False}
            return {'state': 'needs_reconciliation', 'text': '', 'error': 'fixture_cleanup'}
        assert message == 'Transport fixture completion', message
        while not self.closed.wait(.02):
            if self.complete.is_set():
                return {'state': 'completed', 'text': 'Risposta neutra dalla fixture di trasporto.',
                        'provider_thread_id': 'transport-fixture-thread',
                        'usage': {'input_tokens': 1, 'output_tokens': 1}}
        return {'state': 'needs_reconciliation', 'text': '', 'error': 'fixture_cleanup'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True, help='New evidence directory; existing paths are refused')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    checks = []
    screenshots = {}

    def passed(scenario):
        checks.append({'scenario': scenario, 'result': 'PASS', 'transport': 'deterministic_fixture'})
        print('PASS: ' + scenario, flush=True)

    with tempfile.TemporaryDirectory(prefix='studio-browser-runtime-fixture-') as tmp:
        data = Path(tmp) / 'data'
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        origin = f'http://127.0.0.1:{port}'
        app = create_app(data, origin, runtime_enabled=True)
        adapter = ControlledTransportFixture()
        worker = Worker(app.config['DATABASE'], adapter=adapter)
        server = create_server(app, host='127.0.0.1', port=port, threads=4, asyncore_loop_timeout=.1)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        worker.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='chrome', headless=True)
                context = browser.new_context(viewport={'width': 1440, 'height': 1000})
                page = context.new_page()
                errors = []
                context.on('page', lambda p: p.on('pageerror', lambda e: errors.append(str(e))))
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(origin)
                page.locator('#token').fill((data / 'owner.token').read_text())
                page.get_by_role('button', name='Accedi', exact=True).click()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#runtime-mode')).to_contain_text('DM reali su richiesta')
                # Preserve the shipped P1 default; all actual runtime UI submits here
                # explicitly opt into the real transport contract.
                expect(page.locator('#fixture')).to_have_value('success')

                def switch(cid):
                    page.locator(f'button[data-cid="{cid}"]').click()
                    expect(page.locator('#status')).to_have_text('')

                def call(method, path, payload=None):
                    return page.evaluate('''async ({method,path,payload}) => {
                      const b=await (await fetch('/api/bootstrap')).json();
                      const response=await fetch(path,{method,headers:{'Content-Type':'application/json','X-CSRF-Token':b.csrf},...(payload===null?{}:{body:JSON.stringify(payload)})});
                      return {status:response.status,body:await response.json()};
                    }''', {'method': method, 'path': path, 'payload': payload})

                def send(message):
                    page.locator('#fixture').select_option('real')
                    page.locator('#draft').fill(message)
                    page.locator('#send').click()
                    expect(page.locator('#pending')).to_be_hidden()
                    expect(page.locator('#draft')).to_have_value('')

                project = call('POST', '/api/projects', {'name': 'Transport fixture project', 'brief': 'Brief neutro v1', 'conversations': ['dm-product']})['body']
                # Lost response after HTTP acceptance, same request recovered via GET.
                def lose_ack(route):
                    route.fetch()
                    route.abort('failed')
                page.route('**/api/conversations/dm-product/messages', lose_ack, times=1)
                page.locator('#fixture').select_option('real')
                page.locator('#draft').fill('Transport fixture completion')
                page.locator('#send').click()
                expect(page.locator('#pending')).to_be_visible()
                expect(page.locator('#status')).to_contain_text('Il testo è conservato')
                page.reload()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#messages')).to_contain_text('running', timeout=10000)
                expect(page.locator('#pending')).to_be_visible()
                page.locator('#retry').click()
                expect(page.locator('#pending')).to_be_hidden()
                assert len(adapter.calls) == 1
                passed('ACK perso dopo commit; reload e recupero della stessa chiave senza redispatch')

                switch('dm-ux')
                send('Transport fixture queued must never dispatch')
                expect(page.locator('#messages')).to_contain_text('queued')
                page.locator('#draft').fill('Bozza neutra UX conservata')
                switch('dm-product')
                expect(page.locator('#messages')).to_contain_text('running')
                page.close()
                page = context.new_page()
                page.goto(origin)
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#messages')).to_contain_text('running')
                switch('dm-ux')
                expect(page.locator('#messages')).to_contain_text('queued')
                expect(page.locator('#draft')).to_have_value('Bozza neutra UX conservata')
                page.get_by_role('button', name='Ferma run', exact=True).click()
                expect(page.locator('#messages')).to_contain_text('cancelled')
                page.reload()
                expect(page.locator('#workspace')).to_be_visible()
                switch('dm-ux')
                expect(page.locator('#messages')).to_contain_text('cancelled')
                assert len(adapter.calls) == 1
                passed('Running e queued tra switch/chiusura/reload; bozza isolata e stop queued senza dispatch')

                switch('dm-product')
                adapter.complete.set()
                expect(page.locator('#messages')).to_contain_text('completed', timeout=10000)
                expect(page.locator('#messages .message')).to_have_count(2)
                expect(page.locator('#status')).not_to_contain_text('queued')
                expect(page.locator('#messages .message').last.locator('.meta')).to_contain_text('Reale')
                expect(page.locator('#messages .message').first.locator('.meta')).to_contain_text('Tu')
                page.get_by_role('button', name='Esito e contesto', exact=True).first.click()
                expect(page.locator('#dialog-body')).to_contain_text('Runtime reale')
                expect(page.locator('#dialog-body')).to_contain_text('transport-fixture-thread')
                page.get_by_role('button', name='Aggiorna stato', exact=True).click()
                expect(page.locator('#dialog-body')).to_contain_text('completed')
                page.locator('#close-dialog').click()
                assert len(adapter.calls) == 1
                passed('Completamento dal transport fixture con attribuzione Reale/Tu e dettagli senza replay; non provider live')

                switch('dm-qa')
                send('Transport fixture failure')
                expect(page.locator('#messages')).to_contain_text('fixture_transport_failure', timeout=10000)
                expect(page.locator('#messages .message')).to_have_count(1)
                page.reload()
                expect(page.locator('#workspace')).to_be_visible()
                switch('dm-qa')
                expect(page.locator('#messages')).to_contain_text('failed')
                expect(page.locator('#messages')).to_contain_text('fixture_transport_failure')
                passed('Errore adapter fixture persistente dopo reload, nessuna risposta finale inventata')

                switch('dm-frontend')
                send('Transport fixture completion')
                expect(page.locator('#messages')).to_contain_text('completed', timeout=10000)
                expect(page.locator('#status')).to_contain_text('completed')
                expect(page.locator('#status')).not_to_contain_text('queued')
                screenshots['desktop-status-completed.png'] = page.screenshot(full_page=True)
                passed('Banner della richiesta corrente aggiornato da queued a completed tramite polling')

                switch('dm-product')
                send('Transport fixture partial')
                expect(page.locator('#messages')).to_contain_text('Frammento neutro', timeout=10000)
                expect(page.locator('#messages')).to_contain_text('Testo parziale · non è una risposta finale')
                expect(page.locator('#messages .message')).to_have_count(3)
                page.get_by_role('button', name='Ferma run', exact=True).click()
                expect(page.locator('#messages')).to_contain_text('cancel_requested')
                expect(page.locator('#messages')).to_contain_text('L’arresto remoto non è confermato')
                update = call('PUT', '/api/projects/' + project['id'], {'name': 'Transport fixture project', 'brief': 'Brief neutro v2', 'conversations': ['dm-product'], 'expected_revision': 1})
                assert update['status'] == 200, update
                switch('dm-ux')
                switch('dm-product')
                expect(page.locator('#messages')).to_contain_text('Contesto superato')
                expect(page.locator('#context')).to_contain_text('brief v2')
                screenshots['desktop-stale-cancel.png'] = page.screenshot(full_page=True)
                adapter.finish_cancel.set()
                expect(page.locator('#messages')).to_contain_text('needs_reconciliation', timeout=10000)
                expect(page.locator('#messages')).to_contain_text('fixture_remote_stop_unverified')
                page.reload()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#messages')).to_contain_text('needs_reconciliation')
                expect(page.locator('#messages')).to_contain_text('Contesto superato')
                page.get_by_role('button', name='Esito e contesto', exact=True).last.click()
                expect(page.locator('#dialog-body')).to_contain_text('needs_reconciliation')
                page.locator('#dialog-body').get_by_role('button', name='Riconcilia stato', exact=True).click()
                expect(page.locator('#dialog-body')).to_contain_text('needs_reconciliation')
                page.locator('#dialog-body').get_by_role('button', name='Aggiorna stato', exact=True).click()
                expect(page.locator('#dialog-body')).to_contain_text('needs_reconciliation')
                assert len(adapter.calls) == 4, adapter.calls
                page.locator('#close-dialog').click()
                passed('Partial distinto dal finale; stop running→cancel_requested→needs_reconciliation; brief stale e controlli dopo reload senza replay')

                switch('product-room')
                assert not page.locator('#real-option').evaluate('(o)=>o.disabled')
                before = len(adapter.calls)
                rejected = call('POST', '/api/conversations/dm-tech/messages', {'request_id': 'reject-tools', 'text': 'Richiesta neutra non supportata', 'mode': 'real', 'tools': ['shell']})
                assert rejected['status'] == 400 and rejected['body']['error']['code'] == 'unsupported_capability', rejected
                assert call('GET', '/api/requests/reject-tools')['status'] == 404
                assert len(adapter.calls) == before
                passed('Gruppi opt-in disponibili; strumenti rifiutati prima della persistenza e del dispatch')

                switch('dm-product')
                page.set_viewport_size({'width': 390, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile overflow'
                page.locator('#timeline').evaluate('(e)=>e.scrollTop=e.scrollHeight')
                expect(page.locator('#messages').get_by_role('button', name='Riconcilia stato', exact=True)).to_be_in_viewport()
                screenshots['mobile-reconciliation.png'] = page.screenshot(full_page=True)
                assert not errors, errors
                passed('Viewport 390px con stato persistente e controlli, nessun overflow o errore JS')
                browser.close()
            assert len(adapter.calls) == 4
        finally:
            adapter.closed.set()
            worker.close()
            server.task_dispatcher.shutdown()
            server._map.clear()
            thread.join(timeout=5)
            server.close()
            with socket.socket() as stopped_socket:
                assert stopped_socket.connect_ex(('127.0.0.1', port)) != 0, 'Owned HTTP socket still reachable'
            assert not thread.is_alive() and not worker.thread.is_alive()
        # Persist only after the complete gate succeeds; no credentials, prompts,
        # database paths or raw HTTP/session records are included in evidence.
        for filename, raw in screenshots.items():
            (args.output / filename).write_bytes(raw)
        summary = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'scope': 'browser_runtime_transport_fixture',
                   'live_provider_called': False, 'adapter': 'ControlledTransportFixture injected in test process only',
                   'real_label_meaning': 'Production UI mode=real exercised with deterministic fake adapter; not live provider evidence',
                   'remote_gates': 'open', 'dispatch_count': len(adapter.calls), 'checks': checks,
                   'screenshots': list(screenshots), 'owned_server_stopped': True, 'owned_http_socket_unreachable': True, 'worker_thread_stopped': True, 'temporary_data_removed': True}
    (args.output / 'results.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': len(checks), 'output': str(args.output)}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
