from pathlib import Path
from openpyxl import load_workbook
from collections import defaultdict, Counter
import re, json, statistics

BASE=Path('/Users/emanuele.sorgona/Desktop/reviews')
OCTO=BASE/'runs/octopus/sentiment/octopus_sentiment_scores_revised_v5_readable.xlsx'
ENEL=BASE/'runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx'
R_DEFAULT=0.80
M=10
B=2.5
ALPHA={
    'Tariffe e risparmio':0.30,
    'Assistenza e cambio tariffa':0.30,
    'App, bolletta e digitale':0.15,
    'Attivazione e cambio fornitore':0.15,
    'Reputazione e trasparenza':0.10,
}

def norm_cluster(c):
    if c == 'Assistenza e cambio tariffa': return c
    return c

def quality_score(text):
    t=(text or '').lower()
    d1=1 if any(x in t for x in [
        'sono con', 'sono in ', 'ho ', 'mi trovo', 'ho cambiato', 'sono passato', 'passato a',
        'esperienza', 'cliente', 'da anni', 'da due anni', 'da un anno', 'ce l\'ho', 'ero ', 'io '
    ]) else 0
    d2=1 if re.search(r'\d+\s*(€|eur|euro|kwh|kw/h|kw|%|anni|mesi|giorni|ore|smc|mbps)', t) or any(x in t for x in [
        'whatsapp','email','bollett','tariff','offerta','app','sito','portale','conciliazione','voltura',
        'fattura','rid','pec','pod','pdr','call center','fibra','modem','contatore','prezzo','costo'
    ]) else 0
    d3=1 if any(x in t for x in [
        'problema','risolto','mai avuto','non risponde','non hanno risposto','risposto','rimbor','attivato',
        'staccato','conciliazione','pagato','pagare','ricevuto','arrivata','arrivato','passaggio','cambiato',
        'scappato','scappa','sconto','denuncia','sanzion','aumento','storno'
    ]) else 0
    d4=1 if any(x in t for x in [
        'consiglio','consigliato','cambia','cambiare','scappa','non passate','evitate','conveniente',
        'sconsiglio','vale la pena','attenta','controllate','guardare','chiedo','vorrei sapere','cosa fare',
        'come fare','mi date dei consigli','aiutare','aiuto'
    ]) else 0
    return (d1+d2+d3+d4)/4, (d1,d2,d3,d4)

def load_octopus():
    wb=load_workbook(OCTO,data_only=True)
    ws=wb['review_v5_readable']
    headers=[ws.cell(1,c).value for c in range(1,ws.max_column+1)]
    rows=[]; excluded=[]
    for vals in ws.iter_rows(min_row=2, values_only=True):
        d=dict(zip(headers, vals))
        text=d['commento'] or ''
        if 'wattene.it' in text.lower():
            excluded.append({'id':d['id'],'reason':'riferimento a wattene.it','commento':text})
            continue
        q,ds=quality_score(text)
        rows.append({
            'brand':'Octopus','id':str(d['id']),'cluster':d['cluster'],'commento':text,
            's':float(d['v5_score']),'label':d['v5_label'],'q':q,'d':ds,'r':R_DEFAULT
        })
    return rows, excluded

def load_enel():
    wb=load_workbook(ENEL,data_only=True)
    ws=wb['review_enel_v1']
    headers=[ws.cell(1,c).value for c in range(1,ws.max_column+1)]
    rows=[]; excluded=[]
    for vals in ws.iter_rows(min_row=2, values_only=True):
        d=dict(zip(headers, vals))
        text=d['commento'] or ''
        if 'wattene.it' in text.lower():
            excluded.append({'id':d['id'],'reason':'riferimento a wattene.it','commento':text})
            continue
        q,ds=quality_score(text)
        rows.append({
            'brand':'Enel','id':str(d['id']),'cluster':d['cluster'],'commento':text,
            's':float(d['score']),'label':d['label'],'q':q,'d':ds,'r':R_DEFAULT,
            'target_scope':d.get('target_scope')
        })
    return rows, excluded

def compute(rows):
    by=defaultdict(list)
    for r in rows:
        w=0.35+0.45*r['q']+0.20*r['r']
        rr={**r,'w':w}
        by[r['cluster']].append(rr)
    clusters={}
    for cluster in ALPHA:
        arr=by.get(cluster, [])
        n=len(arr)
        sw=sum(x['w'] for x in arr)
        mu=sum(x['w']*x['s'] for x in arr)/sw if sw else 0.0
        avg_s=sum(x['s'] for x in arr)/n if n else 0.0
        avg_q=sum(x['q'] for x in arr)/n if n else 0.0
        avg_w=sum(x['w'] for x in arr)/n if n else 0.0
        bonus_raw=2.5+2.5*mu
        lam=n/(n+M) if n else 0.0
        bonus=lam*bonus_raw+(1-lam)*B if n else B
        score=5+bonus
        clusters[cluster]={
            'n':n,'avg_s':avg_s,'mu':mu,'avg_q':avg_q,'avg_w':avg_w,
            'bonus_raw':bonus_raw,'lambda':lam,'bonus':bonus,'score':score,
            'pos':sum(1 for x in arr if x['s']>0.15),
            'neu':sum(1 for x in arr if -0.15<=x['s']<=0.15),
            'neg':sum(1 for x in arr if x['s']<-0.15),
        }
    overall=sum(ALPHA[k]*clusters[k]['score'] for k in ALPHA)
    raw_overall=sum(ALPHA[k]*(5+clusters[k]['bonus_raw']) for k in ALPHA)
    return clusters, overall, raw_overall

def main():
    results={}
    for name, loader in [('Octopus',load_octopus),('Enel',load_enel)]:
        rows, excluded=loader()
        clusters, overall, raw=compute(rows)
        results[name]={'rows':len(rows),'excluded':excluded,'clusters':clusters,'overall':overall,'raw_overall':raw,
                       'avg_s':sum(r['s'] for r in rows)/len(rows), 'avg_q':sum(r['q'] for r in rows)/len(rows)}
    out=BASE/'runs/_combined/scoring/punteggio_finale_octopus_enel_latest.json'
    out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    for name,d in results.items():
        print('\n'+name)
        print('included',d['rows'],'excluded',len(d['excluded']),'avg_s',round(d['avg_s'],4),'avg_q',round(d['avg_q'],4),'raw_overall',round(d['raw_overall'],4),'overall',round(d['overall'],4))
        for k,c in d['clusters'].items():
            print(f"{k}: n={c['n']} pos/neu/neg={c['pos']}/{c['neu']}/{c['neg']} avg_s={c['avg_s']:.3f} mu={c['mu']:.3f} avg_q={c['avg_q']:.3f} bonus_raw={c['bonus_raw']:.2f} lambda={c['lambda']:.3f} score={c['score']:.2f}")
        if d['excluded']:
            print('excluded:', [(e['id'], e['reason']) for e in d['excluded']])
    print('\njson',out)

if __name__=='__main__': main()
