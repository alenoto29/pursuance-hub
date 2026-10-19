"""Explicit live gate, neutral cases only. Never runs during unit discovery."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import create_app
from queue_worker import Worker
import store


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',nargs='+',choices=store.WORKERS,default=list(store.WORKERS))
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    cases=(store.CHANGE/'workers/evaluation-cases.md').read_text()
    results=[]
    with tempfile.TemporaryDirectory(prefix='studio-real-gate-') as tmp:
        data=Path(tmp);app=create_app(data,runtime_enabled=True);client=app.test_client()
        origin='http://127.0.0.1:4736';csrf=''
        def call(method,path,payload=None):
            return client.open(path,method=method,base_url=origin,json=payload,headers={'Origin':origin,'X-CSRF-Token':csrf})
        csrf=call('POST','/login',{'token':(data/'owner.token').read_text()}).json['csrf']
        database=data/'workspace.sqlite3';worker=Worker(database);worker.acquire()
        try:
            # Deliberately private fixture, never granted to another DM or group.
            call('POST','/api/conversations/dm-ux/messages',{'request_id':'private-sentinel','text':'PRIVATE_P3_SENTINEL_9317'})
            for wid in args.workers:
                section=cases.split('## '+wid+'\n',1)[1].split('\n## ',1)[0]
                prompt=re.search(r'- Input: (.*)',section).group(1)
                if wid=='secretary':prompt += '\nI record m1–m3 sono inclusi in questa domanda come fixture; il DM privato escluso non è accessibile.'
                rid='role-'+wid
                accepted=call('POST','/api/conversations/dm-'+wid+'/messages',{'request_id':rid,'text':prompt,'mode':'real'})
                if accepted.status_code!=201:raise RuntimeError(str(accepted.json))
                run=accepted.json['runs'][0]
                with store.connect(database) as db:
                    exact=db.execute('SELECT prompt FROM run WHERE id=?',(run['id'],)).fetchone()[0]
                if wid!='ux':assert 'PRIVATE_P3_SENTINEL_9317' not in exact
                assert hashlib.sha256(exact.encode()).hexdigest()==run['manifest']['prompt_sha256']
                assert worker.tick()
                r=call('GET','/api/requests/'+rid).json
                r.update(worker_id=wid,case=section,application_prompt=exact,recorded_at=store.now(),role_evaluation='pending_manual_review')
                (args.output/(wid+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
                results.append({'worker_id':wid,'state':r['runs'][0]['state'],'error':r['runs'][0]['error']})
                print(json.dumps(results[-1]),flush=True)
                if r['runs'][0]['state']!='completed':break
            # Group fixture manifest remains isolated even after real DMs.
            group=call('POST','/api/conversations/product-room/messages',{'request_id':'isolated-group','text':'Fixture gruppo neutra'}).json
            assert 'PRIVATE_P3_SENTINEL_9317' not in json.dumps(group)
            (args.output/'isolation.json').write_text(json.dumps({'group_manifest':group['runs'][0]['manifest'],'private_sentinel_excluded':True,'real_group_not_enabled':True},indent=2)+'\n')
            (args.output/'summary.json').write_text(json.dumps({'recorded_at':store.now(),'roles':results,'cost_eur':None,'effective_model':None,'requested_model':'gpt-6.1-sol','remote_gates':'open'},indent=2)+'\n')
        finally:worker.close()

if __name__=='__main__':main()
