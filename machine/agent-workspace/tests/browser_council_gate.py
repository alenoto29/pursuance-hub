#!/usr/bin/env python3
"""P4 browser presentation using explicit HTTP snapshot fixtures, no provider/worker."""
import argparse, json, os, socket, subprocess, sys, tempfile, threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
python=os.environ.get('WORKSPACE_PYTHON',str(ROOT/'.venv/bin/python'))
sys.path.insert(0,subprocess.check_output([python,'-c','import sysconfig; print(sysconfig.get_path("purelib"))'],text=True).strip())
sys.path.insert(0,str(ROOT))
from app import create_app
from waitress import create_server
from playwright.sync_api import sync_playwright, expect

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'qa/council-browser');args=p.parse_args()
    roles=['product','ux','tech','frontend','backend','qa','delivery'];checks=[];submitted=[];shots={}
    brief={'objective':'Scelta neutra fixture','scope':'Solo prototipo fittizio','sources':['Fonte neutra condivisa'],'options':[{'id':'option-1','label':'Opzione A'},{'id':'option-2','label':'Opzione B'}],'weights':{r:1 for r in roles},'weight_reason':'Pesi uguali per la fixture','secretary':False,'max_runs':35}
    s={'id':'council-fixture','conversation_id':'product-room','state':'running','revision_id':'revision-1','round':1,'brief':brief,'expected':21,'completed':0,'failed':0,'stale':0,'attempts':0,'max_runs':35,'cost_eur':None,'quota_remaining':None,'stop_state':None,'cards':[],'questions':[],'revisions':[],'cruxes':[],'candidate':None,'report':None,'handoff':None,'completion_marker':None}
    def passed(text): checks.append({'scenario':text,'result':'PASS'});print('PASS: '+text,flush=True)
    with tempfile.TemporaryDirectory(prefix='studio-council-browser-') as tmp:
        data=Path(tmp)/'data'
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        origin=f'http://127.0.0.1:{port}';server=create_server(create_app(data,origin,runtime_enabled=True),host='127.0.0.1',port=port,threads=4,asyncore_loop_timeout=.1);thread=threading.Thread(target=server.run,daemon=True);thread.start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport={'width':1440,'height':1000});errors=[]
                context.on('page',lambda page:page.on('pageerror',lambda e:errors.append(str(e))))
                def route(route):
                    req=route.request;path=req.url.split(origin)[1]
                    if req.method=='GET': body={'councils':[s]} if path=='/api/councils' else s
                    else:
                        payload=req.post_data_json;submitted.append({'path':path,'payload':payload})
                        if path=='/api/councils':s['brief']=payload['brief']
                        elif path.endswith('/answer'):
                            s['questions'][0].update(state='answered',answer=payload['answer']);s.update(state='completed',round=3,completed=21,attempts=22,completion_marker='fixture-marker',report={'verdict':'READY','scope':'HTTP fixture only'},handoff={'verdict':'READY'})
                            s['cards']=[{'id':f'card-{r}-{role}','role':role,'round':r,'revision_id':'revision-1','state':'completed','body':{'text':'Carta neutra fixture'},'error':None}for r in [1,2,3]for role in roles]
                        elif path.endswith('/revise'):
                            s.update(brief=payload['brief'],state='context_changed',revision_id='revision-2',stale=1,completion_marker=None);s['cards'][0]['state']='stale';s['revisions'].append({'id':'revision-2','reason':payload['reason'],'impacted_roles':payload['impacted_roles']})
                        elif path.endswith('/cancel'):s.update(state='needs_reconciliation',stop_state='needs_reconciliation',completion_marker=None)
                        body=s
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(body))
                context.route('**/api/councils**',route);page=context.new_page();page.goto(origin);page.locator('#token').fill((data/'owner.token').read_text());page.get_by_role('button',name='Accedi',exact=True).click();expect(page.locator('#workspace')).to_be_visible();page.locator('#draft').fill('Bozza DM neutra conservata');page.locator('#councils').click();page.get_by_role('button',name='+ Nuovo consiglio',exact=True).click();d=page.locator('#dialog-body')
                for label,value in [('Obiettivo',brief['objective']),('Fonti condivise · una per riga',brief['sources'][0]),('Opzioni · una per riga','Opzione A\nOpzione B'),('Ambito e vincoli',brief['scope']),('Motivo dei pesi',brief['weight_reason'])]:d.get_by_label(label,exact=True).fill(value)
                expect(d).to_contain_text('Token, costo euro e quota residua: ignoti');expect(d.get_by_label('Limite totale chiamate · minimo 21',exact=True)).to_have_value('35');d.get_by_role('button',name='Avvia consiglio reale',exact=True).click();expect(d).to_contain_text('Stato server: running');assert submitted[0]['payload']['brief']==brief,submitted[0];passed('Form council distinto: sette pesi motivati, fonti esplicite, segretaria senza voto, limiti ignoti')
                s.update(state='waiting_for_input',questions=[{'id':'q-fixture','role':'product','round':1,'revision_id':'revision-1','scope':'Opzione neutra','text':'Quale opzione fittizia preferisci?','state':'pending','answer':None}]);d.get_by_role('button',name='Aggiorna consiglio',exact=True).click();expect(d).to_contain_text('Quale opzione fittizia preferisci?');page.locator('#close-dialog').click();page.reload();expect(page.locator('#workspace')).to_be_visible();expect(page.locator('#draft')).to_have_value('Bozza DM neutra conservata');page.locator('#councils').click();page.get_by_role('button',name='Riprendi ultimo consiglio',exact=True).click();d.get_by_label('Risposta owner',exact=True).fill('Opzione A nella fixture');d.get_by_role('button',name='Invia risposta e riprendi',exact=True).click();expect(d).to_contain_text('Stato server: completed');expect(d.locator('.council-card')).to_have_count(21);expect(d).to_contain_text('Risposta owner: Opzione A nella fixture');assert submitted[-1]['payload']['revision_id']=='revision-1';shots['desktop-council-completed.png']=page.screenshot(full_page=True);passed('Snapshot HTTP fixture: riapertura senza perdita bozza DM, domanda/risposta revisionata, 21 carte e artefatti server')
                d.get_by_role('button',name='Cambia requisiti',exact=True).click();d.get_by_label('Ambito e vincoli',exact=True).fill('Nuovo ambito neutro');d.get_by_label('Motivo del cambio requisito',exact=True).fill('Variazione fixture');d.locator('input[type=checkbox][value=product]').check();d.get_by_role('button',name='Salva nuova revisione',exact=True).click();expect(d).to_contain_text('Stato server: context_changed');expect(d.locator('.council-card[data-state=stale]')).to_have_count(1);expect(d).to_contain_text('Nessun marker di completamento server');assert submitted[-1]['payload']['impacted_roles']==['product'];passed('Revisione esplicita con motivo e ruoli, stale visibile, marker assente')
                s.update(state='running',stop_state=None,report=None,handoff=None);d.get_by_role('button',name='Aggiorna consiglio',exact=True).click();d.get_by_role('button',name='Ferma consiglio',exact=True).click();expect(d).to_contain_text('Esito incerto. Stop remoto non verificato');expect(d.get_by_role('button',name='Cambia requisiti',exact=True)).to_have_count(0);expect(d).not_to_contain_text('READY');page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');shots['mobile-council-unknown.png']=page.screenshot(full_page=True);assert not errors,errors;passed('Stop incerto senza replay/READY, viewport 390px senza overflow o errori JS');browser.close()
        finally:
            server.task_dispatcher.shutdown();server._map.clear();thread.join(timeout=5);server.close()
            with socket.socket() as sock:assert sock.connect_ex(('127.0.0.1',port))!=0
            assert not thread.is_alive()
    args.output.mkdir(parents=True,exist_ok=True)
    for name,raw in shots.items():(args.output/name).write_bytes(raw)
    (args.output/'results.json').write_text(json.dumps({'scope':'P4 browser HTTP snapshot fixtures only','live_provider_called':False,'orchestrator_exercised':False,'checks':checks,'screenshots':list(shots),'remote_gates':'open','owned_server_stopped':True,'temporary_data_removed':True},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'passed':len(checks),'output':str(args.output)}))
if __name__=='__main__':main()
