"""Explicit, deterministic preparation and minutes. No provider dispatch or votes."""
import json
import hashlib
from contextlib import closing
from flask import jsonify
import store
import council


def preparation_sources(db):
    cid = 'dm-secretary'
    return ([{'id':s['id'],'kind':'shared_excerpt','text':s['text'],'source':s['source']} for s in store.shared_context(db,cid)] +
            [{'id':p['brief_id'],'kind':'project_brief','text':p['text'],'project_id':p['project_id'],'revision':p['revision']} for p in store.project_context(db,cid)])


def fingerprint(value):
    return hashlib.sha256(store.encoded(value).encode()).hexdigest()


def council_scope(s):
    return fingerprint({k:s[k] for k in ('revision_id','state','stop_state','cards','questions','cruxes','report','completion_marker')})


def register(app,database,body,Invalid):
    def fail(message,status=400):
        raise Invalid('invalid_secretary_document',message,status)

    def snapshot(db,row):
        doc=json.loads(row['document'])
        if row['kind']=='preparation':
            current={s['id']:s for s in preparation_sources(db)}
            active=all(current.get(s['id'])==s for s in doc['sources'])
        else:
            s=council.get(db,row['council_id'])
            active=row['scope']==council_scope(s) and s['brief']['secretary']
        return {'id':row['id'],'kind':row['kind'],'created_at':row['created_at'],
                'state':'active' if active else 'stale','document':doc}

    def save(db,payload,kind,scope,doc,cid=None):
        ident=store.uid()
        db.execute('INSERT INTO secretary_document VALUES (?,?,?,?,?,?,?,?)',
                   (ident,payload['request_id'],store.encoded(payload),kind,cid,scope,store.encoded(doc),store.now()))
        return snapshot(db,db.execute('SELECT * FROM secretary_document WHERE id=?',(ident,)).fetchone())

    def old_document(db,payload):
        rid=payload.get('request_id')
        if not isinstance(rid,str) or not rid.strip() or len(rid)>120:
            fail('Chiave richiesta.')
        old=db.execute('SELECT * FROM secretary_document WHERE request_id=?',(rid,)).fetchone()
        if old:
            if old['payload']!=store.encoded(payload):
                fail('Chiave usata con un altro intento.',409)
            return snapshot(db,old)

    @app.get('/api/secretary/preparations')
    def preparations():
        with closing(store.connect(database)) as db:
            return jsonify(sources=preparation_sources(db),preparations=[snapshot(db,r) for r in db.execute("SELECT * FROM secretary_document WHERE kind='preparation' ORDER BY created_at DESC,id")])

    @app.post('/api/secretary/preparations')
    def prepare():
        p={**body(),'kind':'preparation'}
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE')
            old=old_document(db,p)
            if old:return jsonify(old)
            objective,ids=p.get('objective'),p.get('source_ids')
            if not isinstance(objective,str) or not objective.strip() or len(objective)>8000:
                fail('Obiettivo esplicito richiesto, massimo8000 caratteri.')
            if not isinstance(ids,list) or len(ids)>12 or any(not isinstance(i,str) for i in ids) or len(set(ids))!=len(ids):
                fail('Seleziona fino a12 fonti distinte.')
            allowed={s['id']:s for s in preparation_sources(db)}
            if any(i not in allowed for i in ids):
                fail('Fonte non condivisa con la segretaria o revocata.',409)
            selected=[allowed[i] for i in ids]
            if any(len(s['text'])>7800 for s in selected):
                fail('Fonte troppo lunga: condividi esplicitamente un estratto più breve.')
            doc={'method':'deterministic-excerpts-v1','objective':objective,'sources':selected,
                 'council_sources':['[fonte: '+s['id']+'] '+s['text'] for s in selected],
                 'limits':['Solo fonti selezionate già autorizzate alla segretaria; nessun altro DM.',
                           'Nessuna fonte selezionata.' if not selected else 'Estratti integrali, nessuna inferenza o lettura esterna.',
                           'La preparazione non avvia il consiglio. Prima del trasferimento conferma i sette destinatari.'],
                 'authorization':'planning_only'}
            return jsonify(save(db,p,'preparation',fingerprint(selected),doc)),201

    @app.get('/api/councils/<cid>/minutes')
    def minutes_list(cid):
        with closing(store.connect(database)) as db,db:
            council.get(db,cid)
            return jsonify(minutes=[snapshot(db,r) for r in db.execute("SELECT * FROM secretary_document WHERE council_id=? AND kind='minutes' ORDER BY created_at DESC,id",(cid,))])

    @app.post('/api/councils/<cid>/minutes')
    def minutes(cid):
        p={**body(),'kind':'minutes','council_id':cid}
        with closing(store.connect(database)) as db,db:
            db.execute('BEGIN IMMEDIATE')
            old=old_document(db,p)
            if old:return jsonify(old)
            s=council.get(db,cid)
            if not s['brief']['secretary']:
                fail('Segretaria non inclusa esplicitamente nella revisione corrente.',409)
            valid=[c for c in s['cards'] if c['state']=='valid']
            report=s['report'];verdict=report['status'] if report and s['completion_marker'] else None
            blockers=list(dict.fromkeys((report or {}).get('blockers',[])+(s['handoff'] or {}).get('blockers',[])))
            evidence=[{'card_id':c['id'],'role':c['role'],'round':c['round'],'revision_id':c['revision_id'],
                       **{k:c['body'].get(k) for k in ('summary','option_scores','blockers','unknowns','assumptions','vote','readiness','amendments')}} for c in valid]
            dissents=[e for e in evidence if e['blockers'] or e['unknowns'] or e['amendments'] or
                      (e['vote'] is not None and e['vote']!='Endorse') or
                      (e['readiness'] is not None and e['readiness']!='READY')]
            summary=f"Verbale estrattivo. Stato consiglio: {s['state']}. Verdetto: {verdict or 'non disponibile; consiglio non concluso'}. Carte valide: {len(valid)}/21. Contributi con riserve: {len(dissents)}. Blocker finali: {len(blockers)}. Dettagli e riferimenti integrali negli allegati. Solo pianificazione; nessuna autorizzazione operativa."
            doc={'method':'deterministic-minutes-v1','council_id':cid,'revision_id':s['revision_id'],
                 'secretary_included':True,'secretary_has_vote':False,'council_state':s['state'],'verdict':verdict,
                 'summary':summary,'blockers':blockers,'dissents':dissents,'evidence':evidence,
                 'cruxes':s['cruxes'],'questions':s['questions'],'source_card_ids':[c['id'] for c in valid],
                 'excluded_card_ids':[c['id'] for c in s['cards'] if c['state']!='valid'],
                 'completion_marker':s['completion_marker'],'authorization':'planning_only',
                 'limits':['Verbale deterministico dei record correnti, non nuova risposta provider.',
                           'Riserve nei round precedenti conservate anche se risolte: consultare review e blocker finali.',
                           'Nessun task o memoria creato. Sintesi breve; allegati integrali senza taglio dei dissensi.']}
            return jsonify(save(db,p,'minutes',council_scope(s),doc,cid)),201
