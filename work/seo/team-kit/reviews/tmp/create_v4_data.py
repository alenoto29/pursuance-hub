from pathlib import Path
import json, statistics

base=Path('/Users/emanuele.sorgona/Desktop/reviews')
rows=json.loads((base/'tmp/octopus_sentiment_v3_rows.json').read_text(encoding='utf-8'))

v4 = {
1: (0.70, 'esperienza diretta positiva + risparmio; breve ma con beneficio concreto'),
2: (0.75, 'prezzi bassi, grande vantaggio cambio offerta e consigliato; caveat non i piu bassi'),
3: (0.70, 'bene, assistenza veloce e prezzo competitivo'),
4: (-0.65, 'critica diretta su trasparenza prezzi/IVA e confronto sfavorevole'),
5: (0.40, 'prezzi buoni e preferenza per Octopus rispetto ad alternative rischiose'),
6: (0.85, 'due anni, mai problemi, assistenza ok, cambio tariffa riuscito e prezzo concreto'),
7: (0.80, 'ottimi prezzi e ottimo servizio clienti; claim non rilevante per il giudizio'),
8: (0.85, 'esperienza molto positiva, assistenza rapida, bonus e adeguamento tariffa'),
9: (0.90, 'benissimo, servizio perfetto, professionale, consigliato'),
10: (0.80, 'bene, prezzi piu bassi trovati, vecchio gestore 30% piu caro, non pentito'),
11: (0.75, 'beneficio economico forte sul gas: spendo meno della meta'),
12: (-0.05, 'suggerisce alternative piu convenienti; Octopus non risulta la piu conveniente'),
13: (0.90, 'benissimo, assistenza impeccabile, prezzi inferiori, cambio offerta rapido'),
14: (0.85, 'molto bene, assistenza chiara, ottima offerta, mai problemi, consigliato'),
15: (0.45, 'vantaggio operativo: tariffe migliori applicabili con singolo messaggio'),
16: (0.70, 'molto bene e condizioni piu favorevoli via assistenza'),
17: (0.55, 'tutto ok + grande vantaggio cambio tariffa in 2 minuti'),
18: (0.75, 'benissimo e assistenza telefonica ottima'),
19: (0.35, 'errore citato ma rilevato/proattivamente gestito da Octopus; niente da dire'),
20: (0.80, 'molto bene, assistenza ottima/onesta; problema loro risolto con sconto'),
21: (0.85, 'stra soddisfatto, assistenza rapida, molti cambi tariffa facili e senza costi'),
22: (0.90, 'assistenza impeccabile e disponibile, famiglia passata, tariffa aggiornata gratis'),
23: (0.05, 'misto: mi trovo bene ma mancata risposta WhatsApp e criticita diretta'),
24: (0.75, 'chiara, trasparente, adegua tariffa, consigliato'),
25: (-0.90, 'brutta esperienza, fatturazione errata, conciliazione; assistenza rapida non compensa'),
26: (0.75, 'molto bene, risparmio e ottimo servizio clienti'),
27: (0.85, 'app ottima, chiarezza, supporto sempre disponibile, processo online senza attriti'),
28: (0.70, 'benissimo, affidabile, senza sorprese; parole negative riferite a rischi evitati'),
29: (0.85, 'ottimo, consigliare, bollette chiare, assistenza veloce, cambio tariffa semplice'),
30: (0.70, 'molto bene, assistenza vera, consumi chiari, costi bassi; assenza app come limite minore'),
31: (0.35, 'switch appena fatto con risparmio stimato; esperienza ancora limitata'),
32: (0.20, 'cambio per prezzo ENI migliore, ma giudizio diretto molto positivo su Octopus'),
33: (0.75, 'sempre bene, voltura rapida, rimborso costi; confronto positivo con gestori classici'),
34: (0.45, 'giudizio positivo netto ma breve e poco dettagliato'),
35: (-0.20, 'aumento chiamate spam segnalato; resto tutto ok, quindi negativo lieve'),
36: (0.65, 'call-to-action forte e giudizio ottimo'),
37: (0.60, 'call-to-action esplicita senza pensarci'),
38: (0.60, 'Octopus ottima e attivazione senza frizioni; caveat offerte migliori altrove'),
39: (0.40, 'elogio breve e diretto'),
40: (0.70, 'ottima esperienza e mai avuto problemi'),
41: (-0.45, 'dubbio forte su credibilita claim rinnovabile'),
42: (0.65, 'molto bene e raccomandazione diretta'),
43: (0.40, 'elogio breve positivo'),
44: (0.85, 'di gran lunga il migliore e piu onesto dopo confronto con altri'),
45: (0.55, 'rumore polemico su greenwashing generale, ma valutazione diretta forte: ottimo sotto ogni punto di vista'),
46: (0.95, 'elogio assoluto: miglior fornitore della storia'),
}

def label(s):
    return 'positivo' if s > 0.15 else 'negativo' if s < -0.15 else 'neutro'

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
    sid=int(r['id'])
    score, reason=v4[sid]
    d={**r}
    d['v4_score']=round(score,2)
    d['v4_label']=label(score)
    d['v4_band']=band(score)
    d['delta_v4_vs_v3']=round(score - float(r['v3_score']),4)
    d['delta_v4_vs_v2']=round(score - float(r['new_score']),4)
    d['motivazione_v4']=reason
    d['review_priority']='alta' if abs(d['delta_v4_vs_v2']) >= 0.30 else 'media' if abs(d['delta_v4_vs_v2']) >= 0.15 else 'bassa'
    out.append(d)

clusters=sorted(set(r['cluster'] for r in out))
summary={
    'n': len(out),
    'v2_avg': round(sum(float(r['new_score']) for r in out)/len(out),4),
    'v3_avg': round(sum(float(r['v3_score']) for r in out)/len(out),4),
    'v4_avg': round(sum(float(r['v4_score']) for r in out)/len(out),4),
    'v4_median': round(statistics.median(float(r['v4_score']) for r in out),4),
    'changed_v4_vs_v3_abs_005': sum(abs(r['delta_v4_vs_v3']) >= .05 for r in out),
    'changed_v4_vs_v3_abs_010': sum(abs(r['delta_v4_vs_v3']) >= .10 for r in out),
    'changed_v4_vs_v2_abs_015': sum(abs(r['delta_v4_vs_v2']) >= .15 for r in out),
    'label_changes_v2_to_v4': sum(r['new_label'] != r['v4_label'] for r in out),
    'label_changes_v3_to_v4': sum(r['v3_label'] != r['v4_label'] for r in out),
    'labels_v4': {k: sum(r['v4_label']==k for r in out) for k in ['positivo','neutro','negativo']},
    'clusters': []
}
for c in clusters:
    sub=[r for r in out if r['cluster']==c]
    summary['clusters'].append({
        'cluster': c,
        'n': len(sub),
        'v2_avg': round(sum(float(r['new_score']) for r in sub)/len(sub),4),
        'v3_avg': round(sum(float(r['v3_score']) for r in sub)/len(sub),4),
        'v4_avg': round(sum(float(r['v4_score']) for r in sub)/len(sub),4),
        'delta_v4_vs_v3': round(sum(float(r['v4_score'])-float(r['v3_score']) for r in sub)/len(sub),4),
        'delta_v4_vs_v2': round(sum(float(r['v4_score'])-float(r['new_score']) for r in sub)/len(sub),4),
        'v4_positive': sum(r['v4_label']=='positivo' for r in sub),
        'v4_neutral': sum(r['v4_label']=='neutro' for r in sub),
        'v4_negative': sum(r['v4_label']=='negativo' for r in sub),
    })

(base/'tmp/octopus_sentiment_v4_rows.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
(base/'tmp/octopus_sentiment_v4_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
