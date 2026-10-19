#!/usr/bin/env python3
"""P4 browser→HTTP→SQLite→Worker with injected transport, never a provider."""
import argparse, json, os, re, socket, subprocess, sys, tempfile, threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
python=os.environ.get('WORKSPACE_PYTHON',str(ROOT/'.venv/bin/python'))
sys.path.insert(0,subprocess.check_output([python,'-c','import sysconfig; print(sysconfig.get_path("purelib"))'],text=True).strip())
sys.path.insert(0,str(ROOT))
from app import create_app
from queue_worker import Worker
from waitress import create_server
from playwright.sync_api import sync_playwright, expect

class CouncilTransportFixture:
    def __init__(self):self.calls=[];self.questioned=False
    def execute(self,prompt,on_event,stop_event,timeout):
        d=json.loads(prompt)['authorized_data'];role=d['worker_id'];m=d.get('council')
        if m is None:
            self.calls.append({'group':d['conversation_id'],'role':role});return {'state':'completed','text':'Contributo neutro fixture da '+role}
        self.calls.append({'council':m['id'],'role':role,'round':m['round'],'revision':m['revision_id']})
        body={'role':role,'round':m['round'],'revision_id':m['revision_id'],'summary':'Valutazione neutra fixture','facts':['owner: fonte fixture'],'assumptions':['A1: formato da validare; owner ux'],'unknowns':[],'blockers':[],'question':None,'option_scores':{o['id']:8 for o in m['brief']['options']},'pillar_score':8}
        if 'domanda' in m['brief']['objective'] and not self.questioned:
            self.questioned=True;body['question']={'text':'Quale ordine fittizio preferisci?','reason':'Formato da chiarire','scope':'Nota fixture'}
        if m['round']<3:body.update(confidence=4,ruin_risk='none',tasks=[{'id':'T1','title':'Preparare nota fixture','owner':'product','depends_on':[],'acceptance':['Una nota con titolo e voce fixture']}])
        else:body.update(final_score=8,readiness='READY',vote='Endorse',amendments=[])
        return {'state':'completed','text':json.dumps(body),'usage':{'input_tokens':1,'output_tokens':1}}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'qa/council-integration');args=p.parse_args();checks=[];shots={}
    def passed(text):checks.append({'scenario':text,'result':'PASS'});print('PASS: '+text,flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-council-integration-') as tmp:
        data=Path(tmp)/'data'
        with socket.socket()as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        origin=f'http://127.0.0.1:{port}';app=create_app(data,origin,runtime_enabled=True);adapter=CouncilTransportFixture();worker=Worker(app.config['DATABASE'],adapter);server=create_server(app,host='127.0.0.1',port=port,threads=4,asyncore_loop_timeout=.1);thread=threading.Thread(target=server.run,daemon=True);thread.start();worker.start()
        try:
            with sync_playwright()as pw:
                browser=pw.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport={'width':1440,'height':1000});errors=[];context.on('page',lambda p:p.on('pageerror',lambda e:errors.append(str(e))));page=context.new_page();page.goto(origin);page.locator('#token').fill((data/'owner.token').read_text());page.get_by_role('button',name='Accedi',exact=True).click();expect(page.locator('#workspace')).to_be_visible()
                def call(path,payload=None):
                    return page.evaluate('''async({path,payload})=>{const b=await(await fetch('/api/bootstrap')).json();const r=await fetch(path,{method:payload===null?'GET':'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':b.csrf},...(payload===null?{}:{body:JSON.stringify(payload)})});return {status:r.status,body:await r.json()};}''',{'path':path,'payload':payload})
                eight=call('/api/conversations',{'name':'Gruppo otto neutro','members':['product','ux','tech','frontend','backend','qa','delivery','secretary'],'coordinator':'product'})['body']['id'];small=call('/api/conversations',{'name':'Gruppo neutro ristretto','members':['product','ux','qa'],'coordinator':'product'})['body']['id'];page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator(f'button[data-cid="{small}"]').click();expect(page.locator('#status')).to_have_text('');page.locator('#fixture').select_option('real')
                def send_group(text,expected):
                    page.locator('#draft').fill(text);page.locator('#send').click();expect(page.locator('#draft')).to_have_value('');expect(page.locator('#messages .request-counts').last).to_contain_text(f'Destinatari attesi: {expected} · completati: {expected}',timeout=15000)
                send_group('Consulta il coordinatore con dato neutro',1);assert [c['role']for c in adapter.calls if 'group'in c]==['product'];page.locator('#recipients').select_option(['ux','qa']);send_group('Consulta due ruoli con dato neutro',2);assert [c['role']for c in adapter.calls if 'group'in c]==['product','ux','qa'];page.locator(f'button[data-cid="{eight}"]').click();expect(page.locator('#status')).to_have_text('');page.locator('#fixture').select_option('real');page.locator('#all').click();send_group('Consulta otto colleghi con dato neutro',8);assert len([c for c in adapter.calls if 'group'in c])==11;page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator(f'button[data-cid="{eight}"]').click();expect(page.locator('#messages .request-counts').last).to_contain_text('Destinatari attesi: 8 · completati: 8');assert len(adapter.calls)==11;passed('Gruppi UI real mode fixture: coordinatore, due destinatari selettivi, tutti otto; counts e reload senza replay');page.locator('button[data-cid="dm-product"]').click();expect(page.locator('#status')).to_have_text('')
                page.locator('#councils').click();page.get_by_role('button',name='+ Nuovo consiglio',exact=True).click();d=page.locator('#dialog-body')
                for label,value in [('Obiettivo','Consiglio neutro completo'),('Fonti condivise · una per riga','Fonte fixture condivisa'),('Opzioni · una per riga','Lista breve\nTabella'),('Ambito e vincoli','Solo piano fixture'),('Motivo dei pesi','Pesi pari per prova neutra')]:d.get_by_label(label,exact=True).fill(value)
                d.get_by_role('button',name='Avvia consiglio reale',exact=True).click();expect(d).to_contain_text('Stato server: completed',timeout=30000);expect(d.locator('.council-card')).to_have_count(21)
                sessions=call('/api/councils')['body']['councils'];complete=sessions[0];assert complete['completed']==21 and complete['attempts']==21;assert complete['report']['status']==complete['handoff']['status']=='READY';assert len([c for c in adapter.calls if 'council' in c])==21;shots['desktop-integration-complete.png']=page.screenshot(full_page=True);passed('Form reale→API→SQLite→Worker transport fixture: 21 carte, barriere tre round, report e handoff coerenti')
                page.locator('#close-dialog').click();page.locator('#draft').fill('Bozza DM distinta dal consiglio');brief={**complete['brief'],'objective':'Consiglio neutro con domanda','max_runs':63};created=call('/api/councils',{'request_id':'browser-question-create','conversation_id':'product-room','brief':brief});assert created['status']==201,created;cid=created['body']['id']
                page.locator('#councils').click();page.get_by_role('button',name=re.compile('^Consiglio neutro con domanda · ')).click();expect(d).to_contain_text('Stato server: waiting_for_input',timeout=15000)
                worker.close();assert not worker.thread.is_alive();before=len(adapter.calls);page.reload();expect(page.locator('#workspace')).to_be_visible();expect(page.locator('#draft')).to_have_value('Bozza DM distinta dal consiglio');page.locator('#councils').click();page.get_by_role('button',name='Riprendi ultimo consiglio',exact=True).click();expect(d).to_contain_text('Quale ordine fittizio preferisci?');assert len(adapter.calls)==before;worker=Worker(app.config['DATABASE'],adapter);worker.start()
                q=call('/api/councils/'+cid)['body']['questions'][0];d.get_by_label('Risposta owner',exact=True).fill('Ordine alfabetico fixture');d.get_by_role('button',name='Invia risposta e riprendi',exact=True).click();expect(d).to_contain_text('Stato server: completed',timeout=30000);s=call('/api/councils/'+cid)['body'];assert s['attempts']==22 and s['completed']==21 and s['questions'][0]['answer']=='Ordine alfabetico fixture';assert s['report']['status']=='READY';passed('waiting_for_input durevole dopo chiusura worker e reload; risposta owner riprende senza replay dei validi')
                worker.close();assert not worker.thread.is_alive();d.get_by_role('button',name='Cambia requisiti',exact=True).click();d.get_by_label('Ambito e vincoli',exact=True).fill('Solo nota neutra senza date');d.get_by_label('Motivo del cambio requisito',exact=True).fill('Requisito fixture aggiornato');d.locator('input[type=checkbox][value=ux]').check();d.get_by_role('button',name='Salva nuova revisione',exact=True).click();expect(d).to_contain_text('stale: 16');s=call('/api/councils/'+cid)['body'];assert s['completed']==6 and s['report'] is None and s['completion_marker'] is None;assert len(s['revisions'])==2;shots['desktop-integration-stale.png']=page.screenshot(full_page=True)
                worker=Worker(app.config['DATABASE'],adapter);worker.start();expect(d).to_contain_text('Stato server: completed',timeout=30000);s=call('/api/councils/'+cid)['body'];assert s['completed']==21 and s['attempts']==37 and s['report']['status']=='READY';assert len([c for c in adapter.calls if 'council' in c])==58;passed('Revisione selettiva UX conserva sei discovery; stale/artefatti invalidati poi 15 nuove carte completano la revisione')
                page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');shots['mobile-integration-complete.png']=page.screenshot(full_page=True);assert not errors,errors;passed('Vista persistente mobile 390px senza overflow o errori JS');browser.close()
        finally:
            worker.close();server.task_dispatcher.shutdown();server._map.clear();thread.join(timeout=5);server.close()
            with socket.socket()as sock:assert sock.connect_ex(('127.0.0.1',port))!=0
            assert not thread.is_alive() and not worker.thread.is_alive()
    args.output.mkdir(parents=True,exist_ok=True)
    for name,raw in shots.items():(args.output/name).write_bytes(raw)
    (args.output/'results.json').write_text(json.dumps({'scope':'P4 browser backend Worker injected transport fixture','live_provider_called':False,'orchestrator_exercised':True,'dispatch_count':len(adapter.calls),'checks':checks,'screenshots':list(shots),'remote_gates':'open','owned_server_stopped':True,'worker_stopped':True,'temporary_data_removed':True},ensure_ascii=False,indent=2)+'\n');print(json.dumps({'passed':len(checks),'output':str(args.output)}))
if __name__=='__main__':main()
