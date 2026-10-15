/* Local interaction prototype. All replies are deterministic fixtures; no network or storage. */
(() => {
  'use strict';
  const workers = window.WORKERS;
  const roles = workers.filter(w => w.id !== 'secretary');
  const $ = s => document.querySelector(s);
  const mobileViewport = window.matchMedia('(max-width: 680px)');
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const worker = id => workers.find(w => w.id === id);
  const name = id => id === 'you' ? 'Alessandro' : worker(id)?.name || id;
  const avatar = (id, size = '') => `<span class="avatar ${size}" data-role="${esc(id)}" aria-hidden="true">${esc(name(id).split(/[ /]+/).slice(0,2).map(x=>x[0]).join(''))}</span>`;
  const button = (action, label, extra = '', cls = 'btn') => `<button class="${cls}" data-action="${action}" ${extra}>${label}</button>`;
  let sequence = 20, timers = [], modalReturn, modalReturnSelector, modalData = {}, state;
  const uid = prefix => `${prefix}-${++sequence}`;
  function message(author, text, extra = {}) { return {id:uid('message'), author, text, ...extra}; }
  function initialState() {
    const conversations = [{id:'room', name:'Product Room', members:roles.map(w=>w.id), coordinator:'product', messages:[
      message('you','Decisione confermata: il primo prodotto include sette esperti e una segretaria.',{id:'decision'}),
      message('product','Prima di costruire, proviamo gli stessi tre percorsi nelle due varianti: parere privato, estratto condiviso e recupero di una decisione.'),
      message('delivery','Pendenza aperta: scegliere la variante dopo il walkthrough di Alessandro.',{id:'pending'})
    ]}];
    for (const w of workers) conversations.push({id:`dm-${w.id}`, name:w.name, members:[w.id], coordinator:w.id, messages:[message(w.id,w.intro)]});
    conversations.find(c=>c.id==='dm-tech').messages.push(message('you','Nota privata di prova: nome in codice Girasole. Non condividerlo con il gruppo.'), message('tech','Per il prototipo basta uno stato in memoria. Separiamo le cronologie dei DM dal contesto condiviso.'));
    return {variant:'A', active:'room', conversations, projects:[{id:'studio', name:'Workspace personale', revisions:[{version:1, brief:'Provare uno spazio personale con otto colleghi, DM privati e Product Room. Primo traguardo: un walkthrough delle due varianti.', reason:'Brief fixture iniziale'}], grants:['room','dm-secretary']}], council:null};
  }
  const conversation = () => state.conversations.find(c=>c.id===state.active);
  const authorizedProjects = id => state.projects.filter(p=>p.grants.includes(id));
  const latest = p => p.revisions[p.revisions.length-1];
  function toast(text) { $('#toast').textContent = text; $('#toast').classList.add('visible'); clearTimeout(toast.timer); toast.timer=setTimeout(()=>$('#toast').classList.remove('visible'),3200); }
  function saveView() { const c=conversation(); if(c) { c.draft=$('#draft')?.value ?? c.draft ?? ''; c.scroll=$('.thread')?.scrollTop ?? c.scroll ?? 0; } }
  function navigate(id, target) { modalReturn=null; modalReturnSelector=null; saveView(); state.active=id; closeNav(); render(); if(target) requestAnimationFrame(()=>{ const element=document.getElementById(target); element?.scrollIntoView({block:'center'}); element?.classList.add('highlight'); element?.focus({preventScroll:true}); }); else $('#main').focus({preventScroll:true}); }
  function closeNav() { $('#sidebar').inert=mobileViewport.matches; $('#sidebar').classList.remove('open'); $('#nav-scrim').hidden=true; $('#main').inert=false; }
  function renderSidebar() {
    $('#sidebar').innerHTML=`<div class="brand"><span class="brand-mark">s</span><span class="brand-text">Studio</span></div><p class="workspace-name">IL TUO SPAZIO DI LAVORO</p>
      ${button('navigate','◉ &nbsp; La tua giornata','data-id="home"',`nav-button ${state.active==='home'?'active':''}`)}
      <div class="section-label">CONVERSAZIONI ${button('group','+','aria-label="Crea gruppo"','')}</div>
      ${state.conversations.filter(c=>!c.id.startsWith('dm-')).map(c=>button('navigate',`<span>#</span> ${esc(c.name)}`,`data-id="${c.id}"`,`nav-button ${state.active===c.id?'active':''}`)).join('')}
      <div class="section-label">I TUOI COLLEGHI <span>08</span></div>
      ${workers.map(w=>button('navigate',`${avatar(w.id)} ${esc(w.name)} <span class="ai-dot">AI</span>`,`data-id="dm-${w.id}"`,`nav-button ${state.active===`dm-${w.id}`?'active':''}`)).join('')}
      <div class="sidebar-footer">${button('projects','▤ &nbsp; Progetti e accessi','','nav-button')}${button('help','? &nbsp; Guida e stati','','nav-button')}<div class="owner"><span class="owner-avatar">AN</span><div><strong>Alessandro</strong><small>Solo fixture · in memoria</small></div></div><p class="sidebar-note">Ricaricando si riparte da zero.</p></div>`;
    document.querySelectorAll('[data-action="variant"]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===state.variant)));
  }
  function header(title, subtitle, actions='') { return `<header class="conversation-header"><div class="title-row">${button('menu','☰','aria-label="Apri navigazione"','icon-btn mobile-menu')}<div><h1>${esc(title)}</h1><p class="subtitle">${esc(subtitle)}</p></div></div><div class="header-actions">${actions}${button('context','◧','aria-label="Apri contesto"','icon-btn mobile-context')}</div></header>`; }
  function contextHTML(id) {
    const c=state.conversations.find(x=>x.id===id);
    if(!c) return `<div class="panel-heading">Fonti della giornata</div><p class="privacy-note">Recap simulato da Product Room. Nessun accesso automatico ai DM privati.</p>${button('source','Apri decisione','data-conversation="room" data-message="decision"')}${button('projects','Gestisci progetti')}`;
    return `<div class="panel-heading">Contesto visibile ${button('projects','+','aria-label="Gestisci contesto progetto"','quiet')}</div>
      ${authorizedProjects(id).map(p=>`<div class="project-card"><div class="project-tag">PROGETTO <span>BRIEF v${latest(p).version}</span></div><h3>${esc(p.name)}</h3><p>${esc(latest(p).brief)}</p>${button('project','Modifica brief / accessi',`data-id="${p.id}"`,'quiet')}</div>`).join('') || '<p class="empty-note">Nessun brief autorizzato qui.</p>'}
      <div class="context-label">${c.members.length===1?'DESTINATARIO':'MEMBRI · '+c.members.length}</div>${c.members.map(id=>`<button class="team-person" data-action="profile" data-id="${id}">${avatar(id,'small')}<span><strong>${esc(name(id))}</strong><small>${id===c.coordinator?'Coordinatore':'Membro'}</small></span></button>`).join('')}
      <div class="context-label">FONTI CONDIVISE QUI</div>${c.messages.filter(m=>m.source).map(m=>`<div class="context-source"><strong>${esc(m.source.label)}</strong><p>${esc(m.text)}</p>${button('source','Vai all’estratto',`data-conversation="${c.id}" data-message="${m.id}"`,'quiet')}</div>`).join('') || '<p class="empty-note">Nessun estratto condiviso.</p>'}<p class="privacy-note">Solo questa conversazione, i suoi estratti e i brief autorizzati. Le altre cronologie DM restano escluse.</p>`;
  }
  function homeHTML() { return header('La tua giornata','Segretaria · recap simulato')+`<section class="home"><div class="home-top"><span class="eyebrow">UN PASSO ALLA VOLTA</span><span class="home-date">Fixture · 15 ottobre</span></div><h1>Ripartiamo da qui.</h1><p class="lead">Una decisione presa. Un prossimo passo da scegliere.</p><div class="focus-card">${avatar('secretary','large')}<div><span class="sim-badge">Simulata</span><h2>Prima di costruire, proviamo Studio.</h2><p>Il team è definito. Ora serve il tuo walkthrough: conversazione privata, condivisione e recupero di una decisione.</p>${button('navigate','Apri Product Room →','data-id="room"','btn primary')}</div></div><div class="home-grid"><article class="home-card"><span class="card-icon">↳</span><div class="eyebrow">DECISIONE CONFERMATA · SIMULATA</div><h3>Sette esperti + una segretaria</h3><p>Primo perimetro concordato nella conversazione condivisa.</p>${button('source','Leggi la fonte →','data-conversation="room" data-message="decision"','text-link')}</article><article class="home-card"><span class="card-icon">◷</span><div class="eyebrow">PENDENZA · SIMULATA</div><h3>Quale ingresso ti aiuta di più?</h3><p>Owner: Alessandro. La scelta A/B attende il tuo feedback reale.</p>${button('source','Apri la pendenza →','data-conversation="room" data-message="pending"','text-link')}</article></div><div class="team-strip"><div class="team-strip-header"><h2>Con chi vuoi ragionare?</h2>${button('group','Crea un gruppo','','quiet')}</div><div class="team-grid">${workers.map(w=>`<button class="team-tile" data-action="profile" data-id="${w.id}">${avatar(w.id)}<span>${esc(w.name)}</span></button>`).join('')}</div></div><p class="privacy-note">Fonti autorizzate: messaggi “decisione” e “pendenza” di Product Room. Questo recap non legge i tuoi DM.</p></section>`; }
  function messageHTML(m,c) { return `<article class="message" id="${m.id}" tabindex="-1">${avatar(m.author)}<div class="message-main"><div class="message-meta"><span class="author">${esc(name(m.author))}</span>${m.author!=='you'?'<span class="sim-badge">Simulata</span>':''}${m.partial?'<span class="status-pill">Parziale · non finale</span>':''}</div>${m.replyTo?`<button class="reply-reference" data-action="source" data-conversation="${c.id}" data-message="${m.replyTo}">In risposta a: ${esc(c.messages.find(x=>x.id===m.replyTo)?.text.slice(0,90))}</button>`:''}<p class="message-text">${esc(m.text)}</p>${m.source?`<span class="source-chip">Estratto da ${esc(m.source.label)} · copia esplicita</span>`:''}${m.manifest?`<details class="manifest"><summary>Contesto usato</summary><p>${esc(m.manifest)}</p></details>`:''}<div class="message-actions">${button('reply','Rispondi',`data-id="${m.id}"`,'')}${c.id.startsWith('dm-')?button('share','Condividi estratto…',`data-id="${m.id}"`,''):''}</div></div></article>`; }
  function statusHTML(c) { if(!c.run) return ''; const r=c.run; const labels={waiting:'Attesa · risposta simulata in preparazione',error:'Errore simulato · destinatari mancanti da riprovare',partial:'Risposta interrotta · contenuto parziale',stopped:'Fermata · recuperabile'}; return `<div class="inline-status ${r.status==='error'?'error':''}" role="status"><span>${labels[r.status]}</span>${r.status==='waiting'?button('stop','Interrompi','',''):button('retry','Riprendi / riprova','','')}</div>`; }
  function chatHTML(c) {
    const isDM=c.id.startsWith('dm-');
    return header(c.name,isDM?'DM privato · nessuna condivisione automatica':`${c.members.length} colleghi · coordina ${name(c.coordinator)}`,isDM?button('profile','Profilo',`data-id="${c.members[0]}"`):c.id==='room'?button('council','Consiglio','','btn secondary'):button('group-info','Membri'))+
      `<div class="thread"><section class="intro"><div class="eyebrow">${isDM?'UNO SPAZIO PER RAGIONARE':'IL TEAM, QUANDO SERVE'}</div><h2>${isDM?'Un confronto, solo vostro.':'Le idee diventano un prossimo passo.'}</h2><p>${isDM?esc(worker(c.members[0]).mission):'Parla con tutto il gruppo: se non scegli qualcuno risponde il coordinatore. Puoi anche chiedere un contributo a tutti o avviare un consiglio completo. Ogni contributo qui è una simulazione.'}</p>${!isDM?`<div class="intro-bottom"><div class="avatar-stack">${c.members.map(id=>avatar(id,'small')).join('')}</div><span class="caption">Un ruolo distinto per ogni prospettiva</span></div>`:''}</section>${c.id==='room'?councilHTML():''}<div class="day-divider">Conversazione di prova</div>${c.messages.map(m=>messageHTML(m,c)).join('')}</div>
      <div class="composer-wrap">${statusHTML(c)}${c.replyTo?`<div class="replying">Rispondi a ${esc(c.messages.find(m=>m.id===c.replyTo)?.text.slice(0,70))}${button('clear-reply','×','aria-label="Annulla risposta"','')}</div>`:''}<form id="message-form" class="composer"><div class="composer-top">${isDM?`<span>A: ${esc(c.name)}</span>`:button('recipients',`A: ${esc(c.recipients?.length ? (c.recipients.length===c.members.length ? 'Tutti · una risposta ciascuno' : c.recipients.map(name).join(', ')) : 'Tutto il gruppo')} ▾`,'','recipient-button')}<span>Simulazione locale</span></div><textarea id="draft" aria-label="Messaggio" placeholder="Scrivi un messaggio…" rows="2">${esc(c.draft||'')}</textarea><div class="composer-footer"><div class="composer-tools"><label for="scenario">Prova</label><select id="scenario" class="scenario-select"><option value="success">Risposta normale</option><option value="error">Errore + retry</option><option value="partial">Interruzione</option><option value="wait">Attesa lunga</option></select></div><button class="send-btn" type="submit" ${c.run?'disabled':''}>Invia ↑</button></div></form><p class="composer-note">Invio: Ctrl/⌘ + Enter · massimo 4.000 caratteri · ricarica = reset</p></div>`;
  }
  function render() {
    renderSidebar(); $('#main').innerHTML=state.active==='home'?homeHTML():chatHTML(conversation()); $('#context-panel').innerHTML=contextHTML(state.active);
    const c=conversation(); if(c) { $('#scenario').value=c.scenario||'success'; requestAnimationFrame(()=>{ if($('.thread')) $('.thread').scrollTop=c.scroll||0; }); }
  }
  function refreshChat(bottom=false) {
    const active=document.activeElement;
    const restore=$('#main').contains(active);
    const focusedId=active.id;
    const action=active.dataset.action;
    const selection=active instanceof HTMLTextAreaElement ? [active.selectionStart,active.selectionEnd] : null;
    saveView();
    if(bottom && conversation()) conversation().scroll=1e8;
    render();
    if(restore) {
      const target=(focusedId && document.getElementById(focusedId)) ||
        (action && $('#main').querySelector(`[data-action="${action}"]`)) ||
        (action?.includes('council') || action==='next-round' ? $('#council') : $('#draft'));
      target?.focus({preventScroll:true});
      if(selection && target instanceof HTMLTextAreaElement) target.setSelectionRange(...selection);
    }
  }
  function showModal(title,body,actions='') {
    if(!$('#modal').open) {
      modalReturn=document.activeElement;
      modalReturnSelector=modalReturn?.dataset.action ? `[data-action="${modalReturn.dataset.action}"]${modalReturn.dataset.id ? `[data-id="${modalReturn.dataset.id}"]` : ''}` : null;
    }
    $('#modal-body').innerHTML=`<div class="modal-header"><h2 id="modal-title">${esc(title)}</h2>${button('close','×','aria-label="Chiudi finestra"','icon-btn')}</div><div class="modal-content">${body}<p class="form-error" id="form-error" role="alert"></p></div>${actions?`<div class="modal-actions">${button('close','Annulla')}${actions}</div>`:''}`;
    if(!$('#modal').open) $('#modal').showModal();
  }
  function closeModal() { $('#modal').close(); }
  $('#modal').addEventListener('close',()=>{ const target=modalReturn?.isConnected ? modalReturn : modalReturnSelector ? document.querySelector(modalReturnSelector) : null;
    if(target && !target.closest('#modal')) target.focus({preventScroll:true}); else $('#main').focus({preventScroll:true}); });
  const fail = text => { $('#form-error').textContent=text; };
  function profile(id) { const w=worker(id); showModal(w.name,`<div class="profile-top">${avatar(id,'large')}<p>${esc(w.mission)}</p></div><h3>Di cosa si occupa</h3><ul>${w.responsibilities.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><h3>Provenienza del profilo</h3><p class="dialog-note">${esc(w.source)}<br>Fixture statica. Nessuna competenza caricata da un runtime AI.</p>`,button('open-dm','Apri DM',`data-id="${id}"`,'btn primary')); }
  function groupDialog() { showModal('Un tavolo più piccolo',`<p>Scegli chi coinvolgere. La nuova conversazione parte senza cronologie precedenti.</p><label>Nome del gruppo<input id="group-name" maxlength="80" placeholder="Es. Esperienza mobile"></label><h3>Colleghi</h3><div class="checklist">${workers.map(w=>`<label><input type="checkbox" name="member" value="${w.id}">${esc(w.name)}</label>`).join('')}</div><label>Coordinatore<select id="coordinator">${workers.map(w=>`<option value="${w.id}">${esc(w.name)}</option>`).join('')}</select></label>`,button('save-group','Crea gruppo','','btn primary')); }
  function projectsDialog() { showModal('Progetti e accessi',`<p>Il brief viene condiviso solo con le conversazioni che selezioni. I DM restano separati.</p>${state.projects.map(p=>`<div class="project-card"><h3>${esc(p.name)} · v${latest(p).version}</h3><p>${p.grants.length} conversazioni autorizzate</p>${button('project','Apri brief e revisioni',`data-id="${p.id}"`,'quiet')}</div>`).join('')}`,button('project','Nuovo progetto','','btn primary')); }
  function projectDialog(id) {
    const p=state.projects.find(p=>p.id===id); modalData={project:id};
    showModal(p?'Brief e accessi':'Nuovo progetto',`<label>Nome<input id="project-name" maxlength="100" value="${esc(p?.name||'')}"></label><label>Brief incollato<textarea id="project-brief" maxlength="8000">${esc(p?latest(p).brief:'')}</textarea></label>${p?'<label>Motivo della modifica<input id="project-reason" maxlength="300" placeholder="Perché cambia il brief?"></label>':''}<h3>Conversazioni autorizzate</h3><div class="checklist">${state.conversations.map(c=>`<label><input type="checkbox" name="grant" value="${c.id}" ${p?.grants.includes(c.id)?'checked':''}>${esc(c.name)}</label>`).join('')}</div><p class="dialog-note">Nessuna selezione = nessun accesso. Revocare esclude il brief dai nuovi contesti; le risposte già prodotte mantengono la versione usata.</p>${p?`<details><summary>Cronologia immutabile · ${p.revisions.length} revisioni</summary>${p.revisions.map(r=>`<h3>v${r.version} · ${esc(r.reason)}</h3><p>${esc(r.brief)}</p>`).join('')}</details>`:''}`,button('preview-project','Anteprima','','btn primary'));
  }
  function previewProject() {
    const p=state.projects.find(p=>p.id===modalData.project), title=$('#project-name').value.trim(), brief=$('#project-brief').value.trim();
    if(!title||!brief) return fail('Inserisci nome e brief.');
    const reason=$('#project-reason')?.value.trim()||'Creazione progetto';
    if(p && brief!==latest(p).brief && !$('#project-reason').value.trim()) return fail('Indica il motivo della nuova revisione.');
    modalData={...modalData,title,brief,reason,grants:[...document.querySelectorAll('[name="grant"]:checked')].map(x=>x.value)};
    showModal('Anteprima del contesto',`<h3>${esc(title)}</h3><p class="preview-text">${esc(brief)}</p><h3>Accesso concesso a</h3><p>${modalData.grants.map(id=>esc(state.conversations.find(c=>c.id===id).name)).join(', ')||'Nessuna conversazione'}</p><p class="dialog-note">${p?'Nuove richieste con la versione aggiornata. Le versioni precedenti restano consultabili.':'Nessuna cronologia privata viene trasferita.'}</p>`,button('save-project','Salva progetto','','btn primary'));
  }
  function saveProject() {
    let p=state.projects.find(p=>p.id===modalData.project);
    if(!p) { p={id:uid('project'),name:modalData.title,revisions:[],grants:[]}; state.projects.push(p); }
    const changed=p.revisions.length && latest(p).brief!==modalData.brief;
    if(!p.revisions.length || changed) p.revisions.push({version:p.revisions.length+1,brief:modalData.brief,reason:modalData.reason});
    p.name=modalData.title; p.grants=modalData.grants;
    if(state.council && changed && state.council.project===p.id) invalidateCouncil(roles.map(w=>w.id),'Brief progetto aggiornato: impatto non analizzato, tutte le carte da rivedere.',modalData.brief);
    if(state.council?.project===p.id && !p.grants.includes('room')) {if(state.council.status!=='blocked') state.council.blockedStatus=state.council.status;state.council.status='blocked';state.council.blockReason='Accesso al brief revocato. Ripristina il grant per riprendere.';}
    closeModal(); refreshChat(); toast('Progetto salvato. Accessi aggiornati.');
  }
  function shareDialog(id) { const c=conversation(), m=c.messages.find(x=>x.id===id); modalData={sourceConversation:c.id,message:id}; showModal('Condividi un estratto',`<p>Seleziona una parte del messaggio. Solo questo testo verrà copiato.</p><label>Estratto<textarea id="share-excerpt">${esc(m.text)}</textarea></label><label>Destinazione<select id="share-destination">${state.conversations.filter(x=>x.id!==c.id).map(x=>`<option value="${x.id}">${esc(x.name)}</option>`).join('')}</select></label><p class="dialog-note">Fonte: ${esc(c.name)} · ${esc(name(m.author))}. La cronologia completa resta privata.</p>`,button('preview-share','Anteprima','','btn primary')); }
  function previewShare() { const c=state.conversations.find(c=>c.id===modalData.sourceConversation),m=c.messages.find(m=>m.id===modalData.message),excerpt=$('#share-excerpt').value.trim(); if(!excerpt || !m.text.includes(excerpt)) return fail('Scegli un estratto continuo del messaggio originale.'); modalData={...modalData,excerpt,destination:$('#share-destination').value}; showModal('Conferma l’estratto',`<p class="preview-text">${esc(excerpt)}</p><p>Da <strong>${esc(c.name)}</strong> a <strong>${esc(state.conversations.find(c=>c.id===modalData.destination).name)}</strong>.</p><p class="dialog-note">Verrà condiviso solo questo estratto. Nessun altro messaggio.</p>`,button('confirm-share','Condividi estratto','','btn primary')); }
  function sendMessage() {
    const c=conversation(), text=$('#draft').value.trim(); c.draft=$('#draft').value;
    if(c.run) return;
    if(!text || text.length>4000) { toast(!text?'Scrivi un messaggio prima di inviare.':'Testo troppo lungo: massimo 4.000 caratteri. Bozza conservata.'); $('#draft').focus(); return; }
    const projects=authorizedProjects(c.id), contextSize=text.length+c.messages.reduce((n,m)=>n+m.text.length,0)+projects.reduce((n,p)=>n+latest(p).brief.length,0);
    if(contextSize>20000) {toast('Contesto oltre 20.000 caratteri. Riduci il testo o crea un nuovo gruppo. Nessun invio.');return;}
    const recipients=c.members.length===1?c.members:c.recipients?.length?c.recipients:[c.coordinator];
    c.messages.push(message('you',text,{replyTo:c.replyTo})); c.replyTo=null;
    c.run={id:uid('run'),status:'waiting',scenario:c.scenario||'success',recipients:[...recipients],completed:[],input:text,manifest:`Conversazione ${c.name}; brief: ${projects.map(p=>`${p.name} v${latest(p).version}`).join(', ')||'nessuno'}; fonti condivise: ${c.messages.filter(m=>m.source).length}. Nessun altro DM.`};
    c.draft=''; $('#draft').value=''; refreshChat(true); $('#draft').focus(); scheduleRun(c);
  }
  function scheduleRun(c) { const run=c.run; clearTimeout(run.timer); run.timer=setTimeout(()=>{ if(c.run!==run||run.status!=='waiting')return; if(run.scenario==='error'){ if(run.recipients.length>1) addReplies(c,false,[run.recipients[0]]); run.status='error'; }else if(run.scenario==='partial'){ addReplies(c,true);run.status='partial'; }else {addReplies(c,false);c.run=null;} if(state.active===c.id)refreshChat(true); toast(run.status==='error'?'Errore simulato. Puoi riprovare.':run.status==='partial'?'Risposta parziale conservata.':'Risposta simulata disponibile.'); },run.scenario==='wait'?12000:900); timers.push(run.timer); }
  function addReplies(c,partial,targets=c.run.recipients) { const r=c.run; for(const id of targets){ if(r.completed.includes(id))continue; const text=partial?'Sto preparando il contributo. Prima verifica: il contesto deve restare esplicito…':`${id==='product'?'Sono Ponytail, Head of Product. Parto dal risultato, delimito il cambiamento minimo completo e chiedo prove concrete.':worker(id).mission}\n\nPer questa prova, il prossimo passo è rendere verificabile una sola decisione. ${id==='secretary'?'La decisione condivisa e la pendenza sono nella tua giornata; nessuna cronologia privata è stata consultata.':'Definiamo il risultato atteso e la prova che lo dimostra.'}\n\nRisposta fissa dimostrativa, non analisi del messaggio.`; const existing=c.messages.find(m=>m.runId===r.id&&m.author===id); if(existing)Object.assign(existing,{text,partial});else c.messages.push(message(id,text,{partial,runId:r.id,manifest:r.manifest}));if(!partial)r.completed.push(id); } }
  function startCouncil() { if(state.council) {navigate('room','council');return;} const project=authorizedProjects('room')[0]; if(!project){toast('Autorizza un brief per Product Room prima del consiglio.');projectsDialog();return;} state.council={status:'waiting_for_input',revision:1,project:project.id,brief:latest(project).brief,cards:[],history:[],answers:[],question:'Quale azione deve risultare più facile nel primo walkthrough?',questionId:uid('question')}; roles.forEach(w=>state.council.cards.push({role:w.id,round:0,revision:1,status:'valid',text:`Discovery: ${w.mission}`}));navigate('room','council'); }
  function councilHTML() { const s=state.council;if(!s)return ''; const rounds=['Discovery','Challenge','Readiness']; const counts=rounds.map((_,i)=>s.cards.filter(c=>c.round===i&&c.status==='valid').length); const complete=counts.every(n=>n===7)&&!s.cards.some(c=>c.status==='stale')&&s.status==='completed'; return `<section id="council" tabindex="-1" class="council-box"><div class="council-top"><div><span class="eyebrow">PRODUCT ROOM · SIMULATA</span><h3>Un consiglio, sette prospettive</h3></div><span class="status-pill">${esc(s.status)} · r${s.revision}</span></div><div class="round-progress">${rounds.map((r,i)=>`<div class="${counts[i]===7?'done':'current'}"><strong>${r}</strong>${counts[i]}/7 carte valide</div>`).join('')}</div><p>${complete?'READY simulato · 21 contributi fixture. Nessuna validazione reale del prodotto.':s.blockReason||'Esito incompleto. Nessun READY finché domande e carte da rivedere restano aperte.'}</p>${s.status==='waiting_for_input'?`<div class="question-box"><p><strong>UX Researcher · Discovery · r${s.revision} · ${s.questionId}</strong></p><label for="owner-answer">${esc(s.question)}</label><textarea id="owner-answer" rows="2" maxlength="1000" placeholder="La tua risposta">${esc(s.answerDraft||'')}</textarea><p>Motivo: scegliere il criterio osservabile del walkthrough.</p>${button('answer-council','Rispondi e riprendi','','btn primary')}</div>`:''}<div class="council-actions">${['waiting_for_input','running'].includes(s.status)?button('stop-council','Ferma consiglio','','btn danger'):''}${['stopped','stale','blocked'].includes(s.status)?button('resume-council','Riprendi revisione','','btn primary'):''}${s.status==='running'?button('next-round','Completa il prossimo round','','btn primary'):''}${button('revise-council','Cambia requisito')}${complete?button('report','Apri report simulato'):''}</div><details class="council-cards"><summary>Carte e autori · ${s.cards.length} contributi</summary>${s.cards.map(c=>`<article class="role-card"><strong>${esc(name(c.role))} · ${rounds[c.round]} · r${c.revision} · ${c.status}</strong><span class="sim-badge">Simulata</span><p>${esc(c.text)}</p></article>`).join('')}</details><details class="council-cards"><summary>Cronologia revisioni e risposte · ${s.history.length+s.answers.length}</summary>${s.history.map(h=>`<div class="role-card"><strong>r${h.from} → r${h.to}</strong><p>Prima: ${esc(h.before)}<br>Dopo: ${esc(h.after)}<br>Motivo: ${esc(h.reason)}<br>Impatto: ${h.roles.map(name).map(esc).join(', ')}. Sintesi, handoff e verdetto invalidati.</p><p>${h.cards.length} versioni precedenti conservate; sostituite nella revisione r${h.to} quando riesaminate.</p><details><summary>Leggi le carte precedenti</summary>${h.cards.map(c=>`<p>${esc(name(c.role))} · ${rounds[c.round]} · r${c.revision}<br>${esc(c.text)}</p>`).join('')}</details></div>`).join('')}${s.answers.map(a=>`<p>${esc(a.role)} · ${a.round} · r${a.revision} · ${a.questionId}<br>${esc(a.question)}<br>Owner: ${esc(a.text)}</p>`).join('')||'<p>Nessuna revisione.</p>'}</details></section>`; }
  function advanceCouncil() { const s=state.council; for(let round=0;round<3;round++){let changed=false;for(const w of roles){let c=s.cards.find(c=>c.role===w.id&&c.round===round);if(!c||c.status==='stale'){if(!c){c={role:w.id,round};s.cards.push(c);}Object.assign(c,{revision:s.revision,status:'valid',text:`${['Discovery: perimetro e bisogno','Challenge: rischio e prova contraria','Readiness: criterio di verifica'][round]} — ${w.mission} Contributo fixture.`});changed=true;}}if(changed)break;} s.status=s.cards.length===21&&s.cards.every(c=>c.status==='valid')?'completed':'running';refreshChat(); }
  function invalidateCouncil(affected,reason,brief) {const s=state.council; s.history.push({from:s.revision,to:s.revision+1,before:s.brief,after:brief,reason,roles:affected,cards:s.cards.filter(c=>affected.includes(c.role)).map(c=>({...c}))}); s.revision++;s.brief=brief;s.cards.forEach(c=>{if(affected.includes(c.role))c.status='stale';});s.status='stale';s.blockReason=null;s.answerDraft='';}
  function reviseCouncil() { showModal('Cambia un requisito',`<p>Impatto dichiarato dalla fixture, non calcolato da AI. Il caso limitato cambia solo la posizione del pulsante invio: UX → Frontend → QA; sintesi, handoff e verdetto dipendono da quelle carte.</p><label>Nuovo requisito<textarea id="requirement" maxlength="2000">Sposta il pulsante invio accanto al campo messaggio.</textarea></label><label>Motivazione<input id="revision-reason" maxlength="300" placeholder="Es. raggiungibilità su mobile"></label><label>Impatto<select id="impact"><option value="limited">Fixture limitata: UX, Frontend, QA</option><option value="all">Altro requisito / impatto incerto: tutti i ruoli</option></select></label><p class="dialog-note">Le carte non coinvolte restano valide. La domanda pendente di una revisione precedente viene sostituita, mai ripresa in silenzio.</p>`,button('save-revision','Registra revisione','','btn primary')); }
  function help() { showModal('Tre percorsi, due ingressi',`<ol class="help-steps"><li>Apri il profilo Tech Lead e chiedi un parere in DM.</li><li>Condividi solo un estratto nel gruppo, controllando l’anteprima.</li><li>Dalla tua giornata ritrova decisione e pendenza attraverso le fonti.</li><li>Crea un progetto, autorizza conversazioni, aggiorna brief e revoca un accesso.</li><li>Avvia il consiglio, rispondi alla domanda e cambia un requisito.</li></ol><p>Ripeti con A e B: dati identici, cambia l’ingresso. Le risposte sono fisse e non interpretano il testo. Non inserire dati personali. Nessuna rete AI, account o persistenza.</p><table class="dialog-table"><thead><tr><th>Stato / trigger</th><th>Azione</th><th>Testo / focus</th></tr></thead><tbody>${[['Vuoto / apertura','Scrivi o profilo','Editor disponibile'],['Bozza / digitazione','Invia','Conservata tra conversazioni'],['Invio / submit','Attendi o ferma','Testo nella storia; editor'],['Attesa / timer','Interrompi','Bozza successiva conservata'],['Errore / selettore','Retry stesso ID','Messaggio e nuova bozza conservati'],['Parziale / stop','Riprendi','Sostituisce parziale; nessun duplicato'],['Share / estratto','Annulla o conferma','Focus al controllo origine'],['Council / domanda','Rispondi','Attesa senza avanzamento'],['Revisione / cambio','Riesamina carte','No READY su stale']].map(row=>`<tr>${row.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table><p class="dialog-note">Reload azzera tutto. Reset ripristina le fixture. Test mobile = viewport, non iPhone fisico.</p>`,button('reset','Ripristina fixture','','btn danger')); }
  document.addEventListener('submit',e=>{if(e.target.id==='message-form'){e.preventDefault();sendMessage();}});
  document.addEventListener('input',e=>{if(e.target.id==='draft')conversation().draft=e.target.value;if(e.target.id==='owner-answer')state.council.answerDraft=e.target.value;});
  document.addEventListener('change',e=>{if(e.target.id==='scenario')conversation().scenario=e.target.value;});
  document.addEventListener('keydown',e=>{
    const focusScope = $('#modal').open ? $('#modal') : $('#sidebar').classList.contains('open') ? $('#sidebar') : null;
    if(e.key==='Tab' && focusScope) {
      const controls=[...focusScope.querySelectorAll('button:not(:disabled), input:not(:disabled), textarea:not(:disabled), select:not(:disabled), a[href], summary, [tabindex="0"]')].filter(el=>el.getClientRects().length);
      const first=controls[0], last=controls.at(-1);
      if(first && (!focusScope.contains(document.activeElement) || (e.shiftKey && document.activeElement===first) || (!e.shiftKey && document.activeElement===last))) {
        e.preventDefault(); (e.shiftKey ? last : first).focus();
      }
    }
    if(e.target.id==='draft'&&e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();sendMessage();}if(e.key==='Escape'&&!$('#modal').open&&$('#sidebar').classList.contains('open')){closeNav();$('[data-action="menu"]')?.focus();}});
  $('#nav-scrim').addEventListener('click',()=>{closeNav();$('[data-action="menu"]')?.focus();});
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-action]');if(!b)return;const {action,id}=b.dataset;
    switch(action){
      case 'variant': state.variant=b.dataset.value;navigate(state.variant==='A'?'room':'home');break;
      case 'navigate': navigate(id);break;
      case 'source': if($('#modal').open)closeModal();navigate(b.dataset.conversation,b.dataset.message);break;
      case 'menu': $('#sidebar').inert=false; $('#sidebar').classList.add('open');$('#nav-scrim').hidden=false;$('#main').inert=true;$('#sidebar button').focus();break;
      case 'context': showModal('Contesto della conversazione',contextHTML(state.active));break;
      case 'profile': profile(id);break;
      case 'open-dm': closeModal();navigate(`dm-${id}`);break;
      case 'group': groupDialog();break;
      case 'save-group': {const members=[...document.querySelectorAll('[name="member"]:checked')].map(x=>x.value),coordinator=$('#coordinator').value,title=$('#group-name').value.trim();if(!title||!members.length||!members.includes(coordinator)){fail('Inserisci un nome, almeno un membro e un coordinatore selezionato tra i membri.');break;}const c={id:uid('group'),name:title,members,coordinator,messages:[]};state.conversations.push(c);closeModal();navigate(c.id);break;}
      case 'group-info': showModal('Membri del gruppo',contextHTML(state.active)+`<p class="dialog-note">Per cambiare membri crea un nuovo gruppo: nessuna storia precedente viene concessa implicitamente.</p>`,button('group','Crea nuovo gruppo'));break;
      case 'recipients': {const c=conversation();showModal('Chi deve rispondere?',`<p>Il messaggio è visibile al gruppo. Senza destinatari specifici risponde ${esc(name(c.coordinator))}. Puoi chiedere una risposta a tutti oppure scegliere alcuni colleghi. Il testo @nome non instrada risposte.</p><div class="recipient-modes">${button('group-discussion','Parla al gruppo')} ${button('all-recipients','Chiedi a tutti')}</div><div class="checklist">${c.members.map(id=>`<label><input type="checkbox" name="recipient" value="${id}" ${c.recipients?.includes(id)?'checked':''}>${esc(name(id))}</label>`).join('')}</div>`,button('save-recipients','Applica','','btn primary'));break;}
      case 'group-discussion':
      case 'all-recipients': document.querySelectorAll('[name=recipient]').forEach(input=>{input.checked=action==='all-recipients';});break;
      case 'save-recipients':conversation().recipients=[...document.querySelectorAll('[name="recipient"]:checked')].map(x=>x.value);closeModal();refreshChat();break;
      case 'projects':projectsDialog();break;
      case 'project':projectDialog(id);break;
      case 'preview-project':previewProject();break;
      case 'save-project':saveProject();break;
      case 'reply':conversation().replyTo=id;refreshChat();$('#draft').focus();break;
      case 'clear-reply':conversation().replyTo=null;refreshChat();$('#draft').focus();break;
      case 'share':shareDialog(id);break;
      case 'preview-share':previewShare();break;
      case 'confirm-share':{const c=state.conversations.find(c=>c.id===modalData.destination),origin=state.conversations.find(c=>c.id===modalData.sourceConversation);c.messages.push(message('you',modalData.excerpt,{source:{conversation:origin.id,message:modalData.message,label:origin.name}}));closeModal();navigate(c.id,c.messages.at(-1).id);toast('Solo l’estratto è stato condiviso.');break;}
      case 'stop':if(conversation().run?.status==='waiting'){clearTimeout(conversation().run.timer);addReplies(conversation(),true);conversation().run.status='stopped';refreshChat(true);}break;
      case 'retry':{const c=conversation();if(!c.run||c.run.status==='waiting')break;c.run.status='waiting';c.run.scenario='success';refreshChat();scheduleRun(c);break;}
      case 'council':startCouncil();break;
      case 'answer-council':{const s=state.council,text=$('#owner-answer').value.trim();if(!text){toast('Inserisci una risposta alla domanda.');$('#owner-answer').focus();break;}s.answers.push({text,revision:s.revision,questionId:s.questionId,question:s.question,role:'UX Researcher',round:'Discovery'});s.answerDraft='';s.status='running';refreshChat();toast('Risposta salvata. Il prossimo round è pronto.');break;}
      case 'next-round':advanceCouncil();break;
      case 'stop-council':state.council.previousStatus=state.council.status;state.council.status='stopped';refreshChat();break;
      case 'resume-council':{const s=state.council,p=state.projects.find(p=>p.id===s.project);if(!p.grants.includes('room')){toast('Ripristina prima l’accesso al brief per Product Room.');break;}s.blockReason=null;if(s.status==='blocked')s.status=s.blockedStatus||'stale';if(s.status==='stale'){s.status='waiting_for_input';s.questionId=uid('question');s.question='Confermi il criterio di verifica per questo requisito aggiornato?';}else if(s.status==='stopped')s.status=s.previousStatus||'running';refreshChat();break;}
      case 'revise-council':reviseCouncil();break;
      case 'save-revision':{const text=$('#requirement').value.trim(),reason=$('#revision-reason').value.trim();if(!text||!reason){fail('Inserisci requisito e motivazione.');break;}const known=text==='Sposta il pulsante invio accanto al campo messaggio.',affected=$('#impact').value==='limited'&&known?['ux','frontend','qa']:roles.map(w=>w.id);const p=state.projects.find(p=>p.id===state.council.project);
        const brief=latest(p).brief+'\n\nRequisito aggiornato: '+text;
        p.revisions.push({version:p.revisions.length+1,brief,reason});
        invalidateCouncil(affected,reason,brief);closeModal();refreshChat();toast('Revisione registrata. Esito e carte coinvolte da rivedere.');break;}
      case 'report':showModal('Report simulato',`<p>READY simulato · revisione ${state.council.revision}. Sette ruoli × tre round: ${state.council.cards.filter(c=>c.status==='valid').length} carte valide.</p><p>Prossimo passo: walkthrough reale con Alessandro. Nessuna preferenza A/B o competenza AI certificata.</p><p class="dialog-note">Fonte: carte del consiglio nella conversazione Product Room.</p>`);break;
      case 'help':help();break;
      case 'reset':showModal('Ripristinare le fixture?', '<p>Messaggi, bozze, gruppi e revisioni creati in questa prova saranno rimossi. Ripartirai dai dati iniziali.</p>', button('confirm-reset','Ripristina fixture','','btn danger'));break;
      case 'confirm-reset':timers.forEach(clearTimeout);timers=[];state=initialState();closeModal();closeNav();render();toast('Fixture ripristinate.');break;
      case 'close':closeModal();break;
    }
  });
  mobileViewport.addEventListener('change',closeNav);
  state=initialState();closeNav();render();
})();
