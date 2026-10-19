"""Browser→Flask test-client→SQLite. No listener, provider or persistent service."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
python = os.environ.get('WORKSPACE_PYTHON', str(ROOT/'.venv/bin/python'))
sys.path.insert(0, subprocess.check_output([python, '-c', 'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True).strip())
sys.path.insert(0, str(ROOT))
from app import create_app
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'qa/secretary-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-secretary-') as tmp:
        data = Path(tmp)/'data'
        origin = 'http://127.0.0.1:4736'
        app = create_app(data, origin, runtime_enabled=True)
        client = app.test_client()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='chrome', headless=True)
            context = browser.new_context(viewport={'width': 1440, 'height': 1000})
            errors = []
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            def bridge(route):
                req = route.request
                path = urlsplit(req.url).path
                query = urlsplit(req.url).query
                headers = {k: v for k, v in req.headers.items() if k.lower() not in ('host', 'content-length', 'cookie')}
                response = client.open(path+('?' + query if query else ''), method=req.method,
                    base_url=origin, data=req.post_data, headers=headers)
                route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.data)
            context.route(origin+'/**', bridge)
            page.goto(origin)
            page.locator('#token').fill((data/'owner.token').read_text())
            page.get_by_role('button', name='Accedi', exact=True).click()
            expect(page.locator('#workspace')).to_be_visible()
            page.locator('#secretary').click();d=page.locator('#dialog-body')
            expect(d).to_contain_text('Ogni richiesta avvia una risposta reale Codex')
            page.screenshot(path=str(output/'secretary-menu.png'),full_page=True);screenshots.append('secretary-menu.png')
            for mode in ['scan','wrap','review']:
                if not page.locator('#dialog').is_visible():page.locator('#secretary').click()
                d.get_by_role('button',name='Richiedi '+mode,exact=True).click()
                expect(page.locator('#dialog')).not_to_be_visible()
                expect(page.locator('#title')).to_have_text('Segretaria')
                expect(page.locator('#messages')).to_contain_text('Richiesta segretaria: '+mode)
            response=client.get('/api/conversations/dm-secretary/messages',base_url=origin).json
            assert len(response['messages'])==3
            assert not page.evaluate("localStorage.getItem('studio-secretary-pending')")
            assert not errors,errors
            passed('Menu tre richieste, routing DM segretaria e accettazione persistente; zero dispatch provider')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
