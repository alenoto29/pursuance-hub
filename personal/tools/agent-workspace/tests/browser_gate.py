"""Real HTTP/Waitress + Chrome gate, fixtures only. All owned processes cleaned up."""
import json
import os
import socket
import subprocess
import tempfile
import time
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'qa'
QA.mkdir(exist_ok=True)
PYTHON=os.environ.get('WORKSPACE_PYTHON',str(ROOT/'.venv/bin/python'))
checks=[]

def passed(name):
    checks.append({'scenario':name,'result':'PASS'}); print('PASS: '+name,flush=True)

def main():
    with tempfile.TemporaryDirectory(prefix='studio-p1-') as tmp:
        data=Path(tmp)/'data'
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        origin=f'http://127.0.0.1:{port}'
        process=None
        def start():
            nonlocal process
            process=subprocess.Popen([PYTHON,'app.py','serve','--data-dir',str(data),'--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            for _ in range(100):
                try:
                    if urlopen(origin,timeout=.2).status==200:return
                except OSError:time.sleep(.05)
            raise RuntimeError('Server not ready')
        def stop():
            nonlocal process
            if process:
                process.terminate();process.wait(timeout=10);process=None
        start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(channel='chrome',headless=True)
                context=browser.new_context(viewport={'width':1440,'height':1000})
                page=context.new_page();errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto(origin)
                page.locator('#token').fill((data/'owner.token').read_text());page.get_by_role('button',name='Accedi',exact=True).click()
                expect(page.locator('#workspace')).to_be_visible()
                expect(page.locator('#title')).to_have_text('Head of Product · Ponytail')
                passed('Login owner e bootstrap HTTP reale')
                def switch(cid):
                    page.locator(f'button[data-cid="{cid}"]').click()
                    expect(page.locator('#status')).to_have_text('')
                def send(message):
                    page.locator('#draft').fill(message);page.locator('#send').click()
                    expect(page.locator('#draft')).to_have_value('')
                    expect(page.locator('#pending')).to_be_hidden()
                for wid in ('product','ux','tech','frontend','backend','qa','delivery','secretary'):
                    switch('dm-'+wid);send('Domanda fixture '+wid)
                    expect(page.locator('#messages .message')).to_have_count(2)
                    page.locator('#profile').click();expect(page.locator('#dialog')).to_be_visible();page.locator('#close-dialog').click()
                page.reload();expect(page.locator('#workspace')).to_be_visible();switch('dm-secretary');expect(page.locator('#messages .message')).to_have_count(2)
                passed('Otto DM e profili, attribuzione e reload')
                page.locator('#draft').fill('Bozza privata fixture');switch('dm-product');page.locator('#draft').fill('Bozza product');switch('dm-secretary');expect(page.locator('#draft')).to_have_value('Bozza privata fixture')
                page.locator('#messages .message').first.get_by_role('button',name='Rispondi',exact=True).click();send('Reply fixture');expect(page.locator('#messages .message')).to_have_count(4)
                passed('Switch senza scambio bozze e reply al messaggio corretto')
                switch('product-room');send('Testo citato @qa @secretary');expect(page.locator('#messages .message')).to_have_count(2)
                page.locator('#all').click();send('Consulto esplicito');expect(page.locator('#messages .message')).to_have_count(10)
                passed('Gruppo fallback Ponytail e sette destinatari espliciti, testo non instrada')
                page.locator('#new-group').click();page.get_by_label('Nome del gruppo',exact=True).fill('Gruppo fixture browser')
                page.get_by_label('UX Researcher',exact=True).check();page.get_by_label('QA Engineer',exact=True).check();page.get_by_label('Coordinatore',exact=True).select_option('ux')
                page.get_by_role('button',name='Crea gruppo',exact=True).click();expect(page.locator('#title')).to_have_text('Gruppo fixture browser')
                send('Solo coordinatore');expect(page.locator('#messages .message')).to_have_count(2)
                passed('Creazione gruppo con sottoinsieme e coordinatore persistente')
                page.locator('#projects').click();page.get_by_role('button',name='+ Nuovo progetto',exact=True).click()
                page.get_by_label('Nome',exact=True).fill('Progetto fixture browser');page.get_by_label('Brief',exact=True).fill('Brief fixture v1');page.get_by_label('Head of Product · Ponytail',exact=True).check()
                page.get_by_role('button',name='Conferma e salva brief').click();expect(page.locator('#dialog')).to_be_hidden()
                switch('dm-product');expect(page.locator('#context')).to_contain_text('brief v1');send('Con brief')
                switch('dm-ux');expect(page.locator('#context')).to_contain_text('Nessun brief')
                page.locator('#projects').click();page.get_by_role('button',name='Progetto fixture browser · v1',exact=True).click()
                page.get_by_label('Brief',exact=True).fill('Brief fixture v2');page.get_by_label('Head of Product · Ponytail',exact=True).uncheck();page.get_by_label('Product Room',exact=True).check();page.get_by_role('button',name='Conferma e salva brief').click()
                expect(page.locator('#dialog')).to_be_hidden();switch('dm-product');expect(page.locator('#context')).to_contain_text('Nessun brief');switch('product-room');expect(page.locator('#context')).to_contain_text('brief v2')
                page.reload();expect(page.locator('#workspace')).to_be_visible();switch('product-room');expect(page.locator('#context')).to_contain_text('brief v2')
                passed('Creazione/anteprima brief, aggiornamento v2, revoca, isolamento DM, reload')
                switch('dm-qa');page.locator('#fixture').select_option('error');send('Errore fixture');expect(page.locator('#status')).to_contain_text('failed')
                page.locator('#fixture').select_option('interrupt');send('Interruzione fixture');expect(page.locator('#status')).to_contain_text('cancelled')
                passed('Errore e interruzione simulati senza falsa risposta')
                switch('dm-tech')
                def lose_ack(route):
                    route.fetch();route.abort('failed')
                page.route('**/api/conversations/dm-tech/messages',lose_ack,times=1)
                page.locator('#draft').fill('ACK perso fixture');page.locator('#send').click();expect(page.locator('#pending')).to_be_visible();expect(page.locator('#status')).to_contain_text('Il testo è conservato')
                page.reload();expect(page.locator('#workspace')).to_be_visible();switch('dm-tech');expect(page.locator('#pending')).to_be_visible();page.locator('#retry').click();expect(page.locator('#pending')).to_be_hidden();expect(page.locator('#messages .message')).to_have_count(4)
                passed('ACK perso dopo commit, pending dopo reload, recupero stessa richiesta senza duplicati')
                stop();context.set_offline(True);page.locator('#draft').fill('Prima del submit offline');page.locator('#send').click();expect(page.locator('#pending')).to_be_visible();context.set_offline(False);start();page.locator('#retry').click();expect(page.locator('#pending')).to_be_hidden();expect(page.locator('#messages .message')).to_have_count(6)
                passed('Offline prima accettazione, restart processo stesso DB, retry una sola volta')
                # Populate enough history via authenticated browser fetch to exercise UI pagination.
                page.evaluate('''async () => { const b=await (await fetch('/api/bootstrap')).json(); for(let i=0;i<18;i++)await fetch('/api/conversations/dm-tech/messages',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':b.csrf},body:JSON.stringify({request_id:'long-'+i,text:'Storia fixture '+i})}); }''')
                page.reload();expect(page.locator('#workspace')).to_be_visible();switch('dm-tech');expect(page.locator('#messages .message')).to_have_count(30);page.locator('#older').click();expect(page.locator('#messages .message')).to_have_count(42)
                page.wait_for_timeout(2800);expect(page.locator('#messages .message')).to_have_count(42)
                passed('Cronologia lunga paginata, replay cursor senza bolle duplicate')
                page.locator('#timeline').evaluate('(e)=>e.scrollTop=200');page.wait_for_timeout(100);saved_scroll=page.locator('#timeline').evaluate('(e)=>e.scrollTop');switch('dm-product');switch('dm-tech');assert abs(page.locator('#timeline').evaluate('(e)=>e.scrollTop')-saved_scroll)<3
                passed('Posizione cronologia conservata tra conversazioni')
                page.screenshot(path=str(QA/'desktop.png'),full_page=True)
                page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(QA/'mobile-390.png'),full_page=True)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile overflow'
                page.locator('#profile').click();expect(page.locator('#dialog')).to_be_visible();page.keyboard.press('Escape');expect(page.locator('#dialog')).to_be_hidden();expect(page.locator('#profile')).to_be_focused()
                assert not errors,errors
                passed('Viewport 390px, dialog/tastiera/focus, zero errori JS (non iPhone fisico)')
                page.evaluate("localStorage.setItem('studio-council-draft','neutral fixture');localStorage.setItem('studio-council-answer-fixture','neutral answer')")
                page.locator('#logout').click();expect(page.locator('#login')).to_be_visible()
                assert page.evaluate("Object.keys(localStorage).every(k=>!k.startsWith('studio-'))")
                passed('Logout e ritorno accesso')
                browser.close()
            backup=Path(tmp)/'fixture-backup.sqlite3';restore=Path(tmp)/'restored'
            subprocess.run([PYTHON,'app.py','backup','--data-dir',str(data),'--destination',str(backup)],cwd=ROOT,check=True)
            subprocess.run([PYTHON,'app.py','restore','--source',str(backup),'--destination',str(restore)],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
            assert (restore/'workspace.sqlite3').is_file() and not (restore/'owner.token').exists()
            passed('CLI backup e restore isolato, nessun avvio servizio/credenziali copiate')
        finally:stop()

if __name__=='__main__':
    try:main()
    finally:
        (QA/'browser-results.json').write_text(json.dumps({'date':datetime.now(timezone.utc).isoformat(),'mode':'simulation','checks':checks},indent=2))
    print(json.dumps({'passed':len(checks),'scenarios':checks},indent=2))
