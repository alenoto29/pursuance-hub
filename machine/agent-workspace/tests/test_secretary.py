"""Secretary scope and durable requests. Fixture transport is not provider evidence."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_summaries as fixtures

class SecretaryTest(fixtures.SummaryTest):
    # Keep only local setup/helpers, not the summary test cases.
    def test_modes_scope_dedup_and_no_implicit_tasks(self):
        private=self.call('POST','/api/conversations/dm-product/messages',{'request_id':'private','text':'PRIVATE_SECRETARY_917'})
        source=self.call('POST','/api/conversations/dm-secretary/messages',{'request_id':'source','text':'Fixture dichiarata: bozza preparata, proposta da confermare.'}).json['messages'][0]['id']
        for mode in ['scan','wrap','review']:
            r=self.call('POST','/api/secretary/'+mode,{'request_id':mode});self.assertEqual(r.status_code,201)
            self.assertEqual(self.call('POST','/api/secretary/'+mode,{'request_id':mode}).json,r.json)
            raw=self.prompt(mode);manifest=r.json['runs'][0]['manifest']
            self.assertNotIn('PRIVATE_SECRETARY_917',raw)
            self.assertIn(source,manifest['secretary_recap']['source_ids'])
            self.assertEqual(manifest['secretary_mode'],mode)
            self.assertEqual(len(r.json['runs']),1);self.assertEqual(r.json['runs'][0]['worker_id'],'secretary')
            self.worker.tick()
        self.assertEqual(len(self.fake.prompts),3)
        self.assertEqual(self.call('POST','/api/secretary/wrap',{'request_id':'scan'}).status_code,409)
    def test_empty_delta_completed_baseline_and_shared_sources(self):
        r=self.call('POST','/api/secretary/scan',{'request_id':'empty'}).json
        self.assertEqual(r['runs'][0]['manifest']['secretary_recap']['records'],[])
        self.worker.tick()
        r=self.call('POST','/api/secretary/scan',{'request_id':'repeat'}).json
        self.assertEqual(r['runs'][0]['manifest']['secretary_recap']['delta_source_ids'],[])
        self.assertEqual(r['runs'][0]['manifest']['secretary_recap']['records'],[])
        self.assertEqual(self.call('POST','/api/secretary/invalid',{'request_id':'x'}).status_code,400)
        self.assertEqual(self.call('POST','/api/secretary/wrap',{}).status_code,400)

# Prevent inherited summary test methods from running twice.
for name in list(fixtures.SummaryTest.__dict__):
    if name.startswith('test_'):setattr(SecretaryTest,name,None)
