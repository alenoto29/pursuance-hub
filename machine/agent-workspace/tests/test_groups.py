"""P4 routing with explicit fixture transports, no provider calls."""
import json
import unittest
import test_queue
from test_queue import Fake
from queue_worker import Worker
import store
from contextlib import closing

class GroupTest(unittest.TestCase):
    setUp = test_queue.QueueTest.setUp
    tearDown = test_queue.QueueTest.tearDown
    call = test_queue.QueueTest.call
    send = test_queue.QueueTest.send
    def test_small_group_fallback_selective(self):
        cid=self.call('POST','/api/conversations',{'name':'Neutral','members':['product','ux','qa'],'coordinator':'product'}).json['id']
        self.assertEqual(self.send('bad',cid,recipients=['backend']).status_code,400)
        first=self.send('fallback',cid,text='@qa quoted text').json
        self.assertEqual([r['worker_id'] for r in first['runs']],['product']);self.worker.tick()
        selected=self.send('selected',cid,recipients=['qa','ux']).json
        self.assertEqual([r['worker_id'] for r in selected['runs']],['ux','qa']);self.assertEqual(selected['expected'],2)
        self.worker.tick();self.worker.tick()
        self.assertEqual(self.call('GET','/api/requests/selected').json['completed'],2)
        self.assertFalse(self.worker.tick());self.assertEqual(len(self.fake.prompts),3)

    def test_eight_partial_retry_isolation(self):
        cid=self.call('POST','/api/conversations',{'name':'Eight fixture','members':list(store.WORKERS),'coordinator':'product'}).json['id']
        self.call('POST','/api/conversations/dm-ux/messages',{'request_id':'private','text':'PRIVATE_P4_SENTINEL'})
        class Partial(Fake):
            def execute(self,prompt,**kw):
                wid=json.loads(prompt)['authorized_data']['worker_id'];self.prompts.append(prompt)
                if wid=='ux':return {'state':'failed','text':'','error':'fixture_failure'}
                return {'state':'completed','text':'Fixture @qa non ricorsiva.'}
        fake=Partial();worker=Worker(self.db,fake)
        payload={'request_id':'all','text':'Neutral consultation','mode':'real','recipients':list(store.WORKERS)}
        accepted=self.call('POST','/api/conversations/'+cid+'/messages',payload).json
        for _ in range(8):self.assertTrue(worker.tick())
        worker.recover();replay=self.call('POST','/api/conversations/'+cid+'/messages',payload).json
        self.assertEqual(replay['completed'],7);self.assertEqual(replay['failed'],1)
        self.assertEqual([r['id'] for r in replay['runs']],[r['id'] for r in accepted['runs']])
        self.assertFalse(worker.tick());self.assertEqual(len(fake.prompts),8)
        self.assertNotIn('PRIVATE_P4_SENTINEL',''.join(fake.prompts))

    def test_group_unknown_blocks_remainder(self):
        r=self.send('uncertain','product-room',recipients=['product','ux']).json
        with closing(store.connect(self.db)) as db,db:db.execute("UPDATE run SET state='running' WHERE id=?",(r['runs'][0]['id'],))
        self.worker.recover();self.assertFalse(self.worker.tick())
        result=self.call('GET','/api/requests/uncertain').json
        self.assertEqual([r['state'] for r in result['runs']],['needs_reconciliation','queued']);self.assertEqual(self.fake.prompts,[])
