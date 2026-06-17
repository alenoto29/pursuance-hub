from pathlib import Path
import json, statistics
base=Path('/Users/emanuele.sorgona/Desktop/reviews')
rows=json.loads((base/'tmp/octopus_sentiment_v4_rows.json').read_text(encoding='utf-8'))
updates={
    15: (0.60, 'consiglio operativo concreto: tariffe migliori ai nuovi + applicazione facile via WhatsApp ai clienti esistenti'),
    19: (0.45, 'errore reale ma intercettato proattivamente dal fornitore; esperienza finale ok e niente da dire'),
    23: (0.05, 'misto quasi neutro: mi trovo bene, ma mancata risposta WhatsApp e criticita diretta sul supporto'),
}

def label(s): return 'positivo' if s>0.15 else 'negativo' if s<-0.15 else 'neutro'
def band(s):
    if s >= 0.85: return 'positivo molto forte'
    if s >= 0.70: return 'positivo forte'
    if s >= 0.50: return 'positivo moderato/forte'
    if s >= 0.30: return 'positivo moderato'
    if s > 0.15: return 'positivo lieve'
    if s >= -0.15: return 'neutro/borderline'
    if s >= -0.40: return 'negativo lieve/moderato'
    if s >= -0.75: return 'negativo moderato/forte'
    return 'negativo forte/molto forte'

out=[]
for r in rows:
    d={**r}
    sid=int(d['id'])
    if sid in updates:
        score, reason=updates[sid]
    else:
        score, reason=float(d['v4_score']), d['motivazione_v4']
    d['v5_score']=round(score,2)
    d['v5_label']=label(score)
    d['v5_band']=band(score)
    d['motivazione_v5']=reason
    d['delta_v5_vs_v4']=round(score-float(d['v4_score']),4)
    d['delta_v5_vs_v2']=round(score-float(d['new_score']),4)
    d['review_priority']='alta' if abs(d['delta_v5_vs_v2'])>=0.30 else 'media' if abs(d['delta_v5_vs_v2'])>=0.15 else 'bassa'
    out.append(d)
clusters=sorted(set(r['cluster'] for r in out))
summary={
    'n':len(out),
    'v2_avg':round(sum(float(r['new_score']) for r in out)/len(out),4),
    'v4_avg':round(sum(float(r['v4_score']) for r in out)/len(out),4),
    'v5_avg':round(sum(float(r['v5_score']) for r in out)/len(out),4),
    'v5_median':round(statistics.median(float(r['v5_score']) for r in out),4),
    'changed_v5_vs_v4_abs_001':sum(abs(r['delta_v5_vs_v4'])>=0.01 for r in out),
    'label_changes_v4_to_v5':sum(r['v4_label']!=r['v5_label'] for r in out),
    'labels_v5':{k:sum(r['v5_label']==k for r in out) for k in ['positivo','neutro','negativo']},
    'clusters':[]
}
for c in clusters:
    sub=[r for r in out if r['cluster']==c]
    summary['clusters'].append({
        'cluster':c,'n':len(sub),
        'v4_avg':round(sum(float(r['v4_score']) for r in sub)/len(sub),4),
        'v5_avg':round(sum(float(r['v5_score']) for r in sub)/len(sub),4),
        'delta_v5_vs_v4':round(sum(float(r['v5_score'])-float(r['v4_score']) for r in sub)/len(sub),4),
        'v5_positive':sum(r['v5_label']=='positivo' for r in sub),
        'v5_neutral':sum(r['v5_label']=='neutro' for r in sub),
        'v5_negative':sum(r['v5_label']=='negativo' for r in sub),
    })
(base/'tmp/octopus_sentiment_v5_rows.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
(base/'tmp/octopus_sentiment_v5_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
