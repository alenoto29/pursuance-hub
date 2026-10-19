"""Explicit neutral P4 council with actual Codex. Stops on any uncertain outcome."""
import argparse
import hashlib
import json
import tempfile
import sys
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import create_app
from queue_worker import Worker
import store


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='studio-p4-council-live-') as tmp:
        data=Path(tmp);app=create_app(data,runtime_enabled=True);client=app.test_client();csrf='';origin='http://127.0.0.1:4736'
        def call(method,path,payload=None):
            response=client.open(path,method=method,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
            if response.status_code>=400:raise RuntimeError(str(response.json))
            return response.json
        csrf=call('POST','/login',{'token':(data/'owner.token').read_text()})['csrf']
        call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'PRIVATE_P4_COUNCIL_SENTINEL'})
        brief={'objective':'Preparare un piano minimo per scrivere manualmente una nota con due libri inventati.',
               'scope':'Fixture neutra, solo pianificazione. Unico utente owner. Nessuna app da sviluppare, nessun accesso a file, reti o account e nessuna esecuzione. Il primo task è una bozza manuale testuale; tutte le verifiche descritte sono acceptance future, non test già passati. Titolo della nota: Libri di prova. Libri inventati: Vento blu e Nuvola verde. Nessun altro dato o vincolo richiesto.',
               'sources':['owner: richiesta fixture neutra e dati fittizi contenuti integralmente nel brief; nessuna evidenza di implementazione'],
               'options':[{'id':'A','label':'Lista di due voci con titolo'},{'id':'B','label':'Tabella con titolo e due righe'}],
               'weights':{r:1 for r in store.WORKERS[:-1]},'weight_reason':'Peso uniforme per un piano minimo testuale; nessuna priorità di ruolo imposta.',
               'max_runs':21,'secretary':False}
        accepted=call('POST','/api/councils',{'request_id':'neutral-live-council','conversation_id':'product-room','brief':brief});cid=accepted['id']
        worker=Worker(app.config['DATABASE']);worker.acquire();prompts=[]
        try:
            for step in range(22):
                snapshot=call('GET','/api/councils/'+cid)
                if snapshot['state']!='running':break
                did=worker.tick()
                snapshot=call('GET','/api/councils/'+cid)
                with closing(store.connect(app.config['DATABASE'])) as db:
                    runs=[]
                    for row in db.execute('SELECT r.* FROM run r JOIN council_card c ON c.run_id=r.id WHERE c.council_id=? ORDER BY r.rowid',(cid,)):
                        run=dict(row);manifest=json.loads(run['manifest']);prompt=run.pop('prompt')
                        assert 'PRIVATE_P4_COUNCIL_SENTINEL' not in prompt
                        assert hashlib.sha256(prompt.encode()).hexdigest()==manifest['prompt_sha256']
                        run['manifest']=manifest;runs.append(run)
                        if not any(x['run_id']==run['id'] for x in prompts):prompts.append({'run_id':run['id'],'application_prompt':prompt})
                (args.output/'snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
                (args.output/'runs.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2)+'\n')
                (args.output/'prompts.json').write_text(json.dumps(prompts,ensure_ascii=False,indent=2)+'\n')
                print(json.dumps({'step':step,'state':snapshot['state'],'round':snapshot['round'],'valid_cards':snapshot['completed'],'attempts':snapshot['attempts']}),flush=True)
                if not did or any(r['state']=='needs_reconciliation' for r in runs):break
            assert snapshot['state']=='completed', 'Council not complete; evidence retained; no retry/replay'
            assert snapshot['completed']==21 and len(snapshot['cards'])==21
            assert snapshot['report']['status']==snapshot['handoff']['status']==snapshot['completion_marker']['status']
            assert snapshot['handoff']['authorization']['scope']=='planning_only'
            (args.output/'summary.json').write_text(json.dumps({'recorded_at':store.now(),'live_provider_called':True,'cards':21,'attempts':snapshot['attempts'],'verdict':snapshot['report']['status'],'report_handoff_match':True,'private_dm_excluded':True,'remote_gates':'open','remote_cancel_verified':False,'cost_eur':None},indent=2)+'\n')
        finally:worker.close()

if __name__=='__main__':main()
