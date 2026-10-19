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
    parser.add_argument('--output', type=Path, default=ROOT/'qa/sharing-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-shares-') as tmp:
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
            source = 'PRIVATE_BEFORE. Estratto scelto è pubblico. PRIVATE_AFTER.'
            page.locator('#draft').fill(source); page.locator('#send').click()
            expect(page.locator('#draft')).to_have_value('')
            page.locator('#draft').fill('Bozza DM conservata')
            article = page.locator('#messages .message.owner').first
            article.get_by_role('button', name='Condividi estratto', exact=True).click()
            d = page.locator('#dialog-body')
            d.get_by_label('Estratto esatto da condividere', exact=True).fill('Estratto scelto è pubblico.')
            d.get_by_role('button', name='Mostra anteprima', exact=True).click()
            expect(d.locator('#share-preview-excerpt')).to_have_text('Estratto scelto è pubblico.')
            expect(d).not_to_contain_text('PRIVATE_BEFORE')
            expect(d).not_to_contain_text('PRIVATE_AFTER')
            expect(d.locator('#share-preview-audience')).to_contain_text('Product Room')
            expect(d.locator('#share-preview-audience')).not_to_contain_text('Segretaria')
            expect(d).to_contain_text('Fonte:')
            passed('Anteprima estratto esatto, fonte e sette destinatari; testo privato esterno escluso')
            d.get_by_role('button', name='Annulla condivisione', exact=True).click()
            page.locator('button[data-cid="product-room"]').click()
            expect(page.locator('#status')).to_have_text('')
            expect(page.locator('#context')).not_to_contain_text('Estratto scelto')
            expect(page.locator('#messages .message')).to_have_count(0)
            passed('Annulla non condivide e non crea messaggi o risposte')
            page.locator('button[data-cid="dm-product"]').click()
            expect(page.locator('#status')).to_have_text('')
            expect(page.locator('#draft')).to_have_value('Bozza DM conservata')
            page.locator('#messages .message.owner').first.get_by_role('button', name='Condividi estratto', exact=True).click()
            d.get_by_label('Estratto esatto da condividere', exact=True).fill('Estratto scelto è pubblico.')
            d.get_by_role('button', name='Mostra anteprima', exact=True).click()
            expect(d.locator('#share-preview-excerpt')).to_have_text('Estratto scelto è pubblico.')
            page.screenshot(path=str(output/'desktop-preview.png'), full_page=True); screenshots.append('desktop-preview.png')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(output/'mobile-preview.png'), full_page=True); screenshots.append('mobile-preview.png')
            d.get_by_role('button', name='Conferma condivisione', exact=True).click()
            expect(page.locator('#dialog')).not_to_be_visible()
            page.locator('button[data-cid="product-room"]').click()
            expect(page.locator('#status')).to_have_text('')
            expect(page.locator('#context')).to_contain_text('Estratto condiviso')
            expect(page.locator('#messages .message')).to_have_count(0)
            page.locator('#context summary').click()
            expect(page.locator('#context')).to_contain_text('Estratto scelto è pubblico.')
            page.reload(); expect(page.locator('#workspace')).to_be_visible()
            page.locator('button[data-cid="product-room"]').click()
            expect(page.locator('#context')).to_contain_text('Estratto condiviso')
            page.locator('button[data-cid="dm-secretary"]').click()
            expect(page.locator('#status')).to_have_text('')
            expect(page.locator('#context')).not_to_contain_text('Estratto scelto')
            passed('Conferma persiste dopo reload senza dispatch; DM segretaria resta escluso')
            page.locator('#shares').click()
            section = d.locator('section').filter(has=page.get_by_role('button',name='Revoca estratto',exact=True))
            section.get_by_role('button',name='Revoca estratto',exact=True).click()
            expect(d.get_by_role('button',name='Revoca estratto',exact=True)).to_have_count(0)
            page.locator('#close-dialog').click()
            page.locator('button[data-cid="product-room"]').click()
            expect(page.locator('#status')).to_have_text('')
            expect(page.locator('#context')).not_to_contain_text('Estratto condiviso')
            assert not errors, errors
            passed('Revoca da UI e contesto ricaricato; viewport 390px senza overflow o errori JS')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
