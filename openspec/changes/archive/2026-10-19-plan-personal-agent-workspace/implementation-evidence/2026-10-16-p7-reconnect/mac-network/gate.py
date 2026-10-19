import json,subprocess,sqlite3,secrets,time
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
ROOT=Path('/Users/alenoto29/pursuance-hub');B=ROOT/'.tmp/agent-workspace-p7-phone';S=json.loads((B/'state.json').read_text());DB=Path(S['data_dir'])/'workspace.sqlite3';OUT=B/'mac-network';OUT.mkdir(exist_ok=False);suffix=secrets.token_hex(2).upper();A='P74-MAC-ACCEPTED-'+suffix;Z='P74-MAC-OFFLINE-'+suffix;checks=[];disconnected=False;restored=False;result={'result':'INCOMPLETE','provider_calls':0,'replayed':False,'physical_phone_test':False,'case':'actual Mac disconnected from private network,not suspension or emulator offline switch','markers':{'accepted':A,'offline':Z}}
def status():return json.loads(subprocess.check_output(['tailscale','status','--json']))['BackendState']
def rows(marker):
 with closing(sqlite3.connect('file:'+str(DB)+'?mode=ro',uri=True)) as db:
  return [{'request_id':r[0],'run_id':r[1],'state':r[2],'mode':r[3]} for r in db.execute('SELECT m.request_id,r.id,r.state,r.mode FROM message m JOIN run r ON m.request_id=r.request_id WHERE m.author IS NULL AND m.text=?',(marker,))]
def passed(s):checks.append(s);print('PASS '+s,flush=True)
def restore():
 global disconnected,restored
 if disconnected:
  r=subprocess.run(['tailscale','up','--accept-routes','--timeout=15s'],capture_output=True,text=True,timeout=20)
  if r.returncode:raise RuntimeError('Tailscale restore failed;exit '+str(r.returncode))
  assert status()=='Running';disconnected=False;restored=True
assert status()=='Running';assert not rows(A) and not rows(Z)
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True);ctx=browser.new_context(viewport={'width':393,'height':852});page=ctx.new_page()
 try:
  page.goto(S['origin']);page.locator('#token').fill((Path(S['data_dir'])/'owner.token').read_text());page.get_by_role('button',name='Accedi',exact=True).click();expect(page.locator('#workspace')).to_be_visible();page.locator('button[data-cid="dm-backend"]').click();expect(page.locator('#status')).to_have_text('');page.locator('#draft').fill(A);page.locator('#send').click();expect(page.locator('#pending')).to_be_hidden();assert len(rows(A))==1;accepted_before=rows(A);passed('New neutral fixture accepted on real HTTPS before Mac disconnect')
  down=subprocess.run(['tailscale','down'],capture_output=True,text=True,timeout=10);assert down.returncode==0;disconnected=True;assert status()=='Stopped'
  probe=subprocess.run(['curl','--silent','--show-error','--noproxy','*','--connect-timeout','2','--max-time','5',S['origin']+'/api/bootstrap'],capture_output=True,text=True,timeout=8);assert probe.returncode!=0;result['offline_transport_probe_exit']=probe.returncode;passed('Mac Tailscale Stopped;real private HTTPS unavailable while local app remains running')
  page.locator('#draft').fill(Z);page.locator('#send').click();expect(page.locator('#pending')).to_be_visible();pending=page.evaluate("JSON.parse(localStorage.getItem('studio-drafts-v1'))['dm-backend'].pending.request_id");assert not rows(Z);assert rows(A)==accepted_before;result['before_reconnect']={'accepted':accepted_before,'offline':rows(Z),'pending_request_id':pending,'mac_state':'Stopped'};page.screenshot(path=str(OUT/'mac-disconnected.png'),full_page=True);passed('Offline request stored pending in browser;not accepted in DB;prior accepted result unchanged')
  restore()
  for _ in range(50):
   probe=subprocess.run(['curl','--silent','--noproxy','*','--max-time','2','--output','/dev/null','--write-out','%{http_code}',S['origin']+'/api/bootstrap'],capture_output=True,text=True,timeout=4)
   if probe.returncode==0 and probe.stdout=='401':break
   time.sleep(.1)
  else:raise RuntimeError('Private route did not restore')
  passed('Mac reconnect restored same private HTTPS route,anonymous reads still401')
  if page.locator('#pending').is_visible():page.locator('#retry').click()
  expect(page.locator('#pending')).to_be_hidden(timeout=15000);assert len(rows(Z))==1 and rows(Z)[0]['request_id']==pending;assert rows(A)==accepted_before;passed('Recovered same pending request UUID exactly once;no new request key')
  page.reload();expect(page.locator('#workspace')).to_be_visible();page.locator('button[data-cid="dm-backend"]').click();expect(page.locator('#status')).to_have_text('');expect(page.locator('.message.owner').filter(has_text=A)).to_have_count(1);expect(page.locator('.message.owner').filter(has_text=Z)).to_have_count(1);page.screenshot(path=str(OUT/'mac-reconnected.png'),full_page=True);passed('Reload retrieves accepted snapshots/events without duplicate bubbles or runs')
  result.update(result='PASS',after_reconnect={'accepted':rows(A),'offline':rows(Z),'mac_state':status()},checks=checks,count=len(checks),network_restored=restored)
 finally:
  try:restore()
  finally:
   result.update(checks=checks,count=len(checks),network_restored=restored,final_mac_state=status());(OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n');browser.close();print(json.dumps({k:v for k,v in result.items() if k not in ['before_reconnect','after_reconnect']},indent=2),flush=True)
