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
    parser.add_argument('--output', type=Path, default=ROOT/'qa/inbox-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-inbox-') as tmp:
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
            page.locator('#draft').fill('Proposta fixture: tre colonne, verifica duplicati aperta.')
            page.locator('#send').click()
            message=page.locator('.message.owner').first
            message.get_by_role('button',name='Aggiungi a Inbox',exact=True).click()
            d=page.locator('#dialog-body')
            d.get_by_label('Testo della proposta',exact=True).fill('Verificare duplicati')
            d.get_by_label('Tipo',exact=True).select_option('pending')
            d.get_by_label('Data esplicita ISO con offset (facoltativa)',exact=True).fill('2026-10-20T15:00:00+02:00')
            d.get_by_label('Fuso IANA (solo con data)',exact=True).fill('Europe/Madrid')
            d.get_by_role('button',name='Salva proposta',exact=True).click()
            expect(d.locator('.inbox-card')).to_contain_text('Proposta · da confermare')
            expect(d).to_contain_text('20 ott 2026, 15:00 · Europe/Madrid')
            d.get_by_role('button',name='Conferma voce',exact=True).click()
            expect(d.locator('.inbox-card')).to_contain_text('Confermata · aperta')
            page.screenshot(path=str(output/'inbox-desktop.png'),full_page=True);screenshots.append('inbox-desktop.png')
            d.get_by_role('button',name='Apri fonte',exact=True).click()
            expect(page.locator('#messages')).to_contain_text('tre colonne')
            passed('Proposta e conferma esplicite, data con fuso e collegamento fonte')
            page.reload();expect(page.locator('#workspace')).to_be_visible()
            page.locator('#home').click()
            expect(d).to_contain_text('Verificare duplicati')
            d.get_by_role('button',name='Segna completata',exact=True).click()
            expect(d.locator('.inbox-card')).to_contain_text('Completata · dichiarata dall’owner')
            d.get_by_label('Filtra stato',exact=True).select_option('proposed')
            expect(d).to_contain_text('Nessuna voce.')
            d.get_by_label('Filtra stato',exact=True).select_option('completed')
            expect(d).to_contain_text('Verificare duplicati')
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(output/'inbox-390.png'),full_page=True);screenshots.append('inbox-390.png')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors,errors
            passed('Recupero da Home dopo reload, completamento owner, filtri e viewport390px')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
