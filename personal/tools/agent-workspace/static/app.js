'use strict';
const $ = id => document.getElementById(id);
const el = (tag, content, cls) => { const e = document.createElement(tag); if (content !== undefined) e.textContent = content; if (cls) e.className = cls; return e; };
let state, csrf, current, generation = 0, returnFocus;
const views = new Map();
const saved = JSON.parse(localStorage.getItem('studio-drafts-v1') || '{}');
function view(cid) { if (!views.has(cid)) views.set(cid, {messages: new Map(), requests: new Map(), cursor: 0, before: null, context: [], shares: [], draft: saved[cid]?.draft || '', reply: saved[cid]?.reply || null, pending: saved[cid]?.pending || null, recipients: saved[cid]?.recipients || [], fixture: saved[cid]?.fixture || 'success', scroll: saved[cid]?.scroll ?? null}); return views.get(cid); }
function persist() { for (const [cid, v] of views) saved[cid] = {draft: v.draft, reply: v.reply, pending: v.pending, recipients: v.recipients, fixture: v.fixture, scroll: v.scroll}; localStorage.setItem('studio-drafts-v1', JSON.stringify(saved)); }
function status(message='',rid=null) { $('status').textContent = message; if(current)view(current).noticeRequest=rid; }
function outcomeNotice(r) { return r.runs.map(run=>`${name(run.worker_id)} ${run.state}`).join(', '); }
async function api(path, method='GET', payload) {
  const options = {method, headers: {}};
  if (payload !== undefined) { options.headers['Content-Type'] = 'application/json'; options.body = JSON.stringify(payload); }
  if (csrf) options.headers['X-CSRF-Token'] = csrf;
  const response = await fetch(path, options), data = await response.json();
  if (!response.ok) { const error = new Error(data.error?.message || 'Servizio non disponibile'); error.status = response.status; throw error; }
  return data;
}
function name(wid) { return state.workers.find(w => w.id === wid)?.name || 'Tu'; }
function button(label, action) { const b = el('button', label); b.type = 'button'; b.onclick = () => Promise.resolve(action()).catch(e => status(e.message)); return b; }
function showDialog(title) { returnFocus = document.activeElement; delete $('dialog-body').dataset.request; delete $('dialog-body').dataset.council; delete $('dialog-body').dataset.task; $('dialog-body').replaceChildren(el('h2', title)); $('dialog').showModal(); return $('dialog-body'); }
$('close-dialog').onclick = () => $('dialog').close();
$('dialog').addEventListener('close', () => returnFocus?.focus());
function saveCurrent() {
  if (!current) return;
  const v = view(current); v.draft = $('draft').value; v.recipients = Array.from($('recipients').selectedOptions, o => o.value); v.fixture = $('fixture').value; v.scroll = $('timeline').scrollTop; persist();
}
function nav() {
  const node = $('conversations'); node.replaceChildren();
  for (const kind of ['group','dm']) {
    node.append(el('h3', kind === 'group' ? 'Gruppi' : 'Messaggi diretti'));
    for (const c of state.conversations.filter(c => c.kind === kind && !c.id.startsWith('council-'))) { const b = button((kind === 'group' ? '# ' : '· ') + c.name, () => open(c.id)); b.dataset.cid = c.id; b.setAttribute('aria-current', String(c.id === current)); node.append(b); }
  }
}
async function boot() { state = await api('/api/bootstrap'); csrf = state.csrf; $('login').hidden = true; $('workspace').hidden = false; $('logout').hidden = false; $('runtime-mode').textContent = state.capabilities?.real_dm ? 'DM reali su richiesta · gruppi e consiglio opt-in · solo dati neutri' : 'Risposte simulate · solo dati fittizi'; await open(current || 'dm-product', false); }
async function open(cid, save=true) {
  if (save) saveCurrent();
  current = cid; const gen = ++generation, v = view(cid), c = state.conversations.find(c => c.id === cid);
  nav(); $('title').textContent = c.name; $('kind').textContent = c.kind === 'dm' ? 'Messaggio diretto · reale o simulazione' : 'Gruppo · reale o simulazione';
  $('members').textContent = c.kind === 'dm' ? 'Storia separata dagli altri DM e gruppi' : c.members.map(name).join(' · ') + ' / Coordina: ' + name(c.coordinator);
  $('recipients').replaceChildren(...c.members.map(w => { const o=el('option', name(w)); o.value=w; o.selected=v.recipients.includes(w); return o; }));
  $('recipient-label').hidden = c.kind === 'dm'; $('all').hidden = c.kind === 'dm'; $('draft').value=v.draft; $('fixture').value=v.fixture; $('real-option').disabled=!(c.kind==='dm'?state.capabilities?.real_dm:state.capabilities?.real_group); if($('real-option').disabled && $('fixture').value==='real') $('fixture').value='success'; composer(); render(); status('Caricamento…');
  try { const page = await api(`/api/conversations/${cid}/messages`); merge(v,page); await loadRequests(v,page.messages); if (gen === generation) { render(); status(); $('timeline').scrollTop = v.scroll === null ? $('timeline').scrollHeight : v.scroll; } }
  catch(e) { if(gen===generation) { status(e.message); $('messages').append(button('Riprova caricamento', () => open(cid, false))); } }
}
function merge(v,page) { for (const m of page.messages) v.messages.set(m.id,m); v.before = page.before; v.cursor=page.cursor; v.context=page.context; v.shares=page.shared_excerpts||[]; }
function mergeRequest(v,r) { v.requests.set(r.request_id,r); for(const m of r.messages)v.messages.set(m.id,m); }
async function loadRequests(v,messages) { await Promise.all([...new Set(messages.map(m=>m.request_id))].map(async rid=>mergeRequest(v,await api('/api/requests/'+encodeURIComponent(rid))))); }
function composer() { const v=view(current); $('pending').hidden=!v.pending; $('send').disabled=!!v.pending; $('reply').replaceChildren(); $('reply').hidden=!v.reply; if(v.reply) $('reply').append(el('span', 'Risposta a ' + v.reply), button('Annulla risposta',()=>{v.reply=null;persist();composer();})); }
function render() {
  const v=view(current), node=$('messages'); node.replaceChildren(); $('older').hidden=!v.before;
  for(const m of [...v.messages.values()].sort((a,b)=>a.seq-b.seq)) {
    const article=el('article', undefined, 'message ' + (m.author ? '' : 'owner')); article.dataset.message=m.id;
    const meta=el('div',undefined,'meta'); meta.append(el('strong',name(m.author)),el('span',!m.author?'Tu':m.mode==='real'?'Reale':'Simulata'),el('time',new Date(m.created_at).toLocaleTimeString('it',{hour:'2-digit',minute:'2-digit'}))); article.append(meta);
    if(m.reply_to) { const original=v.messages.get(m.reply_to); article.append(el('div', original ? '↳ ' + original.text.slice(0,100) : '↳ Messaggio ' + m.reply_to, 'ref')); }
    article.append(el('div',m.text,'bubble'),button('Rispondi',()=>{v.reply=m.id;persist();composer();$('draft').focus();}),button('Esito e contesto',()=>details(m.request_id))); if(!current.startsWith('council-'))article.append(button('Proponi memoria',()=>memoryForm(m)),button('Aggiungi a Inbox',()=>inboxForm(m))); if(state.conversations.find(c=>c.id===current)?.kind==='dm')article.append(button('Condividi estratto',()=>shareForm(m))); if(!m.author) { const r=v.requests.get(m.request_id); if(r) { article.append(requestCounts(r)); for(const run of r.runs) article.append(runStatus(run,r,cidForRequest(r))); } } if(m.author==='secretary')article.append(button('Fonti del recap',()=>recapSources(m))); node.append(article);
  }
  if(!v.messages.size) node.append(el('p','Qui inizia la conversazione. Scrivi una domanda fittizia per provare il flusso.','empty'));
  $('context').replaceChildren(el('span',v.context.length ? v.context.map(p=>`${p.name} · brief v${p.revision}`).join(' | ') : 'Nessun brief condiviso con questa conversazione.')); for(const share of v.shares){const detail=el('details');detail.append(el('summary','Estratto condiviso · '+share.source.conversation_name),el('p',share.text),el('p','Fonte: '+share.source.message_id+' · '+share.destination.name,'muted'));$('context').append(detail);} $('context').append(button('Incarichi della conversazione',()=>taskList(current))); composer();
}
function requestCounts(r) { const runs=r.runs||[]; return el('p',`Destinatari attesi: ${runs.length} · completati: ${runs.filter(run=>run.state==='completed').length} · falliti: ${runs.filter(run=>run.state==='failed').length} · annullati: ${runs.filter(run=>run.state==='cancelled').length} · mancanti o parziali: ${runs.filter(run=>!['completed','failed','cancelled'].includes(run.state)).length}`,'request-counts'); }
function cidForRequest(r) { return r.messages[0]?.conversation_id || current; }
function runStatus(run,r,cid) {
  const box=el('section',undefined,'run-status'); box.dataset.run=run.id;
  box.append(el('p',`${name(run.worker_id)} · ${run.mode==='real'?'Reale':'Simulata'} · ${run.state}`));
  if(run.unknown_archive) box.append(el('p','Archiviata su decisione owner · esito remoto ignoto; nessun reinvio.','run-error'));
  if(run.error) box.append(el('p','Errore: '+(typeof run.error==='string'?run.error:JSON.stringify(run.error)),'run-error'));
  if(run.partial_text && run.state!=='completed') box.append(el('p','Testo parziale · non è una risposta finale'),el('div',run.partial_text,'bubble partial'));
  if(run.context_stale || r.context_stale) box.append(el('p','Contesto superato: brief, estratti o autorizzazioni sono cambiati. Questa run conserva il manifest originale.','run-error'));
  if(run.mode==='real' && ['queued','running'].includes(run.state)) box.append(button('Ferma run',()=>controlRun(run,'cancel',r,cid)));
  if(run.state==='cancel_requested') box.append(el('p','Stop locale richiesto. L’arresto remoto non è confermato.'));
  if(run.state==='needs_reconciliation'&&!run.unknown_archive) box.append(el('p','Esito incerto: controlla lo stato remoto prima di un nuovo invio.'),button('Riconcilia stato',()=>controlRun(run,'reconcile',r,cid)));
  return box;
}
async function controlRun(run,action,r,cid) {
  const result=await api('/api/runs/'+encodeURIComponent(run.id)+'/'+action,'POST',{});
  mergeRequest(view(cid),result); if(current===cid)render();
  if($('dialog').open && $('dialog-body').dataset.request===r.request_id) renderDetails(result,$('dialog-body'));
  status(action==='cancel'?'Stato di arresto aggiornato: '+outcomeNotice(result):'Riconciliazione aggiornata: '+outcomeNotice(result),r.request_id);
}
function renderDetails(r,d) {
  d.replaceChildren(el('h2','Esito e contesto della richiesta')); d.dataset.request=r.request_id;
  d.append(requestCounts(r),button('Aggiorna stato',()=>details(r.request_id,true)));
  for(const run of r.runs) {
    d.append(runStatus(run,r,cidForRequest(r)),el('p',run.mode==='real'?'Runtime reale · strumenti disabilitati. Manifest della versione usata:':'Nessun modello o strumento eseguito. Manifest della versione usata:'),el('pre',JSON.stringify({manifest:run.manifest,provider_thread_id:run.provider_thread_id||null,usage:run.usage||null},null,2)));
  }
}
async function details(rid,refresh=false) { const r=await api('/api/requests/'+encodeURIComponent(rid));mergeRequest(view(cidForRequest(r)),r);if(current===cidForRequest(r))render();const d=refresh?$('dialog-body'):showDialog('Esito e contesto della richiesta');renderDetails(r,d); }
$('draft').addEventListener('input',saveCurrent); $('fixture').onchange=saveCurrent; $('recipients').onchange=saveCurrent;
$('timeline').addEventListener('scroll',()=>{if(current){view(current).scroll=$('timeline').scrollTop;persist();}});
$('all').onclick=()=>{for(const o of $('recipients').options)o.selected=true;saveCurrent();};
$('send-form').onsubmit=async e=>{e.preventDefault();saveCurrent();const v=view(current);if(v.pending)return;v.pending={request_id:crypto.randomUUID(),text:v.draft,recipients:v.recipients,reply_to:v.reply,fixture:v.fixture==='real'?'success':v.fixture,mode:v.fixture==='real'?'real':'simulation'};persist();composer();await transmit(current);};
async function transmit(cid) {
  const v=view(cid),payload=v.pending;if(!payload)return;status('Invio…');
  try {
    let r;try {r=await api('/api/requests/'+encodeURIComponent(payload.request_id));}catch(e){if(e.status!==404)throw e;r=await api(`/api/conversations/${cid}/messages`,'POST',payload);}
    mergeRequest(v,r);v.pending=null;if(v.draft===payload.text){v.draft='';v.reply=null;}persist();
    if(current===cid){$('draft').value=v.draft;render();$('timeline').scrollTop=$('timeline').scrollHeight;status(r.runs.some(run=>run.state!=='completed')?outcomeNotice(r):'Messaggio salvato · '+(r.runs.some(run=>run.mode==='real')?'risposta reale':'risposte simulate'),r.request_id);$('draft').focus();}
  }catch(e){if(e.status&&e.status<500&&![401,403,409].includes(e.status)){v.pending=null;persist();}if(current===cid){composer();status(e.message+' Il testo è conservato.');}}
}
$('retry').onclick=()=>transmit(current);
$('recover-edit').onclick=()=>{const v=view(current);if(!v.pending)return;v.draft=v.pending.text;v.reply=v.pending.reply_to;v.pending=null;persist();$('draft').value=v.draft;composer();status('Testo recuperato. Un nuovo invio userà una nuova chiave; l’esito precedente resta consultabile.');};
$('older').onclick=async()=>{const cid=current,v=view(cid),top=$('timeline').scrollTop,height=$('timeline').scrollHeight;try{const p=await api(`/api/conversations/${cid}/messages?before=${v.before}`);for(const m of p.messages)v.messages.set(m.id,m);v.before=p.before;await loadRequests(v,p.messages);if(current===cid){render();$('timeline').scrollTop=top+$('timeline').scrollHeight-height;}}catch(e){status(e.message);}};
let polling=false;
async function poll(){if(polling||!current||$('workspace').hidden||document.hidden)return;polling=true;const cid=current,v=view(cid);try{const events=await api(`/api/events?conversation_id=${encodeURIComponent(cid)}&after=${v.cursor}`);const ids=new Set(events.events.map(event=>event.request_id));for(const [rid,r] of v.requests)if(r.runs.some(run=>['queued','running','cancel_requested'].includes(run.state)))ids.add(rid);for(const rid of ids)mergeRequest(v,await api('/api/requests/'+encodeURIComponent(rid)));v.cursor=events.cursor;if(ids.size&&current===cid){render();if(v.noticeRequest&&ids.has(v.noticeRequest))status(outcomeNotice(v.requests.get(v.noticeRequest)),v.noticeRequest);}}catch(e){status('Connessione interrotta: '+e.message+' Riprova o ricarica.');}finally{polling=false;}}
setInterval(poll,2500);document.addEventListener('visibilitychange',poll);
$('profile').onclick=()=>{const c=state.conversations.find(c=>c.id===current),d=showDialog(c.kind==='dm'?'Profilo del collega':'Membri del gruppo');for(const wid of c.members){const w=state.workers.find(w=>w.id===wid),detail=el('details');detail.append(el('summary',w.name+' · profilo v'+w.active_profile),el('pre',w.instructions));d.append(detail);}d.append(el('p','Profili versionati, strumenti disabilitati. La simulazione non dimostra competenza reale.','muted'));};
function input(label,value='',tag='input'){const l=el('label',label),i=el(tag);i.value=value;i.setAttribute('aria-label',label);l.append(i);return[l,i];}
function choices(parent,items,selected=[]){return items.map(([id,name])=>{const l=el('label',undefined,'check'),i=el('input');i.type='checkbox';i.value=id;i.checked=selected.includes(id);l.append(i,el('span',name));parent.append(l);return i;});}
$('new-group').onclick=()=>{const d=showDialog('Nuovo gruppo'),form=el('form'),[l,n]=input('Nome del gruppo');n.required=true;n.maxLength=120;form.append(l,el('p','Scegli membri e coordinatore. Per cambiare membri creerai un altro gruppo.'));const checks=choices(form,state.workers.map(w=>[w.id,w.name])),[cl,c]=input('Coordinatore','','select');for(const w of state.workers){const o=el('option',w.name);o.value=w.id;c.append(o);}form.append(cl,el('button','Crea gruppo'));form.onsubmit=async e=>{e.preventDefault();try{const r=await api('/api/conversations','POST',{name:n.value,members:checks.filter(i=>i.checked).map(i=>i.value),coordinator:c.value});$('dialog').close();saveCurrent();state=await api('/api/bootstrap');await open(r.id,false);}catch(e){status(e.message);}};d.append(form);};
$('projects').onclick=async()=>{try{const r=await api('/api/projects'),d=showDialog('Progetti e brief');d.append(el('p','Condividi il brief solo con le conversazioni scelte. La storia dei DM rimane separata.'),button('+ Nuovo progetto',()=>editProject()));for(const p of r.projects)d.append(button(`${p.name} · v${p.revisions.length}`,()=>editProject(p)));}catch(e){status(e.message);}};
function editProject(p){const d=$('dialog-body');d.replaceChildren(el('h2',p?'Modifica progetto':'Nuovo progetto'));const form=el('form'),[nl,n]=input('Nome',p?.name),[bl,b]=input('Brief',p?.revisions.at(-1).text,'textarea');n.required=true;n.maxLength=120;b.required=true;b.maxLength=24000;b.rows=6;form.append(nl,bl,el('p','Conversazioni autorizzate · solo brief, nessuna cronologia DM'));const checks=choices(form,state.conversations.filter(c=>!c.id.startsWith('council-')).map(c=>[c.id,c.name]),p?.conversations),preview=el('pre');form.append(preview);const refresh=()=>{preview.textContent='Anteprima condivisione\n'+b.value+'\n\nDestinazioni: '+checks.filter(i=>i.checked).map(i=>state.conversations.find(c=>c.id===i.value).name).join(', ');};form.oninput=refresh;refresh();const submit=el('button','Conferma e salva brief');form.append(submit);form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{await api('/api/projects'+(p?'/'+p.id:''),p?'PUT':'POST',{name:n.value,brief:b.value,conversations:checks.filter(i=>i.checked).map(i=>i.value),expected_revision:p?.revisions.at(-1).revision});$('dialog').close();await open(current);status('Brief salvato. I nuovi contesti usano revisione e grant aggiornati.');}catch(e){status(e.message);}finally{submit.disabled=false;}};d.append(form);if(p){const history=el('details');history.append(el('summary','Revisioni precedenti'));for(const r of p.revisions)history.append(el('pre',`v${r.revision} · ${r.created_at}\n${r.text}`));d.append(history);}}
$('login-form').onsubmit=async e=>{e.preventDefault();try{const r=await api('/login','POST',{token:$('token').value});csrf=r.csrf;$('token').value='';status();await boot();}catch(e){status(e.message);}};
$('logout').onclick=async()=>{try{await api('/logout','POST',{});for(const key of Object.keys(localStorage))if(key.startsWith('studio-'))localStorage.removeItem(key);location.reload();}catch(e){status(e.message);}};
boot().catch(e=>{if(e.status!==401)status(e.message);});

// Council is an explicit, persistent workflow separate from chat and DM drafts.
const councilRoles=['product','ux','tech','frontend','backend','qa','delivery'];
let councilSnapshot=null, councilTimerBusy=false;
function councilData(title,value,parent) { const section=el('details');section.append(el('summary',title),el('pre',typeof value==='string'?value:JSON.stringify(value,null,2)));parent.append(section); }
async function councilList() {
  const result=await api('/api/councils'),d=showDialog('Consigli Product Room');delete d.dataset.council;
  d.append(el('p','Un consiglio consulta sette ruoli in tre round. La chat di gruppo resta una richiesta distinta.'),button('+ Nuovo consiglio',()=>councilForm()));
  if(!state.capabilities?.council)d.append(el('p','Runtime council non attivo. Puoi consultare le sessioni salvate.','muted'));
  const pending=JSON.parse(localStorage.getItem('studio-council-pending')||'null');
  if(pending)d.append(el('p','Avvio non confermato. Recupera la stessa richiesta; nessun nuovo intento viene creato.'),button('Recupera avvio consiglio',()=>startCouncil(pending)));
  const last=localStorage.getItem('studio-last-council');if(last&&result.councils.some(c=>c.id===last))d.append(button('Riprendi ultimo consiglio',()=>openCouncil(last)));
  for(const c of result.councils)d.append(button(`${c.brief?.objective||c.objective||c.id} · ${c.state}`,()=>openCouncil(c.id)));
  if(!result.councils.length)d.append(el('p','Nessun consiglio salvato.','muted'));
}
$('councils').onclick=()=>councilList().catch(e=>status(e.message));
function councilForm(previous=null,prepared=null) {
  const d=$('dialog-body');delete d.dataset.council;d.replaceChildren(el('h2',previous?'Rivedi requisiti del consiglio':'Nuovo consiglio'));
  const form=el('form'),initial=prepared||previous?.brief||JSON.parse(localStorage.getItem('studio-council-draft')||'{}'),fields={};
  function field(key,label,value,tag='textarea') { const [l,i]=input(label,value??'',tag);i.name=key;i.required=['objective','scope','options','weight_reason','reason'].includes(key);if(tag==='textarea'){i.rows=3;i.maxLength=12000;}fields[key]=i;form.append(l);return i; }
  field('objective','Obiettivo',initial.objective);field('sources','Fonti condivise · una per riga',(initial.sources||[]).join('\n'));
  field('options','Opzioni · una per riga',(initial.options||[]).map(o=>o.label).join('\n'));field('scope','Ambito e vincoli',initial.scope);
  form.append(el('p','Gruppo sorgente: Product Room. Il consiglio riceve i brief già autorizzati a quel gruppo e le fonti qui elencate.','muted'),el('h3','Sette votanti e pesi · valori da 1 a 3'),el('p','Ogni ruolo vota. Spiega i pesi prima di avviare; la segretaria opzionale non vota.','muted'));
  const weights=el('div',undefined,'council-weights');
  for(const role of councilRoles){const[l,i]=input(name(role),initial.weights?.[role]??1);i.type='number';i.min='1';i.max='3';i.step='1';i.required=true;fields[role]=i;weights.append(l);}form.append(weights);
  field('weight_reason','Motivo dei pesi',initial.weight_reason);
  const[l,max]=input('Limite totale chiamate · minimo 21',initial.max_runs??35);max.type='number';max.min='21';max.max='63';max.required=true;fields.max_runs=max;form.append(l,el('p','21 carte richiedono almeno 21 chiamate; domande e revisioni consumano lo stesso limite. Token, costo euro e quota residua: ignoti prima dell’avvio. Nessun reinvio automatico di esiti incerti.','muted'));
  const sec=choices(form,[['secretary','Includi segretaria come verbalizzante · senza voto']],initial.secretary?['secretary']:[])[0];
  let impacted=[];
  if(previous){field('reason','Motivo del cambio requisito','');form.append(el('p','Ruoli coinvolti: seleziona esplicitamente quelli da ricalcolare. Se il cambiamento è trasversale, includi tutti.'));impacted=choices(form,councilRoles.map(r=>[r,name(r)]));}
  const read=()=>({objective:fields.objective.value,scope:fields.scope.value,sources:fields.sources.value.split('\n').map(x=>x.trim()).filter(Boolean),options:fields.options.value.split('\n').map(x=>x.trim()).filter(Boolean).map((label,i)=>({id:initial.options?.[i]?.id||`option-${i+1}`,label})),weights:Object.fromEntries(councilRoles.map(r=>[r,Number(fields[r].value)])),weight_reason:fields.weight_reason.value,secretary:sec.checked,max_runs:Number(max.value)});
  form.oninput=()=>{if(!previous)localStorage.setItem('studio-council-draft',JSON.stringify(read()));};
  const submit=el('button',previous?'Salva nuova revisione':'Avvia consiglio reale');submit.disabled=!state.capabilities?.council;form.append(submit);
  let requestId=crypto.randomUUID();
  form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{const brief=read();if(previous){const snapshot=await api('/api/councils/'+encodeURIComponent(previous.id)+'/revise','POST',{brief,expected_revision:previous.revision_id,request_id:requestId,reason:fields.reason.value,impacted_roles:impacted.filter(i=>i.checked).map(i=>i.value)});renderCouncil(snapshot);}else await startCouncil({request_id:requestId,conversation_id:'product-room',brief});}catch(e){status(e.message+' I campi restano disponibili.');}finally{submit.disabled=!state.capabilities?.council;}};
  d.append(form);
}
async function startCouncil(payload) {
  localStorage.setItem('studio-council-pending',JSON.stringify(payload));
  const snapshot=await api('/api/councils','POST',payload);
  localStorage.removeItem('studio-council-pending');localStorage.removeItem('studio-council-draft');renderCouncil(snapshot);
}
async function openCouncil(id) { const snapshot=await api('/api/councils/'+encodeURIComponent(id));if(!$('dialog').open)showDialog('Consiglio Product Room');renderCouncil(snapshot); }
function renderCouncil(s) {
  councilSnapshot=s;localStorage.setItem('studio-last-council',s.id);
  const d=$('dialog-body');d.dataset.council=s.id;d.replaceChildren(el('h2','Consiglio Product Room'),el('h3',s.brief.objective));
  d.append(el('p',`Stato server: ${s.state} · round ${s.round} · revisione ${s.revision_id}`,'council-state'),el('p',`Carte attese: ${s.expected} · completate: ${s.completed} · fallite: ${s.failed} · stale: ${s.stale}`,'request-counts'),el('p',`Chiamate: ${s.attempts}/${s.max_runs} · costo euro: ${s.cost_eur??'ignoto'} · quota residua: ${s.quota_remaining??'ignota'}`,'muted'));
  const controls=el('div',undefined,'council-actions');controls.append(button('Elenco consigli',councilList),button('Aggiorna consiglio',()=>openCouncil(s.id)));
  if(!['needs_reconciliation','stop_requested','running','archived_unknown'].includes(s.state))controls.append(button('Cambia requisiti',()=>councilForm(s)));
  if(['running','waiting_for_input','stop_requested'].includes(s.state))controls.append(button('Ferma consiglio',async()=>renderCouncil(await api('/api/councils/'+encodeURIComponent(s.id)+'/cancel','POST',{}))));d.append(controls);
  if(s.brief.secretary)d.append(button('Crea verbale segretaria',async()=>showSecretaryDocument(await api('/api/councils/'+s.id+'/minutes','POST',{request_id:crypto.randomUUID()}))));
  d.append(button('Verbali salvati',()=>minutesList(s.id)),button('Incarichi di questo consiglio',()=>taskList(s.conversation_id)));
  if(s.state==='archived_unknown')d.append(el('p','Storico archiviato su decisione owner: esito remoto ignoto. Questo consiglio non verrà ripreso.','run-error'));
  if(s.state==='needs_reconciliation'||s.stop_state==='needs_reconciliation')d.append(el('p','Esito incerto. Stop remoto non verificato; nessun replay dei contributi.','run-error'));
  else if(s.state==='stop_requested'||s.stop_state==='requested')d.append(el('p','Arresto richiesto. Attendi il risultato server; lo stop remoto non è confermato.','run-error'));
  else if(s.state==='stopped')d.append(el('p','Consiglio fermato: '+(s.stop_state||'stato server salvato')+'.'));
  if(s.state==='context_changed'||s.stale)d.append(el('p','Contesto o requisiti cambiati: le carte stale e gli artefatti dipendenti non costituiscono un risultato valido.','run-error'));
  councilData('Brief e limiti condivisi',s.brief,d);
  for(const q of s.questions||[]) {
    const box=el('section',undefined,'council-question');box.dataset.question=q.id;box.append(el('h3','Domanda owner · '+name(q.role)),el('p',`Round ${q.round} · revisione ${q.revision_id} · ${q.state} · ambito: ${q.scope}`),el('p',q.text));
    if(q.answer)box.append(el('p','Risposta owner: '+(typeof q.answer==='string'?q.answer:JSON.stringify(q.answer))));
    else if(s.state==='waiting_for_input'&&q.revision_id===s.revision_id&&['pending','open','waiting_for_input'].includes(q.state)) {
      const form=el('form'),[label,answer]=input('Risposta owner','','textarea');answer.required=true;answer.maxLength=8000;const key='studio-council-answer-'+q.id;answer.value=localStorage.getItem(key)||'';answer.oninput=()=>localStorage.setItem(key,answer.value);const send=el('button','Invia risposta e riprendi');form.append(label,send);let requestId=crypto.randomUUID();form.onsubmit=async e=>{e.preventDefault();send.disabled=true;try{const snapshot=await api('/api/councils/'+encodeURIComponent(s.id)+'/answer','POST',{question_id:q.id,revision_id:q.revision_id,answer:answer.value,request_id:requestId});localStorage.removeItem(key);renderCouncil(snapshot);}catch(e){status(e.message+' La risposta è conservata.');send.disabled=false;}};box.append(form);
    }d.append(box);
  }
  for(let round=1;round<=3;round++) {
    const section=el('section',undefined,'council-round');section.append(el('h3',`Round ${round} · ${['Discovery','Challenge','Readiness'][round-1]}`));
    for(const card of (s.cards||[]).filter(c=>c.round===round)){const detail=el('details',undefined,'council-card');detail.dataset.card=card.id;detail.dataset.state=card.state;detail.append(el('summary',`${name(card.role)} · ${card.state} · revisione ${card.revision_id}`));if(card.invalidation_reason)detail.append(el('p','Motivo invalidazione: '+card.invalidation_reason,'run-error'));if(card.error)detail.append(el('p',typeof card.error==='string'?card.error:JSON.stringify(card.error),'run-error'));detail.append(el('pre',JSON.stringify(card.body,null,2)));section.append(detail);}d.append(section);
  }
  for(const[key,title]of [['cruxes','Cruxes e dissensi'],['candidate','Candidato e risoluzione'],['report','Report'],['handoff','Handoff'],['revisions','Revision trail']])if(s[key]!=null)councilData(title,s[key],d);
  d.append(el('p',s.completion_marker?'Marker di completamento server presente.':'Nessun marker di completamento server.','muted'));
}
setInterval(async()=>{
  const d=$('dialog-body'),id=d.dataset.council;
  if(councilTimerBusy||!id||!$('dialog').open||document.hidden||d.querySelector('form')||!['running','stop_requested'].includes(councilSnapshot?.state))return;
  councilTimerBusy=true;try{const s=await api('/api/councils/'+encodeURIComponent(id));if(d.dataset.council===id&&$('dialog').open&&JSON.stringify(s)!==JSON.stringify(councilSnapshot)){const scroll=$('dialog').scrollTop,focus=d.contains(document.activeElement)?document.activeElement.textContent:null,expanded=[...d.querySelectorAll('details[open]')].map(x=>x.dataset.card||x.querySelector('summary').textContent);renderCouncil(s);for(const detail of d.querySelectorAll('details'))detail.open=expanded.includes(detail.dataset.card||detail.querySelector('summary').textContent);if(focus)[...d.querySelectorAll('button,summary')].find(x=>x.textContent===focus)?.focus({preventScroll:true});$('dialog').scrollTop=scroll;}}catch(e){status('Stato consiglio non aggiornato: '+e.message);}finally{councilTimerBusy=false;}
},2500);

// Explicit excerpts never become chat messages or grant private DM history.
async function shareForm(message) {
  const selected=window.getSelection()?.toString()||'';
  const projects=await api('/api/projects'),d=showDialog('Condividi estratto DM');
  const form=el('form'),[label,excerpt]=input('Estratto esatto da condividere',message.text.includes(selected)?selected:'','textarea');
  excerpt.required=true;excerpt.maxLength=8000;excerpt.rows=5;
  const original=el('details');original.append(el('summary','Messaggio sorgente · '+message.id),el('p',message.text));
  form.append(el('p','Seleziona o copia solo il testo da condividere. La conferma condividerà l’estratto, senza aprire la storia del DM.'),original,label);
  const [destLabel,destination]=input('Destinazione','','select'),destinations=[];
  for(const c of state.conversations.filter(c=>c.kind==='group'&&!c.id.startsWith('council-')))destinations.push({kind:'group',id:c.id,name:'Gruppo · '+c.name});
  for(const p of projects.projects)destinations.push({kind:'project',id:p.id,name:'Progetto · '+p.name});
  for(const [i,dest] of destinations.entries()){const option=el('option',dest.name);option.value=String(i);destination.append(option);}
  const submit=el('button','Mostra anteprima');submit.disabled=!destinations.length;form.append(destLabel,submit);
  let requestId=crypto.randomUUID(),lastPayload=null;
  form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{
    const dest=destinations[Number(destination.value)],payload={source_message_id:message.id,excerpt:excerpt.value,destination_kind:dest.kind,destination_id:dest.id};
    const canonical=JSON.stringify(payload);if(lastPayload!==null&&lastPayload!==canonical)requestId=crypto.randomUUID();lastPayload=canonical;
    const preview=await api('/api/shares/preview','POST',{...payload,request_id:requestId});renderSharePreview(preview,message);
  }catch(e){status(e.message);}finally{submit.disabled=false;}};
  d.append(form);
}
function renderSharePreview(s,message) {
  const d=$('dialog-body');d.replaceChildren(el('h2','Anteprima condivisione'));
  const content=el('pre',s.excerpt);content.id='share-preview-excerpt';
  d.append(content,el('p','Fonte: '+s.source.conversation_name+' · '+name(s.source.author)+' · '+s.source.mode+' · messaggio '+s.source.message_id),el('p','Destinazione: '+s.destination.name));
  const audience=el('ul');audience.id='share-preview-audience';for(const a of s.audience)audience.append(el('li',a.name+' · '+a.members.map(name).join(', ')));d.append(audience,el('p','Solo queste conversazioni potranno usare l’estratto nelle risposte successive. Nuovi membri di progetto richiedono una nuova condivisione. Nessuna risposta viene avviata.'));
  const confirm=button('Conferma condivisione',async()=>{confirm.disabled=true;try{await api('/api/shares/'+encodeURIComponent(s.id)+'/confirm','POST',{confirm:true});$('dialog').close();await open(current);status('Estratto condiviso. La cronologia privata resta separata.');}catch(e){status(e.message);confirm.disabled=false;}});
  d.append(confirm,button('Modifica estratto',()=>shareForm(message)),button('Annulla condivisione',async()=>{await api('/api/shares/'+encodeURIComponent(s.id)+'/revoke','POST',{});$('dialog').close();status('Condivisione annullata.');}));
}
async function sharesList() {
  const result=await api('/api/shares'),d=showDialog('Estratti condivisi');
  d.append(el('p','La revoca esclude l’estratto dai nuovi contesti. Risposte già prodotte, prompt storici e backup possono conservarlo.'));
  if(!result.shares.length)d.append(el('p','Nessun estratto salvato.'));
  for(const s of result.shares){const section=el('section');section.dataset.share=s.id;section.append(el('h3',s.destination.name+' · '+s.state),el('p',s.excerpt),el('p','Fonte: '+s.source.conversation_name+' · '+s.source.message_id,'muted'));if(s.state!=='revoked')section.append(button(s.state==='preview'?'Elimina anteprima':'Revoca estratto',async()=>{await api('/api/shares/'+encodeURIComponent(s.id)+'/revoke','POST',{});await sharesList();}));d.append(section);}
}
$('shares').onclick=()=>sharesList().catch(e=>status(e.message));

// Memories stay scoped to the source conversation; saving never launches a reply.
const memoryRetention='Correzione ed eliminazione escludono dai nuovi prompt il tratto di storia dalla fonte alla modifica e le risposte derivate. Lo storico resta consultabile; vecchie revisioni, prompt e backup possono conservare il testo. I riepiloghi diventano obsoleti e vanno rigenerati esplicitamente.';
async function memoryList() {
  const cid=current,r=await api('/api/memories?conversation_id='+encodeURIComponent(cid)),d=showDialog('Memorie della conversazione');
  d.append(el('p','Ambito: '+state.conversations.find(c=>c.id===cid).name+'. Nessun accesso da altri DM, gruppi o segretaria.'),el('p',memoryRetention,'muted'));
  if(!r.memories.length)d.append(el('p','Nessuna memoria. Usa Proponi memoria da un messaggio.'));
  for(const m of r.memories){const box=el('section');box.dataset.memory=m.id;box.append(el('h3',`v${m.version} · ${m.state}`),el('p',m.text||'Memoria eliminata'),el('p',`Fonte: ${m.source.id} · ${m.source.mode} · ${m.source.created_at}`,'muted'));
    if(m.state!=='deleted'){
      if(m.state==='draft')box.append(button('Conferma memoria',async()=>{await api('/api/memories/'+m.id+'/confirm','POST',{expected_version:m.version,confirm:true});await memoryList();}));
      box.append(button('Correggi memoria',()=>memoryForm(null,m)),button('Elimina memoria',()=>{box.replaceChildren(el('p','Eliminare questa memoria dai contesti futuri? '+memoryRetention),button('Conferma eliminazione',async()=>{await api('/api/memories/'+m.id+'/delete','POST',{expected_version:m.version});await memoryList();}),button('Annulla eliminazione',()=>memoryList()));}));
    }
    const history=el('details');history.append(el('summary','Versioni e provenienza'),el('pre',JSON.stringify(m.revisions,null,2)));box.append(history);d.append(box);
  }
}
function memoryForm(message,previous=null){
  const cid=current,d=showDialog(previous?'Correggi memoria':'Proponi memoria'),form=el('form'),[label,text]=input('Testo della memoria',previous?.text||message.text,'textarea');text.required=true;text.maxLength=8000;text.rows=5;
  d.append(el('p','Ambito: '+state.conversations.find(c=>c.id===cid).name+' · fonte: '+(previous?.source.id||message.id)),el('p','Il salvataggio crea una proposta. Conferma separatamente il testo esatto.'),el('p',memoryRetention,'muted'));
  const submit=el('button','Salva proposta');form.append(label,submit);let requestId=crypto.randomUUID();
  form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{await api('/api/memories'+(previous?'/'+previous.id+'/correct':''),'POST',previous?{expected_version:previous.version,text:text.value}:{request_id:requestId,conversation_id:cid,source_message_id:message.id,text:text.value});await memoryList();}catch(e){status(e.message);}finally{submit.disabled=false;}};d.append(form);
}
$('memories').onclick=()=>memoryList().catch(e=>status(e.message));

async function summaryList(){
  const cid=current,r=await api('/api/conversations/'+encodeURIComponent(cid)+'/summaries'),d=showDialog('Riepiloghi della conversazione');
  d.append(el('p','Estratti parziali: massimo 12 messaggi precedenti, primi 240 caratteri ciascuno. Gli ultimi 8 restano interi. Nessuna sintesi semantica o decisione confermata. Fonti escluse e omissioni dichiarate; il limite di contesto resta attivo. Vecchie copie e backup possono conservare dati superati.'),button('Rigenera riepilogo',async()=>{await api('/api/conversations/'+encodeURIComponent(cid)+'/summaries','POST',{request_id:crypto.randomUUID()});await summaryList();}));
  if(!r.summaries.length)d.append(el('p','Nessun riepilogo. La cronologia resta intera nel contesto finché rientra nel limite.'));
  for(const s of [...r.summaries].reverse()){const section=el('section');section.append(el('h3',`v${s.version} · ${s.state}${s.current?' · corrente':' · storico'}`),el('p',`Coperti: ${s.covered_message_ids.length} · omessi: ${s.omitted_message_ids.length} · esclusi: ${s.excluded_history.message_ids.length} · recenti interi: ${s.retained_message_ids.length}`));for(const e of s.excerpts)section.append(el('p',`${e.text}${e.partial?' […] estratto parziale':''}`),el('p','Fonte: '+e.message_id+' · '+e.mode,'muted'));const refs=el('details');refs.append(el('summary','Copertura e omissioni'),el('pre',JSON.stringify(s,null,2)));section.append(refs);d.append(section);}
}
$('summaries').onclick=()=>summaryList().catch(e=>status(e.message));

async function secretaryMenu(){
 const d=showDialog('Segretaria · richieste reali');
 d.append(el('p','Scan: riprendi dal delta. Wrap: chiudi il filo e le pendenze. Review: quadro e dipendenze. Usa solo DM segretaria e fonti esplicitamente autorizzate; nessun git scan, decisione confermata o incarico automatico.'),el('p','Ogni richiesta avvia una risposta reale Codex. Costo e quota residua ignoti; esiti incerti non vengono ripetuti.','muted'));
 d.append(button('Prepara Product Room dalle fonti condivise',preparationList));
 const pending=JSON.parse(localStorage.getItem('studio-secretary-pending')||'null');
 if(pending)d.append(button('Recupera richiesta segretaria',()=>requestSecretary(pending)));
 else for(const mode of ['scan','wrap','review']){const b=button('Richiedi '+mode,()=>requestSecretary({mode,request_id:crypto.randomUUID()}));b.disabled=!state.capabilities?.real_dm;d.append(b);}
}
async function requestSecretary(p){
 localStorage.setItem('studio-secretary-pending',JSON.stringify(p));
 const r=await api('/api/secretary/'+p.mode,'POST',{request_id:p.request_id});
 localStorage.removeItem('studio-secretary-pending');$('dialog').close();await open('dm-secretary');mergeRequest(view('dm-secretary'),r);render();status(outcomeNotice(r),r.request_id);
}
$('secretary').onclick=()=>secretaryMenu().catch(e=>status(e.message));

const inboxStates={proposed:'Proposta · da confermare',confirmed:'Confermata · aperta',completed:'Completata · dichiarata dall’owner'};
async function openSource(mid){
 const m=await api('/api/messages/'+encodeURIComponent(mid));
 if($('dialog').open)$('dialog').close();
 await open(m.conversation_id);mergeRequest(view(m.conversation_id),await api('/api/requests/'+encodeURIComponent(m.request_id)));render();
 const article=[...$('messages').children].find(e=>e.dataset.message===mid);
 if(article){article.tabIndex=-1;article.focus();article.scrollIntoView({block:'center'});}
}
async function recapSources(message){
 const r=await api('/api/messages/'+encodeURIComponent(message.id)+'/sources'),d=showDialog('Fonti autorizzate del recap');
 d.append(el('p','Solo fonti ancora autorizzate. Il recap storico può conservare versioni precedenti.'));
 if(!r.sources.length)d.append(el('p','Nessuna fonte disponibile per questo messaggio.'));
 for(const s of r.sources){const box=el('section');box.append(el('h3',s.source_id));
  if(s.unavailable)box.append(el('p','Fonte revocata, modificata o esclusa dai contesti futuri.'));
  else {box.append(el('p',s.kind),el('p',s.text));if(s.kind==='message')box.append(button('Apri messaggio fonte',()=>openSource(s.source_id)));}
  d.append(box);
 }
}
function inboxForm(message){
 const d=showDialog('Aggiungi a Inbox'),form=el('form'),rid=crypto.randomUUID();
 d.append(el('p','Fonte: '+message.id+' · '+(message.author?'Risposta AI · '+message.mode:'Dichiarazione owner')),el('p','Salva una proposta, poi confermala separatamente da Home. Nessun incarico o memoria automatici.'));
 const [tl,text]=input('Testo della proposta',message.text,'textarea');text.required=true;text.maxLength=8000;text.rows=4;
 const [kl,kind]=input('Tipo','decision','select');kind.replaceChildren();for(const [id,label] of [['decision','Decisione'],['pending','Pendenza']]){const o=el('option',label);o.value=id;kind.append(o);}
 const [dl,due]=input('Data esplicita ISO con offset (facoltativa)');due.placeholder='2026-10-20T15:00:00+02:00';
 const [zl,zone]=input('Fuso IANA (solo con data)');zone.placeholder='Europe/Madrid';
 form.append(tl,kl,dl,zl,el('p','Lascia vuoti data e fuso se non forniti. Nessuna scadenza viene dedotta.','muted'));
 const submit=el('button','Salva proposta');form.append(submit);d.append(form);
 form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{await api('/api/inbox','POST',{request_id:rid,source_message_id:message.id,text:text.value,kind:kind.value,due_at:due.value||null,timezone:zone.value||null});await inboxHome();}catch(e){status(e.message);}finally{submit.disabled=false;}};
}
async function inboxHome(){
 const r=await api('/api/inbox'),d=showDialog('Home · Inbox e decisioni');
 d.append(el('p','Registro personale salvato esplicitamente. Conferma e completamento sono dichiarazioni dell’owner; non attestano esecuzioni. Nessuna notifica push.'));
 const [fl,filter]=input('Filtra stato','','select');filter.replaceChildren();for(const [id,label] of [['','Tutti gli stati'],...Object.entries(inboxStates)]){const o=el('option',label);o.value=id;filter.append(o);}d.append(fl);
 const list=el('div');d.append(list);
 const renderItems=()=>{list.replaceChildren();const items=r.items.filter(i=>!filter.value||i.state===filter.value);
  if(!items.length)list.append(el('p','Nessuna voce. Da un messaggio scegli Aggiungi a Inbox.'));
  for(const i of items){const box=el('section',undefined,'inbox-card');box.dataset.inbox=i.id;box.append(el('h3',(i.kind==='decision'?'Decisione':'Pendenza')+' · '+inboxStates[i.state]),el('p',i.text));
   box.append(el('p',i.due_at?'Data esplicita: '+new Intl.DateTimeFormat('it',{dateStyle:'medium',timeStyle:'short',timeZone:i.timezone}).format(new Date(i.due_at))+' · '+i.timezone:'Nessuna data fornita','muted'));
   box.append(el('p','Fonte: '+i.source.id+' · '+(i.source.author?'AI · '+i.source.mode:'Owner'),'muted'),button('Apri fonte',()=>openSource(i.source.id)));
   if(i.source.author==='secretary')box.append(button('Fonti del recap',()=>recapSources(i.source)));
   if(i.state!=='completed'){const next=i.state==='proposed'?'confirmed':'completed';box.append(button(i.state==='proposed'?'Conferma voce':'Segna completata',async()=>{await api('/api/inbox/'+i.id+'/state','POST',{expected_version:i.version,state:next,confirm:true});await inboxHome();}));}
   list.append(box);
  }
 };filter.onchange=renderItems;renderItems();
}
$('home').onclick=()=>inboxHome().catch(e=>status(e.message));

async function preparationList(){
 const r=await api('/api/secretary/preparations'),d=showDialog('Preparazione Product Room');
 d.append(el('p','Preparazione estrattiva locale, senza chiamata AI. Seleziona soltanto fonti già condivise con la segretaria.'));
 const form=el('form'),[ol,objective]=input('Obiettivo della preparazione','','textarea');objective.required=true;objective.maxLength=8000;form.append(ol);
 const checks=choices(form,r.sources.map(s=>[s.id,s.kind+' · '+s.id+' · '+s.text]));
 if(!r.sources.length)form.append(el('p','Nessuna fonte condivisa. Puoi preparare solo l’obiettivo; le fonti mancanti saranno dichiarate.'));
 const submit=el('button','Salva preparazione locale'),rid=crypto.randomUUID();form.append(submit);d.append(form);
 form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{showSecretaryDocument(await api('/api/secretary/preparations','POST',{request_id:rid,objective:objective.value,source_ids:checks.filter(i=>i.checked).map(i=>i.value)}));}catch(e){status(e.message);}finally{submit.disabled=false;}};
 for(const p of r.preparations)d.append(button(p.document.objective+' · '+p.state,()=>showSecretaryDocument(p)));
}
function showSecretaryDocument(snapshot){
 const p=snapshot.document,d=showDialog(snapshot.kind==='minutes'?'Verbale segretaria':'Preparazione salvata');
 d.append(el('p','Stato: '+snapshot.state+' · '+snapshot.created_at),el('p',p.summary||p.objective),el('p','Solo pianificazione. Nessun incarico operativo creato.'));
 for(const limit of p.limits)d.append(el('p',limit,'muted'));
 if(snapshot.state==='stale')d.append(el('p','Snapshot superato: consultazione storica, nessun trasferimento come contesto corrente.','run-error'));
 if(snapshot.kind==='preparation'){
  for(const s of p.sources)d.append(el('h3',s.id),el('p',s.text));
  if(snapshot.state==='active')d.append(button('Condividi con sette votanti e prepara form',async()=>{
   const fresh=(await api('/api/secretary/preparations')).preparations.find(x=>x.id===snapshot.id);
   if(!fresh||fresh.state!=='active')throw new Error('Fonti modificate o revocate: prepara di nuovo.');
   councilForm(null,{objective:p.objective,sources:p.council_sources,secretary:true});
  }));
 }else{
  d.append(el('p','Verdetto: '+(p.verdict||'non disponibile')+' · stato: '+p.council_state,'council-state'));
  for(const[key,title]of [['blockers','Blocker finali'],['dissents','Riserve e dissensi integrali'],['cruxes','Cruxes'],['questions','Domande owner'],['evidence','Carte e riferimenti integrali']])councilData(title,p[key],d);
  if(snapshot.state==='active')d.append(button('Prepara incarico Markdown',()=>taskForm(snapshot)));
  d.append(button('Apri consiglio fonte',()=>openCouncil(p.council_id)));
 }
}
async function minutesList(cid){
 const r=await api('/api/councils/'+cid+'/minutes'),d=showDialog('Verbali salvati');
 if(!r.minutes.length)d.append(el('p','Nessun verbale salvato. Per crearne uno includi esplicitamente la segretaria nel brief.'));
 for(const s of r.minutes)d.append(button(s.document.council_state+' · '+(s.document.verdict||'incompleto')+' · '+s.state,()=>showSecretaryDocument(s)));
}

async function taskForm(minutes){
 const d=showDialog('Incarico · Pacchetto Product Room'),form=el('form');
 d.append(el('p','Segretaria · esporta brief, verbale, blocker, dissensi e fonti in un file Markdown interno. Nessun invio esterno.'));
 const [ol,objective]=input('Obiettivo dell’incarico','Esportare il pacchetto Product Room selezionato.','textarea');objective.required=true;objective.maxLength=8000;
 const submit=el('button','Mostra azione e fonti');form.append(ol,submit);d.append(form);
 form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{
  const preview=await api('/api/tasks/preview','POST',{action:'export_product_room_markdown',action_version:1,owner:'secretary',objective:objective.value,council_id:minutes.document.council_id,minutes_id:minutes.id});
  const box=showDialog('Assegna esportazione interna');
  box.append(el('p','Responsabile: Segretaria'),el('p',preview.specification.objective),el('p',preview.output),el('p','Fonti: consiglio '+preview.specification.council_id+' · verbale '+preview.specification.minutes_id));
  for(const a of preview.specification.acceptance)box.append(el('p',a));
  const pending={request_id:crypto.randomUUID(),specification:preview.specification,action_hash:preview.action_hash};
  box.append(button('Assegna e autorizza esportazione',()=>assignTask({...pending,authorize:true})),button('Salva in attesa di autorizzazione',()=>assignTask({...pending,authorize:false})));
 }catch(e){status(e.message);}finally{submit.disabled=false;}};
}
async function assignTask(payload){
 localStorage.setItem('studio-task-pending',JSON.stringify(payload));
 const result=await api('/api/tasks','POST',payload);
 localStorage.removeItem('studio-task-pending');showTask(result);
}
async function taskList(cid=null){
 const r=await api('/api/tasks'+(cid?'?conversation_id='+encodeURIComponent(cid):'')),d=showDialog('Incarichi e risultati');
 d.append(el('p','Incarichi assegnati esplicitamente, distinti dalla chat. Il primo strumento produce soltanto un Markdown interno.'));
 const pending=JSON.parse(localStorage.getItem('studio-task-pending')||'null');
 if(pending)d.append(el('p','Assegnazione non confermata: recupera lo stesso incarico senza crearne un altro.'),button('Recupera assegnazione',()=>assignTask(pending)));
 if(!r.tasks.length)d.append(el('p','Nessun incarico. Dal verbale corrente scegli Prepara incarico Markdown.'));
 for(const t of r.tasks)d.append(button(t.specification.objective+' · '+t.run.state,()=>showTask(t)));
}
function showTask(t){
 const d=showDialog('Incarico e risultato');d.dataset.task=t.id;
 d.append(el('h3',t.specification.objective),el('p','Responsabile: Segretaria · ID: '+t.id),el('p','Stato: '+t.run.state,'task-state'),el('p','Autorizzazione: '+t.approval.decision));
 d.append(button('Aggiorna incarico',async()=>showTask(await api('/api/tasks/'+t.id))),button('Apri conversazione fonte',async()=>{$('dialog').close();state=await api('/api/bootstrap');await open(t.conversation_id);}));
 if(t.run.error)d.append(el('p','Motivo: '+t.run.error,'run-error'));
 if(t.run.state==='waiting_for_approval')for(const[decision,label]of [['approve','Autorizza questa esportazione'],['deny','Rifiuta autorizzazione']])d.append(button(label,async()=>showTask(await api('/api/tasks/'+t.id+'/approval','POST',{action_hash:t.action_hash,decision}))));
 if(['waiting_for_approval','queued','running'].includes(t.run.state))d.append(button('Ferma incarico',async()=>showTask(await api('/api/tasks/'+t.id+'/cancel','POST',{}))));
 if(t.run.state==='cancel_requested')d.append(el('p','Interruzione richiesta. Attendi conferma dell’esecutore locale.'));
 if(t.run.state==='needs_reconciliation')d.append(el('p','Esito incerto: nessun reinvio. La verifica cerca una ricevuta valida, senza rieseguire.'),button('Verifica ricevuta senza rieseguire',async()=>showTask(await api('/api/tasks/'+t.id+'/reconcile','POST',{}))));
 if(t.run.state==='completed'&&t.artifact){const link=el('a','Scarica pacchetto Markdown');link.href='/api/tasks/'+encodeURIComponent(t.id)+'/artifact';link.download=t.artifact.filename;d.append(link,el('p','SHA256: '+t.artifact.sha256,'muted artifact-hash'));}
 councilData('Azione, ambito, criteri e cronologia',{specification:t.specification,action_hash:t.action_hash,events:t.events},d);
}
$('tasks').onclick=()=>taskList().catch(e=>status(e.message));
