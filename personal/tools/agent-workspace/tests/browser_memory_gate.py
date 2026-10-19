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
    parser.add_argument('--output', type=Path, default=ROOT/'qa/memory-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-memory-') as tmp:
        data = Path(tmp)/'data'
        origin = 'http://127.0.0.1:4736'
        app = create_app(data, origin)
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
            page.locator('#draft').fill('Fatto vecchio fixture'); page.locator('#send').click()
            expect(page.locator('#draft')).to_have_value('')
            page.locator('#draft').fill('Bozza conservata')
            page.locator('#messages .message.owner').first.get_by_role('button',name='Proponi memoria',exact=True).click()
            d=page.locator('#dialog-body')
            d.get_by_label('Testo della memoria',exact=True).fill('Memoria vecchia fixture')
            d.get_by_role('button',name='Salva proposta',exact=True).click()
            expect(d).to_contain_text('v1 · draft'); expect(d).to_contain_text('Fonte:')
            expect(d).to_contain_text('Ambito: Head of Product')
            passed('Proposta v1 con fonte, ambito e retention; nessuna conferma implicita')
            d.get_by_role('button',name='Conferma memoria',exact=True).click()
            expect(d).to_contain_text('v2 · confirmed')
            page.locator('#close-dialog').click(); expect(page.locator('#draft')).to_have_value('Bozza conservata')
            page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator('#memories').click()
            expect(d).to_contain_text('v2 · confirmed')
            d.get_by_role('button',name='Correggi memoria',exact=True).click()
            d.get_by_label('Testo della memoria',exact=True).fill('Memoria corretta fixture')
            d.get_by_role('button',name='Salva proposta',exact=True).click()
            expect(d).to_contain_text('v3 · draft')
            d.get_by_role('button',name='Conferma memoria',exact=True).click()
            expect(d).to_contain_text('v4 · confirmed')
            expect(d).to_contain_text('Memoria corretta fixture')
            page.screenshot(path=str(output/'desktop-memory.png'),full_page=True); screenshots.append('desktop-memory.png')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(output/'mobile-memory.png'),full_page=True); screenshots.append('mobile-memory.png')
            passed('Conferma, reload e correzione da riconfermare v3→v4; 390px senza overflow')
            d.get_by_role('button',name='Elimina memoria',exact=True).click()
            d.get_by_role('button',name='Annulla eliminazione',exact=True).click()
            expect(d).to_contain_text('v4 · confirmed')
            d.get_by_role('button',name='Elimina memoria',exact=True).click()
            d.get_by_role('button',name='Conferma eliminazione',exact=True).click()
            expect(d).to_contain_text('v5 · deleted')
            expect(d.get_by_role('button',name='Conferma memoria',exact=True)).to_have_count(0)
            page.locator('#close-dialog').click()
            expect(page.locator('#messages .message')).to_have_count(2)
            page.locator('button[data-cid="dm-secretary"]').click();page.locator('#memories').click()
            expect(d).to_contain_text('Nessuna memoria.')
            expect(d).not_to_contain_text('Memoria corretta fixture')
            assert not errors,errors
            passed('Annulla/conferma eliminazione, storico conservato e DM segretaria isolato')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
