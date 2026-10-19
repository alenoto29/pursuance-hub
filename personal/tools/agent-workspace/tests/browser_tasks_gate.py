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
from operational_tasks import TaskWorker
import hashlib
import time
import threading
from wsgiref.simple_server import make_server, WSGIRequestHandler
sys.path.insert(0,str(ROOT/'tests'))
from test_council import brief, FixtureAdapter
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'qa/tasks-browser')
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks, screenshots = [], []
    def passed(name):
        checks.append({'scenario': name, 'result': 'PASS'})
        print('PASS: '+name, flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-tasks-') as tmp:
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
            lose_ack={'once':True}
            def bridge(route):
                req = route.request
                path = urlsplit(req.url).path
                query = urlsplit(req.url).query
                headers = {k: v for k, v in req.headers.items() if k.lower() not in ('host', 'content-length', 'cookie')}
                response = client.open(path+('?' + query if query else ''), method=req.method,
                    base_url=origin, data=req.post_data, headers=headers)
                if path=='/api/tasks' and req.method=='POST' and lose_ack['once']:
                    lose_ack['once']=False;route.abort('failed');return
                route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.data)
            context.route(origin+'/**', bridge)
            page.goto(origin)
            page.locator('#token').fill((data/'owner.token').read_text())
            page.get_by_role('button', name='Accedi', exact=True).click()
            expect(page.locator('#workspace')).to_be_visible()
            csrf=client.get('/api/bootstrap',base_url=origin).json['csrf']
            headers={'Origin':origin,'X-CSRF-Token':csrf}
            response=client.post('/api/councils',base_url=origin,json={'request_id':'fixture-council','conversation_id':'product-room','brief':brief(secretary=True)},headers=headers)
            assert response.status_code==201,response.json
            snapshot=response.json
            fake=FixtureAdapter(changes={'readiness':'REVISE','vote':'Dissent','blockers':['BLOCKER_TASK_BROWSER_771'],'amendments':['DISSENT_TASK_BROWSER_991']})
            provider_fixture=Worker(data/'workspace.sqlite3',fake)
            for _ in range(21):provider_fixture.tick()
            page.locator('#councils').click();d=page.locator('#dialog-body')
            d.get_by_role('button',name='Scegliere un formato per note di prova · completed',exact=True).click()
            d.get_by_role('button',name='Crea verbale segretaria',exact=True).click()
            d.get_by_role('button',name='Prepara incarico Markdown',exact=True).click()
            d.get_by_label('Obiettivo dell’incarico',exact=True).fill('Pacchetto Product Room · collaudo neutro')
            d.get_by_role('button',name='Mostra azione e fonti',exact=True).click()
            expect(d).to_contain_text('Responsabile: Segretaria')
            d.get_by_role('button',name='Assegna e autorizza esportazione',exact=True).click()
            expect(page.locator('#status')).to_contain_text('fetch')
            assert page.evaluate("!!localStorage.getItem('studio-task-pending')")
            page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator('#tasks').click()
            d.get_by_role('button',name='Recupera assegnazione',exact=True).click()
            expect(d.locator('.task-state')).to_have_text('Stato: queued')
            assert len(client.get('/api/tasks',base_url=origin).json['tasks'])==1
            passed('ACK perso dopo commit, reload e recupero stessa chiave senza seconda assegnazione')
            assert not page.evaluate("localStorage.getItem('studio-task-pending')")
            task_id=d.get_attribute('data-task')
            local_worker=TaskWorker(data/'workspace.sqlite3')
            try:
                local_worker.start()
                page.close()
                # Work continues with no browser page attached.
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    task=client.get('/api/tasks/'+task_id,base_url=origin).json
                    if task['run']['state']=='completed':break
                    time.sleep(.05)
                assert task['run']['state']=='completed',task
                page=context.new_page();page.on('pageerror',lambda error: errors.append(str(error)))
                page.goto(origin);expect(page.locator('#workspace')).to_be_visible()
                page.locator('#tasks').click();d=page.locator('#dialog-body')
                d.get_by_role('button',name='Pacchetto Product Room · collaudo neutro · completed',exact=True).click()
                expect(d.locator('.task-state')).to_have_text('Stato: completed')
                link=d.get_by_role('link',name='Scarica pacchetto Markdown',exact=True)
                expect(link).to_be_visible()
                artifact=client.get(link.get_attribute('href'),base_url=origin)
                assert artifact.status_code==200
                content=artifact.data.decode()
                assert all(x in content for x in ['REVISE','planning_only','BLOCKER_TASK_BROWSER_771','DISSENT_TASK_BROWSER_991'])
                assert hashlib.sha256(artifact.data).hexdigest()==task['artifact']['sha256']
                (output/'product-room-packet.md').write_bytes(artifact.data)
                (output/'task.json').write_text(json.dumps(task,ensure_ascii=False,indent=2)+'\n')
                page.screenshot(path=str(output/'task-desktop.png'),full_page=True);screenshots.append('task-desktop.png')
                passed('Assegnazione/autorizzazione specifica, export locale reale con browser chiuso e recupero artefatto/hash')
                d.get_by_role('button',name='Apri conversazione fonte',exact=True).click()
                page.get_by_role('button',name='Incarichi della conversazione',exact=True).click()
                d.get_by_role('button',name='Pacchetto Product Room · collaudo neutro · completed',exact=True).click()
                expect(d).to_contain_text(task_id)
                mobile_context=browser.new_context(viewport={'width':390,'height':844})
                mobile_context.route(origin+'/**',bridge)
                page=mobile_context.new_page();page.on('pageerror',lambda error: errors.append(str(error)))
                page.goto(origin);expect(page.locator('#workspace')).to_be_visible();page.locator('#tasks').click()
                d=page.locator('#dialog-body');d.get_by_role('button',name='Pacchetto Product Room · collaudo neutro · completed',exact=True).click()
                assert page.locator('header.mode').count()==1
                assert page.locator('body').count()==1
                (output/'mobile-layout.json').write_text(json.dumps(page.evaluate("({viewport:[innerWidth,innerHeight],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],header:document.querySelector('header.mode').getBoundingClientRect().toJSON(),dialog:document.querySelector('dialog').getBoundingClientRect().toJSON()})"),indent=2)+'\n')
                page.screenshot(path=str(output/'task-390.png'),full_page=False);screenshots.append('task-390.png')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert len(fake.prompts)==21
                assert not errors,errors
                passed('Incarico recuperabile dalla conversazione, viewport390px e nessun errore JS')
            finally:
                local_worker.close()
            # Chromium cancels downloads fulfilled by route interception. Verify the same
            # persisted artifact over a real temporary loopback WSGI listener.
            class Quiet(WSGIRequestHandler):
                def log_message(self,*args):pass
            server=make_server('127.0.0.1',0,app,handler_class=Quiet)
            network_origin='http://127.0.0.1:'+str(server.server_port)
            server.set_app(create_app(data,network_origin,runtime_enabled=False))
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            network_context=browser.new_context(accept_downloads=True)
            try:
                network_page=network_context.new_page();network_page.goto(network_origin)
                network_page.locator('#token').fill((data/'owner.token').read_text())
                network_page.get_by_role('button',name='Accedi',exact=True).click()
                expect(network_page.locator('#workspace')).to_be_visible()
                network_page.locator('#tasks').click()
                network_page.get_by_role('button',name='Pacchetto Product Room · collaudo neutro · completed',exact=True).click()
                with network_page.expect_download() as downloading:
                    network_page.get_by_role('link',name='Scarica pacchetto Markdown',exact=True).click()
                download=downloading.value;download.save_as(str(output/'downloaded-packet.md'))
                assert (output/'downloaded-packet.md').read_bytes()==artifact.data
                assert download.suggested_filename==task['artifact']['filename']
                passed('Download browser HTTP reale dello stesso artefatto, contenuto/hash/nome corrispondenti')
            finally:
                network_context.close();server.shutdown();server.server_close();thread.join(timeout=2)
            browser.close()
    (output/'results.json').write_text(json.dumps({'scope':'intercepted HTTP assignment/recovery; real temporary HTTP listener for browser download of same artifact',
        'checks':checks,'screenshots':screenshots,'live_provider_calls':0,'listeners_started':1,'temporary_listener_stopped':True,'actual_local_artifact_exports':1,'source_council_fixture_cards':21,
        'temporary_data_removed':True,'remote_gates':'open'},ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__': main()
