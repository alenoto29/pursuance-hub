from pathlib import Path
import json, statistics
from collections import Counter
base=Path('/Users/emanuele.sorgona/Desktop/reviews')
rows=json.loads((base/'tmp/enel_comments_parsed.json').read_text(encoding='utf-8'))
ann={
'1.1': (0.65,'diretto','positivo operativo','offerta Enel Notte/Festivi usata con accumulo: beneficio economico concreto'),
'1.2': (0.00,'diretto','domanda informativa','richiesta prezzo kWh in bolletta senza giudizio'),
'1.3': (-0.55,'diretto','prezzo/valore percepito ingiusto','Enel percepita come compra a poco e rivende molto piu caro'),
'1.4': (-0.25,'diretto','costo poco chiaro','dubbio su forte differenza tra tariffa dichiarata e costo effettivo'),
'1.5': (0.35,'diretto','positivo con caveat','Enel Flex box definita molto buona, ma con dubbi su condizioni/lettura bolletta'),
'1.6': (-0.45,'diretto','costi fissi/furto percepito','costi fissi e oneri fanno infuriare; dubbio sulla spiegazione Enel/ARERA'),
'1.7': (-0.60,'diretto','costo alto e intenzione switch','bolletta gas percepita come regalare soldi, richiesta consigli per cambiare'),
'1.8': (-0.05,'diretto','domanda con dubbio','chiede se ha sbagliato tariffa, senza giudizio netto'),
'1.9': (-0.55,'diretto','prezzo alto sintetico','segnale secco di costo molto alto: 1 euro/kW'),
'1.10': (-0.45,'diretto','bolletta alta/confronto competitor','importo elevato e confronto implicito con Octopus'),
'1.11': (0.75,'diretto','beneficio economico concreto','tre ore materia prima gratis, ideale per ricarica auto elettrica'),
'1.12': (-0.75,'diretto','prezzo alto + invito a scappare','prezzo piu alto della concorrenza e raccomandazione esplicita di fuga'),
'1.13': (-0.65,'diretto','cara + switch consigliato','Enel definita cara e consiglio diretto di passare a Eni'),
'1.14': (-0.80,'diretto','costo fisso grave','14 euro al mese anche senza consumo, definito salasso senza precedenti'),
'1.15': (0.00,'diretto','domanda/assistenza informativa','chiede condizioni contrattuali per aiutare, senza giudizio'),
'1.16': (-0.65,'diretto','fine offerta/caro','commercializzazione elevata e avviso che con Enel si paga caro a fine offerta'),
'2.1': (-0.70,'misto','pratica aggressiva/vulnerabilita','racconto di call center/switch ripetuti e persona vulnerabile che paga salato; target Enel/mondo fornitori misto'),
'2.2': (-0.65,'diretto','confronto negativo con competitor','Octopus ottima, Enel descritta come vecchio stampo con abisso negativo'),
'2.3': (-0.65,'diretto','disservizio distribuzione non risolto','tensione alta, PEC inutili, tecnici Enel ammettono problema, soluzione lenta/difficile'),
'2.4': (-0.05,'diretto','vincolo/cambio incerto','non puo cambiare per fibra Enel e chiede consiglio su scadenza offerta'),
'2.5': (0.00,'diretto','domanda informativa','chiede spiegazione mercato tutelato e risposta, senza giudizio netto'),
'2.6': (-0.60,'diretto','assistenza inefficace','chiama ogni settimana ma Enel non sa quando stacchera la fattura'),
'2.7': (-0.50,'diretto','assistenza inefficace','due chiamate senza informazioni utili sulla bolletta; stanchezza nel richiamare'),
'3.1': (0.65,'diretto','accessibilita positiva','Enel spediva fattura Braille con dettagli e importo preciso per non vedenti'),
'3.2': (-0.55,'misto','letture non verificabili/poverta energetica','contatori non consentono letture verificabili e bollette carissime; target Enel/operatori'),
'3.3': (0.00,'misto','spiegazione tecnica','possibile errore distributore trasmesso anche a Enel; tono informativo'),
'3.4': (-0.45,'diretto','bonus/bollette care','Enel dice che non ha piu diritto ai bonus e utente cambia fornitore'),
'3.5': (0.00,'misto','domanda funzionalita','chiede quale operatore abbia funzionalita giornaliera/oraria'),
'3.6': (0.85,'diretto','attivazione fibra eccellente','attivazione veloce, connessione stabile, upload migliorato, costi inferiori, molto soddisfatto'),
'3.7': (-0.45,'diretto','problema app','cliente non riesce a mettere/usare app Enel Energia'),
'3.8': (0.00,'indiretto','domanda su servizio collegato','domanda su carta Electroverse nelle colonnine EnelX, senza giudizio'),
'3.9': (0.35,'diretto','app positiva con cautela','app davvero ben fatta e nessuna grossa differenza, ma attesa/avviso se esagerano'),
'3.10': (0.80,'diretto','fibra molto positiva','8 mesi con velocita quasi gigabit e piu che soddisfatto'),
'3.11': (-0.50,'diretto','infrastruttura digitale/ricarica negativa','RFID non letta due volte su due da vecchie colonnine Enel-X definite ciofeche'),
'4.1': (0.00,'indiretto','FUI informativo','spiega FUI e passaggi Argos/Enel, istruzioni operative senza giudizio verso Enel'),
'4.2': (-0.25,'misto','bolletta inattesa','arrivo bolletta Enel pur non essendo fornitore; negativita principale su Argos/liquidazione'),
'4.3': (0.00,'misto','FUI temporaneo/informativo','fattura Enel di un solo mese descritta come passaggio temporaneo, problema rimborso Argos'),
'4.4': (-0.25,'misto','confusione fornitura','passaggio Enel/Argos poco chiaro, servizio Argos irraggiungibile'),
'4.5': (-0.45,'misto','FUI caro/paura bolletta','teme fattura Enel piu cara e inverno bloccato con Enel'),
'4.6': (-0.30,'misto','doppia fatturazione','consumi abnormi Argos e FUI Enel sullo stesso mese; richiesta storno'),
'4.7': (-0.20,'misto','confusione contratto','fattura Enel attesa e dati contrattuali strani; colpa principale non chiara'),
'4.8': (0.00,'indiretto','Argos causa primaria','spiega che passaggio Enel FUI non c entra con comunicazione; problema principale Argos illecito/sovrastime'),
'4.9': (-0.20,'misto','rimborso/confusione','fattura Argos alta e lettera Enel di cessazione; incertezza su rimborso'),
'4.10': (0.00,'indiretto','Argos causa primaria','Enel comunica periodo FUI, ma il casino e attribuito ad Argos'),
'4.11': (0.00,'indiretto','Argos causa primaria','errore/fattura Argos; Enel invia fattura FUI per periodo'),
'4.12': (-0.05,'misto','domanda con sospetto truffa','domanda su Argos/Enel e rimborso, sospetto ma target non definito'),
'4.13': (0.00,'indiretto','Argos causa primaria','comportamento inusuale e rastrellamento soldi attribuito ad Argos; Enel solo FUI'),
'4.14': (-0.30,'diretto','attivazione/contatori bloccata','vecchi contatori Enel senza POD e indagini Enel non risolutive'),
'4.15': (0.05,'diretto','informativo lievemente positivo','categorie fragili possono restare con Enel sotto tutela; tono informativo'),
'4.16': (-0.10,'misto','doppia fattura ma Argos causa primaria','Enel FUI + fattura Argos altissima; attesa infinita Argos, non accusa diretta Enel'),
'4.17': (-0.05,'misto','FUI/assenza comunicazione Argos','lettera Enel FUI, addebito Argos e nessuna comunicazione Argos'),
'4.18': (-0.25,'misto','doppia bolletta','bolletta Enel + pagamenti Argos gia effettuati; reclamo ad Argos'),
'4.19': (0.05,'misto','soluzione pagamento','consiglia pagare Enel e stornare Argos; tono operativo non negativo verso Enel'),
'4.20': (0.00,'diretto','chiarimento FUI','precisa che si parla di bolletta Enel FUI, senza giudizio'),
'4.21': (-0.20,'diretto','attesa ansiosa bolletta','bolletta Enel non arrivata e non sanno cosa aspettarsi'),
'4.22': (0.00,'diretto','switch informativo','passaggio tecnico a Enel luce e Iren gas senza giudizio'),
'4.23': (-0.20,'misto','confusione/sfiducia generale','situazione confusa e class action, ma Enel non e bersaglio principale'),
'4.24': (-0.30,'misto','doppio pagamento temuto','Enel annuncia bolletta mentre utente ha gia pagato Argos salate'),
'4.25': (0.05,'misto','soluzione pro-Enel leggera','dice che non si paga due volte ed e corretto pagare Enel'),
'4.26': (-0.45,'misto','doppie fatture salate','pagate fatture salatissime e arrivata anche Enelgas; Argos non risponde'),
'4.27': (-0.10,'misto','attesa bolletta','attesa bolletta Enel ma arriva fattura Argos; negativita bassa/indiretta'),
'4.28': (-0.35,'misto','rischio distacco/legale','problema grave su utenze a nome proprio con Enel o altri; serve assistenza legale'),
'4.29': (-0.45,'diretto','FUI ripetuto/frustrazione','nuovo passaggio FUI con Enel definito barzelletta'),
'5.1': (-0.70,'diretto','switch illecito/limbo contrattuale','Enel avrebbe fatto scambio fornitura illecito lasciando contratto in limbo'),
'5.2': (-0.85,'diretto','sanzione/pratiche aggressive','Antitrust sanziona Enel e altri per pratiche aggressive e bollette piu salate'),
'5.3': (-0.65,'diretto','tentativo ingannevole sospetto','busta Enel percepita come possibile tentativo subdolo di acquisire cliente'),
'5.4': (-0.85,'diretto','bolletta gonfiata/ricorso','passaggio automatico a Enel, bolletta doppia e percezione di costi gonfiati'),
'5.5': (0.70,'diretto','fiducia/reputazione forte','Enel considerata garanzia con presenza capillare; non cambia per pochi spiccioli'),
'5.6': (-0.40,'misto','truffe/bollette persistenti','truffe attribuite a SEI ma problema bollette continua anche tornando con Enel'),
'5.7': (-0.85,'diretto','aumento bolletta grave','prima bolletta Enel +52%, vergognoso e nessuna parola per definirli'),
'5.8': (-0.90,'diretto','accusa truffa forte','Enel energia accusata direttamente di truffa e bollette eccessive'),
'5.9': (-0.35,'diretto','sospetto POD','se Enel e fornitore dovrebbe gia avere POD; sospetto su richiesta dati'),
'5.10': (-0.50,'diretto','reputazione negativa/derisione','scegliere Enel usato come segnale di stupidita dell inquilino'),
'5.11': (-0.35,'misto','call center/presa in giro','possibile falsa fusione Plug-Enel per far passare cliente; prezzo buono attenua'),
'5.12': (0.55,'diretto','fiducia medio-lungo periodo','produttori reali come Enel meno rischiosi, prezzo medio migliore e meno truffe'),
'5.13': (-0.65,'diretto','fuga da fornitore','da Enel sono scappato: giudizio diretto negativo'),
'5.14': (-0.95,'diretto','accusa estorsiva forte','scappa da Enel, banda con metodi estortivi'),
'5.15': (-0.95,'diretto','accusa truffa/denuncia','Enel azienda truffatrice e denuncia alla polizia postale'),
'5.16': (-0.40,'diretto','reputazione comunicazione negativa','critica forte al portavoce/comunicazione, ma non esperienza cliente'),
}

def label(s):
    return 'positivo' if s>0.15 else 'negativo' if s<-0.15 else 'neutro'
def band(s):
    if s>=0.85: return 'positivo molto forte'
    if s>=0.70: return 'positivo forte'
    if s>=0.50: return 'positivo moderato/forte'
    if s>=0.30: return 'positivo moderato'
    if s>0.15: return 'positivo lieve'
    if s>=-0.15: return 'neutro/borderline'
    if s>=-0.40: return 'negativo lieve/moderato'
    if s>=-0.70: return 'negativo forte'
    return 'negativo molto forte'

out=[]
missing=[]
for r in rows:
    if r['id'] not in ann:
        missing.append(r['id']); continue
    score,target,pattern,reason=ann[r['id']]
    d={**r}
    d['score']=round(score,2)
    d['label_score']=label(score)
    d['band']=band(score)
    d['target_scope']=target
    d['pattern']=pattern
    d['motivazione']=reason
    d['label_changed_vs_md']=d['label_md']!=d['label_score']
    if abs(score)>=0.70 or d['label_changed_vs_md'] or target!='diretto':
        d['review_priority']='alta' if abs(score)>=0.70 or d['label_changed_vs_md'] else 'media'
    else:
        d['review_priority']='bassa'
    out.append(d)
if missing:
    raise SystemExit(f'missing {missing}')
clusters=sorted(set(r['cluster_num'] for r in out))
summary={
    'n':len(out),
    'avg_score':round(sum(r['score'] for r in out)/len(out),4),
    'median_score':round(statistics.median(r['score'] for r in out),4),
    'labels_score':dict(Counter(r['label_score'] for r in out)),
    'labels_md':dict(Counter(r['label_md'] for r in out)),
    'label_changes_vs_md':sum(r['label_changed_vs_md'] for r in out),
    'target_scope':dict(Counter(r['target_scope'] for r in out)),
    'clusters':[]
}
for c in clusters:
    sub=[r for r in out if r['cluster_num']==c]
    summary['clusters'].append({
        'cluster_num':c,
        'cluster':sub[0]['cluster'],
        'n':len(sub),
        'avg_score':round(sum(r['score'] for r in sub)/len(sub),4),
        'median_score':round(statistics.median(r['score'] for r in sub),4),
        'positive':sum(r['label_score']=='positivo' for r in sub),
        'neutral':sum(r['label_score']=='neutro' for r in sub),
        'negative':sum(r['label_score']=='negativo' for r in sub),
        'direct':sum(r['target_scope']=='diretto' for r in sub),
        'mixed':sum(r['target_scope']=='misto' for r in sub),
        'indirect':sum(r['target_scope']=='indiretto' for r in sub),
    })
(base/'tmp/enel_sentiment_v1_rows.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
(base/'tmp/enel_sentiment_v1_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
