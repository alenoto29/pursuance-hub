"""Explicit one-question Chrome→HTTP→queue→Codex→UI bridge. Calls live provider.

Run separately from fixture tests, never through unittest discovery. Uses temporary
DB/port and the normal production CLI with --runtime codex. Neutral prompt only.
"""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
PYTHON = os.environ.get('WORKSPACE_PYTHON', str(ROOT / '.venv/bin/python'))
PROMPT = 'Per un progetto fittizio di lista spesa personale, suggerisci un solo criterio di accettazione. Non usare strumenti.'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    screenshots = {}
    with tempfile.TemporaryDirectory(prefix='studio-browser-live-') as tmp:
        data = Path(tmp) / 'data'
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        origin = f'http://127.0.0.1:{port}'
        process = subprocess.Popen([PYTHON, 'app.py', 'serve', '--data-dir', str(data), '--port', str(port), '--runtime', 'codex'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    if urlopen(origin, timeout=.2).status == 200:
                        break
                except OSError:
                    time.sleep(.05)
            else:
                raise RuntimeError('Temporary live server failed to start')
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='chrome', headless=True)
                page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(origin)
                page.locator('#token').fill((data / 'owner.token').read_text())
                page.get_by_role('button', name='Accedi', exact=True).click()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#runtime-mode')).to_contain_text('DM reali su richiesta')
                page.locator('#fixture').select_option('real')
                page.locator('#draft').fill(PROMPT)
                with page.expect_response(lambda r: r.request.method == 'POST' and r.url.endswith('/api/conversations/dm-product/messages')) as accepted:
                    page.locator('#send').click()
                response = accepted.value
                assert response.status == 201
                submitted = response.json()
                rid = submitted['request_id']
                expect(page.locator('#pending')).to_be_hidden()
                expect(page.locator('#messages')).to_contain_text('completed', timeout=180000)
                expect(page.locator('#messages .message')).to_have_count(2)
                answer = page.locator('#messages .message').last
                expect(answer.locator('.meta')).to_contain_text('Reale')
                assert 'Simulata' not in answer.locator('.meta').inner_text()
                text = answer.locator('.bubble').inner_text()
                assert text.strip() and 'fixture di trasporto' not in text.lower()
                page.get_by_role('button', name='Esito e contesto', exact=True).last.click()
                expect(page.locator('#dialog-body')).to_contain_text('Runtime reale')
                expect(page.locator('#dialog-body')).to_contain_text('provider_thread_id')
                page.get_by_role('button', name='Aggiorna stato', exact=True).click()
                expect(page.locator('#dialog-body')).to_contain_text('completed')
                page.locator('#close-dialog').click()
                # Capture the reloaded durable state below, including a fresh status banner.
                page.reload()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#messages .message')).to_have_count(2)
                expect(page.locator('#messages')).to_contain_text(text)
                screenshots['desktop-completed.png'] = page.screenshot(full_page=True)
                recovered = page.evaluate('async rid => await (await fetch("/api/requests/"+encodeURIComponent(rid))).json()', rid)
                assert len(recovered['runs']) == 1 and len(recovered['messages']) == 2
                run = recovered['runs'][0]
                assert run['state'] == 'completed' and run['mode'] == 'real'
                assert run['id'] == submitted['runs'][0]['id']
                assert run['provider_thread_id'] and run['usage']
                assert run['manifest']['tools'] == [] and run['manifest']['conversation_id'] == 'dm-product'
                assert recovered['messages'][-1]['text'] == text
                # API read + reload did not reaccept or dispatch a second request/run.
                again = page.evaluate('async rid => await (await fetch("/api/requests/"+encodeURIComponent(rid))).json()', rid)
                assert again == recovered
                assert not errors, errors
                page.set_viewport_size({'width': 390, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                screenshots['mobile-reloaded.png'] = page.screenshot(full_page=True)
                browser.close()
            summary = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'scope': 'one_live_browser_runtime_bridge',
                       'live_provider_called': True, 'prompt': PROMPT, 'answer': text, 'mode': run['mode'], 'state': run['state'],
                       'single_request_single_run': True, 'same_run_after_reload_and_get': True,
                       'thread_id_present': bool(run['provider_thread_id']), 'usage_present': bool(run['usage']),
                       'tools': run['manifest']['tools'], 'history_scope': run['manifest']['history_scope'],
                       'prompt_sha256': run['manifest']['prompt_sha256'], 'ui_label': 'Reale',
                       'errors_js': errors, 'remote_gates': 'open', 'screenshots': list(screenshots)}
        finally:
            process.terminate()
            process.wait(timeout=20)
            with socket.socket() as stopped_socket:
                assert stopped_socket.connect_ex(('127.0.0.1', port)) != 0, 'Owned HTTP socket still reachable'
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, raw in screenshots.items():
        (args.output / filename).write_bytes(raw)
    summary.update(owned_server_stopped=True, owned_http_socket_unreachable=True, temporary_data_removed=True, result='PASS')
    (args.output / 'results.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'result': 'PASS', 'scope': summary['scope'], 'output': str(args.output)}), flush=True)


if __name__ == '__main__':
    main()
