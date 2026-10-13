import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {createServer} from 'node:http';
import {fileURLToPath} from 'node:url';
import {join,dirname} from 'node:path';

// Uses native CDP and an existing test Chrome; no npm runtime dependencies.
const project=dirname(dirname(fileURLToPath(import.meta.url)));
const intro=await readFile(join(project,'intro.html'),'utf8');
const body=await readFile(join(project,'testo.html'),'utf8');
const html='<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Papernest comparator test</title><style>body{margin:16px;background:white}h1{font:24px sans-serif}</style></head><body><h1>Offerte luce e gas</h1><p id="outside">Theme content outside the comparator</p>'+intro+body+'</body></html>';
let checks=0;
function check(condition,label){assert.ok(condition,label);checks++;console.log('PASS '+label);}
check(!intro.includes(String.fromCharCode(36))&&!body.includes(String.fromCharCode(36)),'No WordPress constant delimiters');
check(!/<(?:html|head|body)\b/i.test(intro+body),'Deliverables are HTML fragments');
check(!/<script\b[^>]*src=/i.test(intro+body),'No external scripts');
const server=createServer((request,response)=>{response.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});response.end(html);});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const endpoint=process.env.CDP_ENDPOINT||'http://127.0.0.1:9222';
const origin='http://127.0.0.1:'+server.address().port;
let ws;let target;let nextId=0;const pending=new Map();const runtimeErrors=[];const requests=[];
try{
  target=await (await fetch(endpoint+'/json/new?'+encodeURIComponent(origin),{method:'PUT'})).json();
  ws=new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
  ws.onmessage=function(event){const message=JSON.parse(event.data);if(message.id){const handler=pending.get(message.id);if(handler){pending.delete(message.id);clearTimeout(handler.timer);message.error?handler.reject(new Error(JSON.stringify(message.error))):handler.resolve(message.result);}}else if(message.method==='Runtime.exceptionThrown')runtimeErrors.push(message.params);else if(message.method==='Network.requestWillBeSent')requests.push(message.params.request.url);};
  function cdp(method,params={}){return new Promise((resolve,reject)=>{const id=++nextId;const timer=setTimeout(()=>{pending.delete(id);reject(new Error('CDP timeout: '+method));},10000);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));});}
  async function evaluate(fn,...args){const expression='('+fn.toString()+')(...'+JSON.stringify(args)+')';const result=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
  await cdp('Runtime.enable');await cdp('Network.enable');await cdp('Page.enable');
  await cdp('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  await cdp('Page.navigate',{url:origin});
  for(let attempt=0;attempt<30;attempt++){if(await evaluate(()=>document.querySelector('#pec-comparator')?.dataset.initialized==='true'))break;await new Promise(resolve=>setTimeout(resolve,50));}
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===6),'Initial results and pagination');
  check(await evaluate(()=>document.querySelector('.pec-card').dataset.offerId==='engie-punto-fisso-luce-luce'),'Price order ignores commercial priority');
  check(await evaluate(()=>document.querySelector('.pec-card .pec-price-value').textContent.includes('30,71')),'2500 kWh monthly calculation');
  async function change(id,value){await evaluate((id,value)=>{const node=document.getElementById(id);if(node.type==='checkbox')node.checked=value;else node.value=value;node.dispatchEvent(new Event('change',{bubbles:true}));},id,value);}
  async function click(id){await evaluate(id=>{const button=document.getElementById(id);button.focus();button.click();},id);}
  async function profile(values){await evaluate(values=>{for(const [id,value] of Object.entries(values))document.getElementById('pec-'+id).value=value;document.getElementById('pec-profile').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));},values);}
  await click('pec-yearly');
  check(await evaluate(()=>document.querySelector('.pec-card .pec-price-value').textContent.includes('368,50')),'Annual toggle uses same cost');
  await profile({usage:'2600',baseline:'500',cap:'00100'});
  check(await evaluate(()=>document.querySelector('.pec-card .pec-price-value').textContent.includes('380,36')),'Annual calculation matches source CSV');
  check(await evaluate(()=>document.querySelector('.pec-card .pec-difference').textContent.includes('119,64')),'Comparable baseline difference');
  check(await evaluate(()=>document.getElementById('pec-profile-summary').textContent.includes('00100')),'CAP preserves leading zeros');
  check(await evaluate(()=>location.search.includes('pec_cap=00100')&&!location.search.includes('500')),'Profile URL excludes expenditure');
  await change('pec-pricing','variabile');
  check(await evaluate(()=>[...document.querySelectorAll('.pec-card')].every(n=>n.textContent.includes('Prezzo indicizzato'))),'Indexed filter');
  await change('pec-index','0.2');
  check(await evaluate(()=>document.querySelector('.pec-card').dataset.offerId==='illumia-luce-flex-luce'&&document.querySelector('.pec-card .pec-price-value').textContent.includes('604,00')),'Index scenario recalculates and reranks');
  await change('pec-index','');
  check(await evaluate(()=>document.getElementById('pec-index').value==='0.2'&&document.getElementById('pec-message').textContent.length>0),'Empty index is rejected');
  await click('pec-empty-reset');await change('pec-supplier','Iren');await change('pec-pricing','fisso');
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===2&&[...document.querySelectorAll('.pec-card h3')].every(n=>n.textContent==='Iren')),'Combined supplier and price filters');
  await change('pec-provider-limit','1');
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===1),'Provider cap');
  await click('pec-empty-reset');await change('pec-provider-limit','all');await click('pec-load-all');
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===10),'All electricity offers present');
  await change('pec-sort','fee');
  check(await evaluate(()=>document.querySelector('.pec-card').dataset.offerId==='engie-punto-fisso-luce-luce'),'Fee sorting');
  await change('pec-sort','unit');
  check(await evaluate(()=>document.querySelector('.pec-card').dataset.offerId==='iren-iren-quick-luce-web-top-luce'),'Energy unit sorting');
  await change('pec-sort','supplier-desc');
  check(await evaluate(()=>document.querySelector('.pec-card h3').textContent==='Magis'),'Supplier descending sort');
  await change('pec-partner',true);
  check(await evaluate(()=>[...document.querySelectorAll('.pec-card')].every(n=>n.textContent.includes('Partner Papernest'))),'Partner filter respects catalog flags');
  await evaluate(()=>document.querySelector('.pec-card details summary').click());
  check(await evaluate(()=>document.querySelector('.pec-card details').open&&document.querySelector('.pec-breakdown').textContent.includes('Non specificati')),'Price breakdown and missing bonus disclosure');
  await evaluate(()=>document.querySelectorAll('[data-select]')[0].click());await evaluate(()=>document.querySelectorAll('[data-select]')[1].click());await evaluate(()=>document.querySelectorAll('[data-select]')[2].click());await evaluate(()=>document.querySelectorAll('[data-select]')[3].click());
  check(await evaluate(()=>document.querySelectorAll('[data-select]:checked').length===3&&document.getElementById('pec-message').textContent.includes('massimo tre')),'Compare selection limited to three');
  await click('pec-open-compare');
  check(await evaluate(()=>document.getElementById('pec-compare-dialog').open&&document.querySelectorAll('.pec-compare-table thead th').length===4),'Three-offer comparison dialog');
  check(await evaluate(()=>document.activeElement.id==='pec-close-compare'),'Dialog initial focus');
  await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
  check(await evaluate(()=>!document.getElementById('pec-compare-dialog').open),'Escape closes comparison');
  check(await evaluate(()=>document.activeElement.id==='pec-open-compare'),'Dialog restores focus');
  await change('pec-pricing','fisso');
  check(await evaluate(()=>document.getElementById('pec-tray-label').textContent.startsWith('3')),'Selections survive filters');
  await click('pec-clear-compare');
  check(await evaluate(()=>document.getElementById('pec-tray').hidden),'Clear selections');
  await profile({usage:'0'});
  check(await evaluate(()=>!document.getElementById('pec-profile-error').hidden&&document.getElementById('pec-profile-summary').textContent.replaceAll('.','').includes('2600')),'Invalid consumption leaves valid state unchanged');
  await profile({usage:'2.5'});
  check(await evaluate(()=>!document.getElementById('pec-profile-error').hidden),'Fractional consumption validation');
  await profile({usage:'2600',cap:'12ab3'});
  check(await evaluate(()=>document.getElementById('pec-profile-error').textContent.includes('CAP')),'Invalid CAP validation');
  await profile({usage:'2600',cap:'',baseline:'0'});
  check(await evaluate(()=>document.querySelector('.pec-higher')!==null),'Zero baseline shows higher cost, not fabricated savings');
  await profile({usage:'2600',baseline:''});
  check(await evaluate(()=>document.querySelector('.pec-difference')===null),'Missing baseline produces no savings claim');
  await change('pec-service','gas');await profile({usage:'1400',cap:'',baseline:''});await change('pec-provider-limit','all');await click('pec-load-all');
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===10&&document.querySelector('.pec-card').dataset.offerId==='engie-punto-fisso-gas-gas'),'Gas switch imports genuine gas records only');
  check(await evaluate(()=>document.querySelector('.pec-card .pec-price-value').textContent.includes('734,30')),'Gas source arithmetic');
  check(await evaluate(()=>document.getElementById('pec-index').value==='0.5018'&&document.getElementById('pec-unit').textContent==='(Smc)'),'Gas unit and PSV assumption');
  await change('pec-pricing','variabile');await change('pec-index','0.6');
  check(await evaluate(()=>document.querySelector('.pec-card .pec-price-value').textContent.includes('994,00')),'Gas indexed arithmetic');
  await evaluate(()=>{history.pushState(null,'','?pec_service=luce&pec_usage=3000&pec_cap=00001&pec_period=month');dispatchEvent(new PopStateEvent('popstate'));});
  check(await evaluate(()=>document.getElementById('pec-profile-summary').textContent.replaceAll('.','').includes('3000')&&document.getElementById('pec-cap').value==='00001'&&document.getElementById('pec-monthly').getAttribute('aria-pressed')==='true'),'History restores supply and profile');
  await evaluate(()=>{history.pushState(null,'','?pec_service=bad&pec_usage=-1&pec_cap=%3Cscript%3E');dispatchEvent(new PopStateEvent('popstate'));});
  check(await evaluate(()=>document.getElementById('pec-usage').value==='2500'&&document.getElementById('pec-cap').value===''),'Untrusted URL input falls back safely');
  check(await evaluate(()=>[...document.querySelectorAll('.pec-card a,.pec-compare-table a')].every(n=>new URL(n.href).origin==='https://www.papernest.it')),'CTA handoff uses source Papernest destinations');
  check(await evaluate(()=>document.querySelectorAll('[id]').length===new Set([...document.querySelectorAll('[id]')].map(n=>n.id)).size),'No duplicate element IDs');
  check(await evaluate(()=>[...document.querySelectorAll('.pec-intro input,.pec-intro select,.pec-comparator input,.pec-comparator select')].every(n=>n.labels.length>0)),'Every form control has an accessible label');
  check(await evaluate(()=>getComputedStyle(document.getElementById('outside')).fontFamily===getComputedStyle(document.body).fontFamily),'Styles do not override external theme content');
  await mkdir(join(project,'.tmp'),{recursive:true});
  await evaluate(()=>window.scrollTo(0,0));
  for(const width of [1440,1024,768,390,320]){
    await cdp('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<768});
    check(await evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'No page overflow at '+width+'px');
    if(width===390){await click('pec-filter-toggle');check(await evaluate(()=>document.getElementById('pec-filter-toggle').getAttribute('aria-expanded')==='true'&&getComputedStyle(document.getElementById('pec-filters')).display!=='none'),'Mobile filter expands');await click('pec-filter-toggle');}
    if(width===1440||width===390){await evaluate(()=>window.scrollTo(0,0));const shot=await cdp('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await writeFile(join(project,'.tmp','preview-'+width+'.png'),Buffer.from(shot.data,'base64'));}
  }
  await profile({usage:'100000',baseline:'1000000'});await change('pec-pricing','variabile');await change('pec-index','10');
  check(await evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'Extreme valid values do not overflow mobile');
  await profile({usage:'100001'});
  check(await evaluate(()=>!document.getElementById('pec-profile-error').hidden),'Excessive consumption is rejected');
  await evaluate(()=>document.getElementById('pec-profile').reset());
  await profile({usage:'',cap:'',baseline:''});
  check(await evaluate(()=>!document.getElementById('pec-profile-error').hidden),'Empty consumption is rejected');
  await evaluate(()=>{history.pushState(null,'','');dispatchEvent(new PopStateEvent('popstate'));});
  check(runtimeErrors.length===0,'No uncaught runtime errors');
  check(requests.every(url=>url.startsWith(origin)),'No external requests from comparator');
  await evaluate(html=>{document.open();document.write(html);document.close();},body);
  check(await evaluate(()=>document.querySelectorAll('.pec-card').length===6&&document.querySelectorAll('#pec-profile').length===1),'testo.html initializes by itself without intro.html');
  await writeFile(join(project,'.tmp','preview.html'),html);
  await writeFile(join(project,'.tmp','test-results.json'),JSON.stringify({checks,runtimeErrors,viewports:[1440,1024,768,390,320],source:'offer_catalog.from_ops.csv'},null,2));
  console.log('Verified '+checks+' checks.');
}finally{
  if(ws)ws.close();
  if(target)await fetch(endpoint+'/json/close/'+target.id).catch(()=>{});
  server.closeAllConnections();
  await new Promise(resolve=>server.close(resolve));
}
