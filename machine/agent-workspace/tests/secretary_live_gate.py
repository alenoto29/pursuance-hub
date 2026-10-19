"""Three new neutral secretary requests, actual provider. Stop at first failure, no retry."""
import argparse
import hashlib
import json
import sys
import tempfile
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='studio-secretary-live-') as tmp:
        data=Path(tmp);app=create_app(data,runtime_enabled=True);client=app.test_client();csrf='';origin='http://127.0.0.1:4736'
        def call(method,path,payload=None):
            r=client.open(path,method=method,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
            if r.status_code>=400:raise RuntimeError(str(r.json))
            return r.json
        csrf=call('POST','/login',{'token':(data/'owner.token').read_text()})['csrf']
        call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'PRIVATE_SECRETARY_LIVE_941'})
        source=call('POST','/api/conversations/dm-secretary/messages',{'request_id':'fixture-owner','text':'Scenario fittizio di collaudo: ho preparato una bozza di lista libri. Propongo di usare tre colonne ma la decisione non è confermata. Resta da verificare se i titoli hanno duplicati; nessuna scadenza concordata, nessun lavoro esterno eseguito.'})['messages'][0]['id']
        worker=Worker(app.config['DATABASE']);worker.acquire();checks=[]
        try:
            for mode in ['scan','wrap','review']:
                rid='secretary-live-'+mode
                initial=call('POST','/api/secretary/'+mode,{'request_id':rid})
                assert initial['runs'][0]['manifest']['secretary_mode']==mode
                assert worker.tick()
                result=call('GET','/api/requests/'+rid)
                with closing(store.connect(app.config['DATABASE'])) as db:
                    raw=db.execute('SELECT prompt FROM run WHERE request_id=?',(rid,)).fetchone()[0]
                result['application_prompt']=raw
                (args.output/(mode+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
                run=result['runs'][0]
                assert 'PRIVATE_SECRETARY_LIVE_941' not in raw
                assert source in run['manifest']['secretary_recap']['source_ids']
                assert run['manifest']['prompt_sha256']==hashlib.sha256(raw.encode()).hexdigest()
                if run['state']!='completed':
                    raise RuntimeError('Live secretary interrupted: '+run['state']+'; no retry/replay. Evidence retained.')
                assert not worker.tick()
                checks.append({'mode':mode,'state':run['state'],'source_message_id':source,'provider_thread_id':run.get('provider_thread_id'),'replayed':False})
                print(json.dumps(checks[-1]),flush=True)
        finally:
            worker.close()
        (args.output/'summary.json').write_text(json.dumps({'checks':checks,'provider_calls':3,'cost_eur':None,'remaining_quota':None,'remote_cancel_verified':False,'remote_gates':'open','temporary_fixture_removed':True},indent=2)+'\n')

if __name__=='__main__':main()
