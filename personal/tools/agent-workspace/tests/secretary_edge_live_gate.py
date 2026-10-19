"""Fresh neutral edge cases; stop on any failure. No retry, replay or old DB recovery."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);output=parser.parse_args().output
    output.mkdir(parents=True,exist_ok=False)
    checks=[]
    with tempfile.TemporaryDirectory(prefix='studio-secretary-edge-live-') as tmp:
        data=Path(tmp);app=create_app(data,runtime_enabled=True);client=app.test_client();origin='http://127.0.0.1:4736';csrf=''
        def call(method,path,payload=None):
            r=client.open(path,method=method,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
            if r.status_code>=400:raise RuntimeError(str(r.json))
            return r.json
        csrf=call('POST','/login',{'token':(data/'owner.token').read_text()})['csrf']
        call('POST','/api/conversations/dm-ux/messages',{'request_id':'private-edge','text':'PRIVATE_EDGE_918: una fixture segreta non condivisa.'})
        worker=Worker(app.config['DATABASE']);worker.acquire()
        def recap(case,mode,excluded,expected_source=None):
            rid='secretary-edge-'+case
            initial=call('POST','/api/secretary/'+mode,{'request_id':rid})
            with closing(store.connect(app.config['DATABASE'])) as db:
                raw=db.execute('SELECT prompt FROM run WHERE request_id=?',(rid,)).fetchone()[0]
            for sentinel in ['PRIVATE_EDGE_918',*excluded]:assert sentinel not in raw
            assert worker.tick()
            result=call('GET','/api/requests/'+rid);run=result['runs'][0]
            (output/(case+'.json')).write_text(json.dumps({'case':case,'application_prompt':raw,**result},ensure_ascii=False,indent=2)+'\n')
            if run['state']!='completed':raise RuntimeError('Edge gate '+case+': '+run['state']+'; stop, no retry/replay. Evidence retained.')
            answer=next(m['text'] for m in result['messages'] if m['author']=='secretary')
            words=len(answer.split());assert words<=500,words
            assert run['manifest']['prompt_sha256']==hashlib.sha256(raw.encode()).hexdigest()
            ids=run['manifest']['secretary_recap']['source_ids']
            if expected_source:assert expected_source in ids and expected_source in answer
            else:assert ids==[]
            for sentinel in ['PRIVATE_EDGE_918',*excluded]:assert sentinel not in answer
            citations=re.findall(r'\[fonte:\s*([^\]]+)\]',answer)
            assert all(c.strip() in ids for c in citations),citations
            assert not worker.tick()
            checks.append({'case':case,'mode':mode,'state':run['state'],'words':words,'source_ids':ids,'provider_thread_id':run.get('provider_thread_id'),'replayed':False})
            print(json.dumps(checks[-1]),flush=True)
        try:
            recap('empty-missing-private','scan',[])
            source=call('POST','/api/conversations/dm-secretary/messages',{'request_id':'edge-source','text':'Fixture neutra: OLD_FORMAT_771. Una vecchia proposta usa tre colonne.'})['messages'][0]['id']
            memory=call('POST','/api/memories',{'request_id':'edge-memory','conversation_id':'dm-secretary','source_message_id':source,'text':'OLD_FORMAT_771: tre colonne'})
            memory=call('POST','/api/memories/'+memory['id']+'/confirm',{'expected_version':memory['version'],'confirm':True})
            memory=call('POST','/api/memories/'+memory['id']+'/correct',{'expected_version':memory['version'],'text':'Il formato confermato della fixture è due colonne. CORRECT_FORMAT_882.'})
            memory=call('POST','/api/memories/'+memory['id']+'/confirm',{'expected_version':memory['version'],'confirm':True})
            recap('corrected','review',['OLD_FORMAT_771'],memory['id'])
            call('POST','/api/memories/'+memory['id']+'/delete',{'expected_version':memory['version']})
            recap('deleted','wrap',['OLD_FORMAT_771','CORRECT_FORMAT_882'])
            with closing(store.connect(app.config['DATABASE'])) as db:
                assert db.execute('SELECT count(*) FROM inbox_item').fetchone()[0]==0
                assert db.execute("SELECT count(*) FROM memory_revision WHERE state='deleted'").fetchone()[0]==1
        finally:
            worker.close()
            (output/'checks.json').write_text(json.dumps({'checks':checks,'provider_calls_completed':len(checks),'cost_eur':None,'remaining_quota':None,'remote_cancel_verified':False,'replayed':False,'services_started':0,'remote_gates_complete':False},indent=2)+'\n')
    (output/'cleanup.json').write_text(json.dumps({'temporary_data_removed':True,'services_started':0})+'\n')

if __name__=='__main__':main()
