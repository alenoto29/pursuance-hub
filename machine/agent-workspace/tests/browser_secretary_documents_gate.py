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
from queue_worker import Worker
sys.path.insert(0,str(ROOT/'tests'))
from test_council import brief, FixtureAdapter
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'qa/secretary-documents-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-secretary-documents-') as tmp:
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
            page.locator('#secretary').click()
            page.get_by_role('button',name='Prepara Product Room dalle fonti condivise',exact=True).click()
            d=page.locator('#dialog-body')
            expect(d).to_contain_text('Nessuna fonte condivisa.')
            d.get_by_label('Obiettivo della preparazione',exact=True).fill('Scelta fixture neutra')
            d.get_by_role('button',name='Salva preparazione locale',exact=True).click()
            expect(d).to_contain_text('Nessuna fonte selezionata.')
            d.get_by_role('button',name='Condividi con sette votanti e prepara form',exact=True).click()
            expect(d.get_by_label('Obiettivo',exact=True)).to_have_value('Scelta fixture neutra')
            expect(d.get_by_role('checkbox',name='Includi segretaria come verbalizzante · senza voto',exact=True)).to_be_checked()
            assert client.get('/api/councils',base_url=origin).json['councils']==[]
            passed('Preparazione senza fonti onesta, conferma destinatari e form senza avvio implicito')
            csrf=client.get('/api/bootstrap',base_url=origin).json['csrf']
            headers={'Origin':origin,'X-CSRF-Token':csrf}
            result=client.post('/api/councils',base_url=origin,json={'request_id':'fixture-council','conversation_id':'product-room','brief':brief(secretary=True)},headers=headers)
            assert result.status_code==201,result.json
            snapshot=result.json
            fake=FixtureAdapter(changes={'readiness':'REVISE','vote':'Dissent','blockers':['BLOCKER_BROWSER_887'],'amendments':['DISSENT_BROWSER_912']})
            worker=Worker(data/'workspace.sqlite3',fake)
            for _ in range(21):worker.tick()
            page.locator('#close-dialog').click()
            page.locator('#councils').click()
            d.get_by_role('button',name='Scegliere un formato per note di prova · completed',exact=True).click()
            d.get_by_role('button',name='Crea verbale segretaria',exact=True).click()
            expect(d.locator('.council-state')).to_contain_text('Verdetto: REVISE')
            d.get_by_text('Riserve e dissensi integrali',exact=True).click()
            expect(d).to_contain_text('DISSENT_BROWSER_912')
            expect(d).to_contain_text('BLOCKER_BROWSER_887')
            page.screenshot(path=str(output/'minutes-desktop.png'),full_page=True);screenshots.append('minutes-desktop.png')
            d.get_by_role('button',name='Apri consiglio fonte',exact=True).click()
            d.get_by_role('button',name='Verbali salvati',exact=True).click()
            d.get_by_role('button',name='completed · REVISE · active',exact=True).click()
            expect(d.locator('.council-state')).to_contain_text('REVISE')
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(output/'minutes-390.png'),full_page=True);screenshots.append('minutes-390.png')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert len(fake.prompts)==21
            assert not errors,errors
            passed('Verbale REVISE con blocker e dissenso, recupero persistente e viewport390px; solo trasporto fixture')
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'browser to Flask test-client and SQLite; intercepted HTTP, not network transport',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':0,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
