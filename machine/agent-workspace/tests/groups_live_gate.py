"""Explicit P4 live group check. Neutral fixture, actual Codex, no repeated P0 spike."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from contextlib import closing
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='studio-p4-groups-') as tmp:
        data=Path(tmp);app=create_app(data,runtime_enabled=True);client=app.test_client();csrf='';origin='http://127.0.0.1:4736'
        def call(method,path,payload=None):
            r=client.open(path,method=method,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
            if r.status_code>=400:raise RuntimeError(str(r.json))
            return r.json
        csrf=call('POST','/login',{'token':(data/'owner.token').read_text()})['csrf']
        small=call('POST','/api/conversations',{'name':'Gruppo neutro P4','members':['product','ux','qa'],'coordinator':'product'})['id']
        eight=call('POST','/api/conversations',{'name':'Otto colleghi P4','members':list(store.WORKERS),'coordinator':'product'})['id']
        call('POST','/api/conversations/dm-ux/messages',{'request_id':'private-p4','text':'PRIVATE_P4_GROUP_SENTINEL'})
        worker=Worker(app.config['DATABASE']);worker.acquire();results=[]
        try:
            cases=[('fallback',small,[],['product']),('selective',small,['ux','qa'],['ux','qa']),('all-eight',eight,list(store.WORKERS),list(store.WORKERS))]
            for rid,cid,recipients,expected in cases:
                p={'request_id':'p4-'+rid,'text':'Fixture neutra: prepariamo una lista condivisa di libri fittizi, senza file, account o azioni. In massimo 50 parole indica una verifica utile nel tuo ruolo. @qa è solo testo citato e non una richiesta di consulto.','recipients':recipients,'mode':'real'}
                initial=call('POST','/api/conversations/'+cid+'/messages',p)
                assert [r['worker_id'] for r in initial['runs']]==expected
                for _ in expected:
                    assert worker.tick()
                    state=call('GET','/api/requests/'+p['request_id'])
                    if any(r['state'] in ('failed','needs_reconciliation') for r in state['runs']):
                        (args.output/(rid+'.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2))
                        raise RuntimeError('Live group interrupted; no replay')
                r=call('GET','/api/requests/'+p['request_id']);assert r['completed']==len(expected)
                retry=call('POST','/api/conversations/'+cid+'/messages',p)
                assert [x['id'] for x in retry['runs']]==[x['id'] for x in initial['runs']]
                assert not worker.tick()
                with closing(store.connect(app.config['DATABASE'])) as db:
                    prompts=[db.execute('SELECT prompt FROM run WHERE id=?',(run['id'],)).fetchone()[0] for run in r['runs']]
                for run,prompt in zip(r['runs'],prompts):
                    assert 'PRIVATE_P4_GROUP_SENTINEL' not in prompt
                    assert hashlib.sha256(prompt.encode()).hexdigest()==run['manifest']['prompt_sha256']
                r['application_prompts']=prompts;r['live_provider_called']=True;r['recorded_at']=store.now()
                (args.output/(rid+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
                results.append({'case':rid,'expected':expected,'completed':r['completed'],'duplicate_replayed':False,'private_dm_excluded':True})
                print(json.dumps(results[-1]),flush=True)
        finally:worker.close()
        (args.output/'summary.json').write_text(json.dumps({'recorded_at':store.now(),'checks':results,'live_provider_called':True,'cost_eur':None,'remote_cancel_verified':False,'remote_gates':'open'},indent=2)+'\n')

if __name__=='__main__':main()
