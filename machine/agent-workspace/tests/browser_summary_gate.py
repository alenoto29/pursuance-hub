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
    parser.add_argument('--output', type=Path, default=ROOT/'qa/summary-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-summary-') as tmp:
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
            csrf=client.get('/api/bootstrap',base_url=origin).json['csrf']
            def post(path,payload):
                return client.post(path,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
            for i in range(20):
                post('/api/conversations/dm-product/messages',{'request_id':str(i),'text':'Fonte fixture '+str(i)})
            page.reload();expect(page.locator('#workspace')).to_be_visible()
            page.locator('#summaries').click();d=page.locator('#dialog-body')
            expect(d).to_contain_text('Nessun riepilogo.')
            d.get_by_role('button',name='Rigenera riepilogo',exact=True).click()
            expect(d).to_contain_text('v1 · active · corrente')
            expect(d).to_contain_text('Coperti: 12 · omessi: 20 · esclusi: 0 · recenti interi: 8')
            expect(d).to_contain_text('Fonte:')
            page.screenshot(path=str(output/'desktop-summary.png'),full_page=True);screenshots.append('desktop-summary.png')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(output/'mobile-summary.png'),full_page=True);screenshots.append('mobile-summary.png')
            passed('Rigenerazione esplicita, fonti e copertura parziale dichiarate; nessun overflow390px')
            source=client.get('/api/conversations/dm-product/messages?limit=100',base_url=origin).json['messages'][0]['id']
            m=post('/api/memories',{'request_id':'m','conversation_id':'dm-product','source_message_id':source,'text':'Fatto da rimuovere'}).json
            post('/api/memories/'+m['id']+'/delete',{'expected_version':1})
            page.locator('#close-dialog').click();page.locator('#summaries').click()
            expect(d).to_contain_text('v1 · stale · corrente')
            d.get_by_role('button',name='Rigenera riepilogo',exact=True).click()
            expect(d).to_contain_text('v2 · active · corrente')
            first=d.locator('section').first
            expect(first).to_contain_text('Coperti: 0 · omessi: 0 · esclusi: 40')
            expect(first).not_to_contain_text('Fonte fixture')
            page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator('#summaries').click()
            expect(d).to_contain_text('v2 · active · corrente')
            page.locator('#close-dialog').click();page.locator('button[data-cid="dm-secretary"]').click();page.locator('#summaries').click()
            expect(d).to_contain_text('Nessun riepilogo.');expect(d).not_to_contain_text('Fonte fixture')
            assert not errors,errors
            passed('Cancellazione invalida; refresh esclude la storia e persiste; DM segretaria isolato')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
