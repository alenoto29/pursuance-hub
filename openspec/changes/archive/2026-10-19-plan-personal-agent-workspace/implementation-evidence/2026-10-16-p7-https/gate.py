import json,subprocess,tempfile,time,signal,socket,hashlib
from pathlib import Path
ROOT=Path('/Users/alenoto29/pursuance-hub');APP=ROOT/'personal/tools/agent-workspace';OUT=ROOT/'.tmp/agent-workspace-p7-https/attempt3';OUT.mkdir(exist_ok=True)
cli='tailscale'
def status():return json.loads(subprocess.check_output([cli,'status','--json'],text=True))
def serve_status():return json.loads(subprocess.check_output([cli,'serve','status','--json'],text=True))
d=status();assert d['BackendState']=='Running';assert serve_status()=={}
self=d['Self'];origin='https://'+self['DNSName'].rstrip('.');owner=d['User'][str(self['UserID'])]['LoginName']
checks=[];app=None;proxy=None
def passed(name):checks.append(name);print('PASS '+name,flush=True)
def stop_app():
 global app
 if app:
  app.terminate()
  try:app.wait(timeout=5)
  except subprocess.TimeoutExpired:app.kill();app.wait(timeout=5)
  app=None
with tempfile.TemporaryDirectory(prefix='workspace-private-https-') as tmp:
 data=Path(tmp)/'data';cookie=Path(tmp)/'cookie';hdr=Path(tmp)/'headers'
 def curl(path='/',method='GET',payload=None,headers=None,auth=False,url=None):
  cmd=['curl','--silent','--show-error','--max-time','8','--noproxy','*','--request',method,'--dump-header',str(hdr),'--write-out','\n%{http_code}', '--cookie-jar',str(cookie)]
  if auth:cmd+=['--cookie',str(cookie)]
  for k,v in (headers or {}).items():cmd+=['--header',k+': '+v]
  if payload is not None:cmd+=['--header','Content-Type: application/json','--data-binary','@-']
  cmd+=[(url or origin)+path]
  r=subprocess.run(cmd,input=json.dumps(payload) if payload is not None else None,text=True,capture_output=True,timeout=12)
  if r.returncode:raise RuntimeError('HTTPS transport failed: curl exit '+str(r.returncode))
  body,code=r.stdout.rsplit('\n',1)
  try:body=json.loads(body)
  except ValueError:pass
  return int(code),body,hdr.read_text()
 def start(owner_override=None):
  global app
  app=subprocess.Popen([str(APP/'.venv/bin/python'),str(APP/'app.py'),'serve','--data-dir',str(data),'--port','4736','--remote-origin',origin,'--tailscale-owner',owner_override or owner],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(100):
   if app.poll() is not None:raise RuntimeError('app exited')
   try:
    with socket.create_connection(('127.0.0.1',4736),timeout=.1):return
   except OSError:time.sleep(.05)
  raise RuntimeError('app readiness')
 try:
  with socket.socket() as s:
   s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',4736))
  start();code,_,_=curl(url='http://127.0.0.1:4736');assert code==403;passed('Direct loopback without trusted identity denied')
  proxy=subprocess.Popen([cli,'serve','--https=443','http://127.0.0.1:4736'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(80):
   if proxy.poll() is not None:raise RuntimeError('Serve exited')
   if serve_status():break
   time.sleep(.1)
  cfg=serve_status();assert cfg and not cfg.get('AllowFunnel');passed('Foreground private Serve configured; Funnel absent')
  code,body,headers=curl();assert code==200;assert 'no-store' in headers.lower();passed('Real HTTPS page; curl certificate verification enabled')
  assert curl('/api/bootstrap')[0]==401;passed('Real HTTPS anonymous protected read denied')
  token=(data/'owner.token').read_text()
  assert curl('/login','POST',{'token':token},{'Origin':'https://evil.test'})[0]==403
  assert curl('/login','POST',{'token':token})[0]==403
  assert curl('/login','POST',{'token':'invalid'},{'Origin':origin})[0]==401;passed('Login invalid token and cross-origin/missing Origin denied via HTTPS')
  code,body,headers=curl('/login','POST',{'token':token},{'Origin':origin});assert code==200;csrf=body['csrf']
  assert all(x.lower() in headers.lower() for x in ['__Host-agent_workspace=','Secure','HttpOnly','SameSite=Strict']);assert 'Domain=' not in headers;passed('HTTPS owner login; Secure HttpOnly SameSite host cookie')
  code,body,_=curl('/api/bootstrap',auth=True);assert code==200 and len(body['workers'])==8;passed('Authenticated HTTPS bootstrap eight workers')
  assert curl('/logout','POST',{}, {'Origin':'https://evil.test','X-CSRF-Token':csrf},True)[0]==403
  assert curl('/logout','POST',{}, {'Origin':origin},True)[0]==403;passed('HTTPS mutation Origin/CSRF enforced')
  # Injected identity is removed/replaced by Serve, retaining actual authenticated owner.
  assert curl('/',headers={'Tailscale-User-Login':'forged@example.test'},auth=True)[0]==200;passed('Serve overwrites client-supplied foreign identity header with actual owner')
  # Simulated discussion only, no runtime or operational dispatch.
  payload={'request_id':'private-https-neutral-v1','text':'Fixture HTTPS, nessun provider','fixture':'success'}
  code,result,_=curl('/api/conversations/dm-product/messages','POST',payload,{'Origin':origin,'X-CSRF-Token':csrf},True);assert code==201
  assert curl('/api/conversations/dm-product/messages','POST',payload,{'Origin':origin,'X-CSRF-Token':csrf},True)[0]==200;passed('HTTPS fixture message accepted once; same request deduplicated')
  # Hold an independent cookie copy for server-side revocation proof.
  replay=Path(tmp)/'replay';replay.write_bytes(cookie.read_bytes())
  assert curl('/logout','POST',{}, {'Origin':origin,'X-CSRF-Token':csrf},True)[0]==200
  cookie.write_bytes(replay.read_bytes());assert curl('/api/bootstrap',auth=True)[0]==401;passed('HTTPS logout revokes replayed session server-side')
  stop_app();start('non-owner@example.invalid');assert curl('/')[0]==403
  assert curl('/',headers={'Tailscale-User-Login':'non-owner@example.invalid'})[0]==403;passed('Actual Serve identity mismatch denied, even with forged allowlisted header (policy-negative fixture)')
  # Fresh Chrome verification against true private TLS, with independent login.
  import sysconfig,sys
  # Playwright is in system Python; run a separate small browser script with private state stdin.
  browser_script=OUT/'browser.py'
  browser_script.write_text('''import json,sys\nfrom playwright.sync_api import sync_playwright,expect\nd=json.load(sys.stdin)\nwith sync_playwright() as p:\n b=p.chromium.launch(channel="chrome",headless=True);c=b.new_context();page=c.new_page();page.goto(d["origin"]);page.locator("#token").fill(d["token"]);page.get_by_role("button",name="Accedi",exact=True).click();expect(page.locator("#workspace")).to_be_visible();cookie=next(x for x in c.cookies() if x["name"]=="__Host-agent_workspace");assert cookie["secure"] and cookie["httpOnly"];page.reload();expect(page.locator("#workspace")).to_be_visible();page.locator("#logout").click();expect(page.locator("#login")).to_be_visible();assert not any(x["name"]=="__Host-agent_workspace" for x in c.cookies());b.close()\nprint("Chrome true HTTPS login/reload/logout PASS")\n''')
  stop_app();start()
  r=subprocess.run(['python3',str(browser_script)],input=json.dumps({'origin':origin,'token':token}),capture_output=True,text=True,timeout=45)
  if r.returncode:raise RuntimeError('Chrome private TLS gate failed; exit '+str(r.returncode))
  passed('Chrome real private HTTPS, valid TLS, Secure cookie, reload and logout')
 finally:
  stop_app()
  if proxy:
   proxy.send_signal(signal.SIGINT)
   try:proxy.wait(timeout=5)
   except subprocess.TimeoutExpired:proxy.terminate();proxy.wait(timeout=5)
  for _ in range(30):
   if serve_status()=={}:break
   time.sleep(.1)
  stopped=serve_status()=={}
  result={'result':'PASS' if len(checks)==13 and stopped else 'INCOMPLETE','checks':checks,'count':len(checks),'provider_calls':0,'replayed':False,'tls_verification':True,'browser_transport':'actual HTTPS, no interception, no ignore_https_errors','foreign_user_policy_negative':'actual Serve requester compared with intentionally different allowlist; not a second foreign Tailscale account','physical_iphone_tested':False,'serve_stopped':stopped,'app_stopped':app is None,'tailscale_after':status()['BackendState']}
  (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
