from pathlib import Path
from collections import Counter, defaultdict
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import json, re, statistics, math

BASE = Path('/Users/emanuele.sorgona/Desktop/reviews')
COMBINED_OUT = BASE / 'runs/_combined/scoring'
SENTIMENT_OUT = {
    'Sorgenia': BASE / 'runs/sorgenia/sentiment',
    'Plenitude': BASE / 'runs/plenitude/sentiment',
}
TMP = BASE / 'tmp'
R_DEFAULT = 0.80
M = 10
B = 2.5
ALPHA = {
    'Tariffe e risparmio': 0.30,
    'Assistenza e cambio tariffa': 0.30,
    'App, bolletta e digitale': 0.15,
    'Attivazione e cambio fornitore': 0.15,
    'Reputazione e trasparenza': 0.10,
}

SCORE_FILLS = {
    'positive_strong': '63BE7B',
    'positive': 'C6EFCE',
    'neutral': 'FFF2CC',
    'negative': 'F8CBAD',
    'negative_strong': 'F8696B',
    'excluded': 'D9D9D9',
}
HEADER_FILL = '1F4E78'
HEADER_FONT = 'FFFFFF'
THIN = Side(style='thin', color='D9E2F3')


def label(score):
    if score is None:
        return 'escluso'
    return 'positivo' if score > 0.15 else 'negativo' if score < -0.15 else 'neutro'


def band(score):
    if score is None:
        return 'escluso'
    if score >= 0.85: return 'positivo molto forte'
    if score >= 0.70: return 'positivo forte'
    if score >= 0.50: return 'positivo moderato/forte'
    if score >= 0.30: return 'positivo moderato'
    if score > 0.15: return 'positivo lieve'
    if score >= -0.15: return 'neutro/borderline'
    if score >= -0.40: return 'negativo lieve/moderato'
    if score >= -0.70: return 'negativo forte'
    return 'negativo molto forte'


def score_fill(score):
    if score is None:
        return SCORE_FILLS['excluded']
    if score >= 0.60:
        return SCORE_FILLS['positive_strong']
    if score > 0.15:
        return SCORE_FILLS['positive']
    if score >= -0.15:
        return SCORE_FILLS['neutral']
    if score >= -0.60:
        return SCORE_FILLS['negative']
    return SCORE_FILLS['negative_strong']


def quality_score(text):
    t = (text or '').lower()
    d1 = 1 if any(x in t for x in [
        'sono con', 'sono in ', 'ho ', 'mi trovo', 'ho cambiato', 'sono passato', 'passato a',
        'esperienza', 'cliente', 'da anni', 'da due anni', 'da un anno', 'ce l\'ho', 'ero ', 'io ',
        'mia madre', 'mia moglie', 'abbiamo', 'vivo', 'contratto', 'bolletta', 'fattura'
    ]) else 0
    d2 = 1 if re.search(r'\d+\s*(€|eur|euro|kwh|kw/h|kw|%|anni|mesi|giorni|ore|smc|mc|cent|centesimi|metri cubi)', t) or any(x in t for x in [
        'whatsapp','email','bollett','tariff','offerta','app','sito','portale','conciliazione','voltura',
        'fattura','rid','pec','pod','pdr','call center','fibra','modem','contatore','prezzo','costo',
        'rateizzazione','diffida','sollecito','area personale','area riservata','allaccio','attivazione'
    ]) else 0
    d3 = 1 if any(x in t for x in [
        'problema','risolto','mai avuto','non risponde','non hanno risposto','risposto','rimbor','attivato',
        'staccato','conciliazione','pagato','pagare','ricevuto','arrivata','arrivato','passaggio','cambiato',
        'scappato','scappa','sconto','denuncia','sanzion','aumento','storno','disattivato','bloccato',
        'cessata','diffida','rateizz','attendo','aspetto','non riesco','non funziona'
    ]) else 0
    d4 = 1 if any(x in t for x in [
        'consiglio','consigliato','cambia','cambiare','scappa','state lontani','non passate','evitate','conveniente',
        'sconsiglio','vale la pena','attenta','attenzione','controllate','guardare','chiedo','vorrei sapere','cosa fare',
        'come fare','mi date dei consigli','aiutare','aiuto','qualcuno sa','ognuno è libero'
    ]) else 0
    return (d1+d2+d3+d4)/4, (d1,d2,d3,d4)


def compute_weight(q, r=R_DEFAULT):
    return 0.35 + 0.45*q + 0.20*r


SORGENIA_ANN = {
    '1.1': (-0.75, 'diretto', 'bolletta molto alta', '500 euro al mese luce+gas per persona sola: costo percepito come grave'),
    '1.2': (0.85, 'diretto', 'prezzo + customer care + fiducia', 'prezzi dettagliati competitivi, minori costi, customer care e nessun problema'),
    '1.3': (-0.55, 'diretto', 'app ok ma prezzi alti', 'app e bollette positive, ma prezzi molto alti e abbandono del fornitore'),
    '1.4': (0.70, 'diretto', 'esperienza lunga positiva', 'anni con Sorgenia, buona app e tariffe, meglio del precedente fornitore'),
    '1.5': (-0.75, 'diretto', 'costo doppio vs competitor', 'passaggio a Octopus con spesa descritta come quasi dimezzata'),
    '2.1': (-0.55, 'diretto', 'problema fornitura/potenza', 'contratto 6 kW ma contatore salta con condizionatore e carichi normali'),
    '2.2': (0.90, 'diretto', 'assistenza eccellente', 'sei mesi molto positivi, assistenza eccezionale, informazioni chiare e raccomandazione'),
    '3.1': (0.75, 'diretto', 'chiarezza bollette/app', 'sempre trovato bene, costi chiari in bolletta e app funzionante'),
    '3.2': (0.90, 'diretto', 'esperienza lunga completa', 'anni senza problemi, app buona, bonus riconosciuto e assistenza efficace su lettura'),
    '3.3': (0.55, 'diretto', 'app positiva con caveat', 'nessun problema e app 9/10, lasciata solo per promo scaduta'),
    '3.4': (0.80, 'diretto', 'app/assistenza top', '5-6 anni senza problemi, app e assistenza al top; lasciata solo per tariffa migliore'),
    '4.1': (0.75, 'diretto', 'switch positivo', 'passaggio da precedente fornitore e giudizio molto buono per anni'),
    '4.2': (0.70, 'diretto', 'attivazione senza frizioni', 'attivazione completata senza chiamate, zero problemi e confronto positivo'),
    '4.3': (0.75, 'diretto', 'attivazione rapida + tariffa', 'prezzo fisso 24 mesi, attivazione rapida e dettagli su costi/voltura'),
    '4.4': (0.45, 'diretto', 'raccomandazione con cambio tariffario', 'avuta per anni e consigliata, ma abbandonata per offerta piu conveniente'),
    '5.1': (0.40, 'diretto', 'positivo breve', 'finora tutto ok: giudizio netto ma poco dettagliato'),
    '5.2': (0.90, 'diretto', 'serieta e affidabilita', 'societa molto seria, contratto rispettato, risparmio, sconto fedelta e nessun problema'),
}

PLENITUDE_OVERRIDES = {
    '1.3': (-0.30, 'diretto', 'pagamento alto ma domanda RID', 'dice di pagare parecchio con Plenitude, poi chiede consiglio sul RID: negativo moderato non estremo'),
    '1.6': (None, 'escluso', 'riferimento a wattene.it', 'commento escluso per riferimento a wattene.it'),
    '1.8': (-0.10, 'diretto', 'domanda su bolletta', 'chiede parere su prima bolletta: dubbio lieve senza accusa esplicita'),
    '2.18': (0.00, 'indiretto', 'domanda fibra fuori target', 'chiede operatori fibra e cita mancata copertura: nessun giudizio su servizio Plenitude'),
    '1.10': (-0.55, 'diretto', 'sarcasmo su ricarica/prezzo', 'commento ironico: divertimento usato in senso negativo per costo ricarica'),
    '1.22': (-0.20, 'diretto', 'dubbio su costo dopo contatore', 'chiede quanto ha pagato e segnala altra bolletta in arrivo: lieve negativo'),
    '3.9': (0.20, 'diretto', 'fibra avvio positivo con caveat', 'installazione veloce e servizio appena avviato; nota qualche confronto tecnico'),
    '3.10': (-0.65, 'diretto', 'assistenza non risolutiva', 'molte PEC/messaggi e telefonate senza esito per una conoscente'),
    '3.20': (0.00, 'diretto', 'richiesta assistenza', 'messaggio di contatto in attesa di risposta senza giudizio'),
    '3.33': (-0.25, 'diretto', 'rimodulazione prezzo app', 'nota rimodulazione prezzi osservata dopo download app: critica lieve/moderata'),
    '3.34': (-0.15, 'diretto', 'prezzo ricarica alto', 'nota prezzo di ricarica 0,631: borderline negativo'),
    '3.36': (-0.05, 'misto', 'migrazione/modem Iliad', 'problema operativo legato anche a Iliad, senza accusa forte a Plenitude'),
    '4.11': (0.00, 'diretto', 'domanda pre-attivazione', 'utente valuta nuova installazione e chiede chiarimenti: informativo'),
    '4.17': (-0.10, 'diretto', 'timore da reputazione', 'passata a Eni ma preoccupata leggendo commenti: ansia reputazionale, non esperienza diretta'),
    '5.9': (0.00, 'diretto', 'domanda lettura contatore', 'domanda su lettura gas senza giudizio diretto'),
    '5.10': (-0.20, 'diretto', 'sospetto consulente/offerta', 'chiede verifica su contatto locale: sospetto lieve ma non confermato'),
    '5.18': (-0.25, 'diretto', 'prezzo futuro poco competitivo', 'attiva utenza ma prevede di cambiare dopo 12 mesi per prezzi non convenienti'),
}


def contains_any(t, words):
    return any(w in t for w in words)


def annotate_sorgenia(rows):
    out = []
    for r in rows:
        score, target, pattern, reason = SORGENIA_ANN[r['id']]
        out.append(build_row(r, 'Sorgenia', score, target, pattern, reason, False))
    return out


def plenitude_rule(r):
    text = r['commento'] or ''
    t = text.lower()
    if 'wattene' in t:
        return None, 'escluso', 'riferimento a wattene.it', 'commento escluso per riferimento a wattene.it', True
    if r['id'] in PLENITUDE_OVERRIDES:
        score, target, pattern, reason = PLENITUDE_OVERRIDES[r['id']]
        return score, target, pattern, reason, score is None

    target = 'diretto'
    if contains_any(t, ['italgas', 'distributore', 'areti', 'unareti', 'iliad', 'skywifi', 'tim ', 'vodafone', 'fastweb']):
        target = 'misto'

    checks = [
        (-0.95, 'utenza bloccata/impatto grave', ['senza luce', 'senza corrente', 'senza fornitura', 'tolto il gas', 'bambina piccola', 'ammalata', 'attività bloccata', 'attivita bloccata', 'non posso lavorare', 'senza riscaldamento']),
        (-0.92, 'truffa/denuncia/privacy/molestie', ['truffa', 'truffatrice', 'denuncia', 'polizia postale', 'molestie telefoniche', 'stalker', 'violazione', 'manomettono', 'diffida formale']),
        (-0.88, 'sanzioni/pratiche scorrette', ['antitrust', 'sanzioni', 'pratiche aggressive', 'arbitrariamente cessato', 'non a norma di legge']),
        (-0.85, 'servizio pessimo/vergogna', ['vergogna', 'vergognosi', 'vergognosa', 'scandalosi', 'fate schifo', 'schifo', 'schifezza', 'merde', 'disgusto', 'terribile', 'pessima', 'pessimo', 'allucinante']),
        (-0.82, 'installazione o pratica pagata non completata', ['pagato un climatizzatore', 'neanche l ombra', 'caldaia', 'fotovoltaico', 'wallbox', 'pannelli', 'pacchi batteria', 'aspetto ancora l’attivazione', 'aspetto ancora l\'attivazione', 'allaccio dell\'impianto']),
        (-0.80, 'assistenza inesistente o PEC ignorate', ['assistenza inesistente', 'servizio clienti inesistente', 'non rispondete nemmeno alle pec', 'non rispondono alle pec', 'nessuno riesce a risolvere', 'servizio clienti fa pena', 'non risponde nessuno']),
        (-0.78, 'operatori maleducati/arroganti', ['arroganti', 'maleducati', 'cafone', 'scortese', 'incompetente', 'incompetenti', 'supponente']),
        (-0.75, 'bolletta altissima/incubo', ['bollette allucinante', 'bollette allucinanti', 'bollette enormi', 'bollette altissime', 'bolletta altissima', 'incubo', 'sassata', 'carissimi', 'i più cari', 'i piu cari', 'triplicano', 'triplicati', 'aumentati di più', 'aumentato in modo pazzesco', 'bolletta assurda']),
        (-0.72, 'disdetta/voltura/subentro bloccati', ['un mese per cessare', 'chiudere il contratto', 'disdire un contratto', 'voltura', 'subentro', 'attivazione gas aperta', 'allaccio gas', 'allaccio di gas', 'richiesta di attivazione', 'pratica gas in sospeso', 'recesso', 'non mi avete ancora confermato', 'regalo promesso', 'macchina del caffè']),
        (-0.70, 'solleciti/rateizzazione/diffide', ['recupero crediti', 'solleciti di pagamento', 'intimazioni', 'diffide', 'rateizzazione', 'rateizzare', 'non avete accettato']),
        (-0.68, 'chiamate spam/call center insistenti', ['telefonate indesiderate', 'call center mi stanno', 'bombardato da chiamare spam', 'bombardato da chiamate', '200 esima telefonata', 'chiamate spam', 'mi chiamate', 'mi contattano']),
        (-0.68, 'sarcasmo negativo/complimenti ironici', ['complimenti per l’aggiornamento', "complimenti per l'aggiornamento", 'bravi! continuate', 'che divertimento', 'grazie a plenitude']),
        (-0.65, 'accesso app/sito bloccato', ['non riesco più ad accedere', 'non riesco piu ad accedere', 'non riesco più ad entrare', 'non riesco piu ad entrare', 'non riesco ad accedere', 'area riservata', 'area personale', 'non si riesce ad accedere', 'applicazione', 'app ', 'sito web', 'portale']),
        (-0.62, 'bolletta/fatturazione errata', ['fatturando in stima', 'addebbitato', 'addebitato', 'consumi presunti', 'consumi sballati', 'fattura', 'bolletta da 800', 'bolletta da 45', 'bolletta luce 40 mq', 'ultima bolletta', 'non ricevo le bollette', 'non ricevo le bollette via email', 'mi fate pagare', 'esagerata', '90€ di consumi', '90 euro di consumi', '120,00', 'si prendono la bellezza']),
        (-0.60, 'cambio operatore/scappa', ['state lontani', 'non fate contratti', 'non comprate', 'cambiato operatore', 'appena cambio fornitore', 'si cambia', 'io tra poco cambio', 'cambierò fornitore', 'cambiero fornitore', 'scappate', 'lasciate stare']),
        (-0.55, 'prezzo alto/confronto negativo', ['prezzo alto', 'pagare parecchio', 'pagavo una tariffa alta', 'costa', 'aumenti', 'aumento', '45 centesimi', '0,65', '0.65', '200 euro bolletta', '147 euro', '58,44', '12,25 €/kwh']),
        (-0.55, 'servizio/procedura inadeguata', ['inadeguatezza', 'servizio telefonico', 'fila pazzesca', 'procedure', 'vi ho contattati 1 mese fa', 'non è mai arrivato', 'non e mai arrivato', 'disservizio', 'autolettura', 'non era necessario comunicarvi']),
        (-0.45, 'problema non risolto', ['problema', 'problemi', 'ticket', 'reclamo', 'attendo risposte', 'attendo risposta', 'aspetto ancora', 'non funziona', 'bloccato', 'sconcertato', 'ridicoli']),
    ]
    matched = []
    score = 0.0
    pattern = 'neutro/informativo'
    reason = 'nessun giudizio netto verso Plenitude'
    for candidate, pat, terms in checks:
        if contains_any(t, terms):
            matched.append((candidate, pat))
            if candidate < score:
                score = candidate
                pattern = pat
    if matched:
        reason = pattern + ': segnali testuali diretti nel commento'
        if target == 'misto' and score < -0.75:
            score = max(score, -0.75)
            reason += '; intensita ridotta per responsabilita mista'
        return score, target, pattern, reason, False

    positive_checks = [
        (0.55, 'positivo operativo', ['velocemente', 'installato', 'soddisfatto', 'ottimo', 'ottima', 'bene tutto', 'funzionava bene tutto']),
        (0.35, 'positivo lieve', ['buona esperienza', 'consapevolezza positiva']),
    ]
    for candidate, pat, terms in positive_checks:
        if contains_any(t, terms):
            return candidate, target, pat, pat + ': segnale positivo senza criticita gravi', False

    if '?' in text or contains_any(t, ['qualcuno sa', 'cosa ne pensate', 'come posso fare', 'vorrei sapere', 'chiedo']):
        return 0.0, target, 'domanda informativa', 'domanda o richiesta di aiuto senza giudizio netto', False
    return 0.0, target, 'neutro/informativo', 'nessun giudizio netto verso Plenitude', False


def annotate_plenitude(rows):
    out = []
    for r in rows:
        score, target, pattern, reason, excluded = plenitude_rule(r)
        out.append(build_row(r, 'Plenitude', score, target, pattern, reason, excluded))
    return out


def build_row(r, brand, score, target, pattern, reason, excluded=False):
    q, ds = quality_score(r.get('commento', ''))
    w = None if excluded else compute_weight(q, R_DEFAULT)
    lbl = label(score)
    changed = (r.get('label_md') != lbl) if not excluded else True
    review_priority = 'bassa'
    if excluded or changed or target != 'diretto' or (score is not None and abs(score) >= 0.70):
        review_priority = 'alta' if excluded or (score is not None and abs(score) >= 0.70) or changed else 'media'
    return {
        **r,
        'fornitore': brand,
        'excluded': excluded,
        'score': None if score is None else round(float(score), 2),
        'label_score': lbl,
        'band': band(score),
        'target_scope': target,
        'pattern': pattern,
        'motivazione': reason,
        'q_i': None if excluded else q,
        'd_flags': '' if excluded else ''.join(map(str, ds)),
        'r_i': None if excluded else R_DEFAULT,
        'w_i': None if excluded else w,
        'label_changed_vs_md': changed,
        'review_priority': review_priority,
    }


def summarize_sentiment(rows):
    valid = [r for r in rows if not r['excluded']]
    excluded = [r for r in rows if r['excluded']]
    summary = {
        'n_total': len(rows),
        'n_included': len(valid),
        'n_excluded': len(excluded),
        'excluded_ids': [{'id': r['id'], 'reason': r['motivazione']} for r in excluded],
        'avg_score': round(sum(r['score'] for r in valid)/len(valid), 4) if valid else 0,
        'median_score': round(statistics.median(r['score'] for r in valid), 4) if valid else 0,
        'labels_score': dict(Counter(r['label_score'] for r in valid)),
        'labels_md': dict(Counter(r['label_md'] for r in rows)),
        'label_changes_vs_md': sum(r['label_changed_vs_md'] for r in rows),
        'target_scope': dict(Counter(r['target_scope'] for r in valid)),
        'clusters': [],
    }
    for cluster in ALPHA:
        sub = [r for r in valid if r['cluster'] == cluster]
        if not sub:
            continue
        summary['clusters'].append({
            'cluster': cluster,
            'n': len(sub),
            'avg_score': round(sum(r['score'] for r in sub)/len(sub), 4),
            'median_score': round(statistics.median(r['score'] for r in sub), 4),
            'positive': sum(r['label_score'] == 'positivo' for r in sub),
            'neutral': sum(r['label_score'] == 'neutro' for r in sub),
            'negative': sum(r['label_score'] == 'negativo' for r in sub),
            'direct': sum(r['target_scope'] == 'diretto' for r in sub),
            'mixed': sum(r['target_scope'] == 'misto' for r in sub),
            'indirect': sum(r['target_scope'] == 'indiretto' for r in sub),
        })
    return summary


def compute_final(rows):
    valid = [r for r in rows if not r['excluded']]
    by = defaultdict(list)
    for r in valid:
        by[r['cluster']].append(r)
    clusters = {}
    for cluster in ALPHA:
        arr = by.get(cluster, [])
        n = len(arr)
        sw = sum(x['w_i'] for x in arr)
        mu = sum(x['w_i'] * x['score'] for x in arr) / sw if sw else 0.0
        avg_s = sum(x['score'] for x in arr) / n if n else 0.0
        avg_q = sum(x['q_i'] for x in arr) / n if n else 0.0
        avg_w = sum(x['w_i'] for x in arr) / n if n else 0.0
        bonus_raw = 2.5 + 2.5 * mu
        lam = n / (n + M) if n else 0.0
        bonus = lam * bonus_raw + (1 - lam) * B if n else B
        score = 5 + bonus
        clusters[cluster] = {
            'n': n,
            'pos': sum(1 for x in arr if x['score'] > 0.15),
            'neu': sum(1 for x in arr if -0.15 <= x['score'] <= 0.15),
            'neg': sum(1 for x in arr if x['score'] < -0.15),
            'avg_s': avg_s,
            'mu': mu,
            'avg_q': avg_q,
            'avg_w': avg_w,
            'bonus_raw': bonus_raw,
            'lambda': lam,
            'bonus': bonus,
            'score': score,
        }
    overall = sum(ALPHA[k] * clusters[k]['score'] for k in ALPHA)
    raw_overall = sum(ALPHA[k] * (5 + clusters[k]['bonus_raw']) for k in ALPHA)
    return {
        'included': len(valid),
        'excluded': [r for r in rows if r['excluded']],
        'avg_s': sum(r['score'] for r in valid) / len(valid) if valid else 0.0,
        'avg_q': sum(r['q_i'] for r in valid) / len(valid) if valid else 0.0,
        'clusters': clusters,
        'raw_overall': raw_overall,
        'overall': overall,
    }


def write_workbook(rows, summary, path, sheet_name):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    headers = [
        'id','fornitore','cluster','score','label_score','commento','motivazione','pattern','band',
        'target_scope','q_i','r_i','w_i','review_priority','excluded','label_md','label_changed_vs_md',
        'social','autore','data_indicata','fonte','riga_excel','d_flags'
    ]
    ws.append(headers)
    for c, h in enumerate(headers, 1):
        cell = ws.cell(1, c)
        cell.fill = PatternFill('solid', fgColor=HEADER_FILL)
        cell.font = Font(bold=True, color=HEADER_FONT)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for r in rows:
        ws.append([r.get(h) for h in headers])
        row_idx = ws.max_row
        fill = PatternFill('solid', fgColor=score_fill(r['score']))
        for col in [4,5,6,7,8,9,10,14,15]:
            ws.cell(row_idx, col).fill = fill
        if r['excluded']:
            for col in range(1, len(headers)+1):
                ws.cell(row_idx, col).font = Font(color='666666', italic=True)
        ws.cell(row_idx, 4).font = Font(bold=True)
    for row in ws.iter_rows():
        for cell in row:
            cell.border = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
            cell.alignment = Alignment(vertical='top', wrap_text=True)
    widths = {
        1: 8, 2: 12, 3: 28, 4: 10, 5: 12, 6: 72, 7: 48, 8: 30, 9: 24,
        10: 14, 11: 8, 12: 8, 13: 8, 14: 14, 15: 10, 16: 12, 17: 14,
        18: 14, 19: 22, 20: 14, 21: 36, 22: 10, 23: 8,
    }
    for col, width in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions

    s = wb.create_sheet('summary')
    s.append(['metrica','valore'])
    for c in s[1]:
        c.fill = PatternFill('solid', fgColor=HEADER_FILL)
        c.font = Font(bold=True, color=HEADER_FONT)
    for key in ['n_total','n_included','n_excluded','avg_score','median_score','label_changes_vs_md']:
        s.append([key, summary[key]])
    s.append(['labels_score', json.dumps(summary['labels_score'], ensure_ascii=False)])
    s.append(['target_scope', json.dumps(summary['target_scope'], ensure_ascii=False)])
    s.append([])
    s.append(['cluster','n','avg_score','median_score','positive','neutral','negative','direct','mixed','indirect'])
    for c in s[s.max_row]:
        c.fill = PatternFill('solid', fgColor='D9EAF7')
        c.font = Font(bold=True)
    for c in summary['clusters']:
        s.append([c['cluster'], c['n'], c['avg_score'], c['median_score'], c['positive'], c['neutral'], c['negative'], c['direct'], c['mixed'], c['indirect']])
    for col in range(1, 11):
        s.column_dimensions[get_column_letter(col)].width = 24
    wb.save(path)


def write_report(brand, rows, summary, final, path):
    lines = []
    lines.append(f'# Analisi sentiment {brand} - v1')
    lines.append('')
    lines.append('## Metodo')
    lines.append('- Sentiment assegnato secondo `instructions/linee_guida_sentiment_fornitori.md`.')
    lines.append('- Commenti con riferimento a `wattene.it` esclusi prima del calcolo.')
    lines.append('- `q_i` calcolato con indicatori binari operativi; `r_i = 0.80` perché nei dati non c\'è una data affidabile uniforme per ogni commento.')
    lines.append('- Punteggio finale calcolato con `instructions/metodo_punteggio_commenti_operativo.md`, senza modificare formula o pesi cluster.')
    if brand == 'Plenitude':
        lines.append('- Per questo batch sono state aggiunte alle linee guida regole generali su app/account bloccati, telemarketing/molestie, installazioni pagate non completate e sarcasmo negativo.')
    lines.append('')
    lines.append('## Sintesi sentiment')
    lines.append(f"- Commenti totali: {summary['n_total']}")
    lines.append(f"- Commenti inclusi: {summary['n_included']}")
    lines.append(f"- Commenti esclusi: {summary['n_excluded']}")
    if summary['excluded_ids']:
        lines.append('- Esclusi: ' + ', '.join(f"{x['id']} ({x['reason']})" for x in summary['excluded_ids']))
    lines.append(f"- Media semplice sentiment: {summary['avg_score']:.3f}")
    lines.append(f"- Mediana sentiment: {summary['median_score']:.3f}")
    lines.append(f"- Distribuzione label: {summary['labels_score']}")
    lines.append('')
    lines.append('## Cluster sentiment')
    lines.append('| Cluster | n | Pos | Neu | Neg | Media s_i | Mediana s_i |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|')
    by_cluster = {c['cluster']: c for c in summary['clusters']}
    for cluster in ALPHA:
        c = by_cluster.get(cluster)
        if not c:
            continue
        lines.append(f"| {cluster} | {c['n']} | {c['positive']} | {c['neutral']} | {c['negative']} | {c['avg_score']:.3f} | {c['median_score']:.3f} |")
    lines.append('')
    lines.append('## Punteggio finale')
    lines.append(f"- Overall finale: **{final['overall']:.3f}/10**")
    lines.append(f"- Overall raw senza robustezza: {final['raw_overall']:.3f}/10")
    lines.append(f"- Media `s_i`: {final['avg_s']:.3f}")
    lines.append(f"- Media `q_i`: {final['avg_q']:.3f}")
    lines.append('')
    lines.append('| Cluster | Peso | n | Pos/Neu/Neg | mu pesata | lambda | Score cluster |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|')
    for cluster in ALPHA:
        c = final['clusters'][cluster]
        lines.append(f"| {cluster} | {ALPHA[cluster]:.2f} | {c['n']} | {c['pos']}/{c['neu']}/{c['neg']} | {c['mu']:.3f} | {c['lambda']:.3f} | {c['score']:.3f} |")
    lines.append('')
    lines.append('## Note QA')
    lines.append('- I casi con label diversa dal markdown originale sono marcati in Excel con `label_changed_vs_md = TRUE`.')
    lines.append('- I casi estremi, misti o esclusi sono marcati con `review_priority = alta` per controllo rapido.')
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def load_rows(name):
    return json.loads((TMP / f'{name}_comments_parsed.json').read_text(encoding='utf-8'))


def main():
    COMBINED_OUT.mkdir(parents=True, exist_ok=True)
    for path in SENTIMENT_OUT.values():
        path.mkdir(parents=True, exist_ok=True)

    sorgenia_rows = annotate_sorgenia(load_rows('sorgenia'))
    plenitude_rows = annotate_plenitude(load_rows('plenitude'))

    datasets = {
        'Sorgenia': sorgenia_rows,
        'Plenitude': plenitude_rows,
    }
    final_results = {}
    for brand, rows in datasets.items():
        summary = summarize_sentiment(rows)
        final = compute_final(rows)
        final_results[brand] = {
            'rows': summary['n_included'],
            'excluded': [{'id': r['id'], 'reason': r['motivazione']} for r in final['excluded']],
            'avg_s': final['avg_s'],
            'avg_q': final['avg_q'],
            'raw_overall': final['raw_overall'],
            'overall': final['overall'],
            'clusters': final['clusters'],
            'sentiment_summary': summary,
        }
        rows_json = TMP / f'{brand.lower()}_sentiment_v1_rows.json'
        summary_json = TMP / f'{brand.lower()}_sentiment_v1_summary.json'
        rows_json.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
        summary_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
        write_workbook(rows, summary, SENTIMENT_OUT[brand] / f'{brand.lower()}_sentiment_scores_v1_readable.xlsx', f'review_{brand.lower()}_v1')
        write_report(brand, rows, summary, final, SENTIMENT_OUT[brand] / f'analisi_sentiment_{brand.lower()}_v1.md')

    old_path = COMBINED_OUT / 'punteggio_finale_octopus_enel_latest.json'
    combined = {}
    if old_path.exists():
        old = json.loads(old_path.read_text(encoding='utf-8'))
        for brand in ['Octopus','Enel']:
            if brand in old:
                combined[brand] = {
                    'rows': old[brand]['rows'],
                    'excluded': old[brand]['excluded'],
                    'avg_s': old[brand]['avg_s'],
                    'avg_q': old[brand]['avg_q'],
                    'raw_overall': old[brand]['raw_overall'],
                    'overall': old[brand]['overall'],
                    'clusters': old[brand]['clusters'],
                }
    combined.update(final_results)
    (COMBINED_OUT / 'punteggio_finale_4brand_latest.json').write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding='utf-8')

    lines = ['# Punteggio finale provider - ultimo calcolo', '']
    lines.append('| Provider | Commenti inclusi | Esclusi | Media s_i | Media q_i | Raw overall | Overall finale |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|')
    for brand, data in sorted(combined.items(), key=lambda kv: kv[1]['overall'], reverse=True):
        lines.append(f"| {brand} | {data['rows']} | {len(data['excluded'])} | {data['avg_s']:.3f} | {data['avg_q']:.3f} | {data['raw_overall']:.3f} | **{data['overall']:.3f}** |")
    lines.append('')
    lines.append('## Dettaglio Sorgenia e Plenitude')
    for brand in ['Sorgenia','Plenitude']:
        data = final_results[brand]
        lines.append('')
        lines.append(f'### {brand}')
        lines.append('| Cluster | n | Pos/Neu/Neg | mu pesata | Score |')
        lines.append('|---|---:|---:|---:|---:|')
        for cluster in ALPHA:
            c = data['clusters'][cluster]
            lines.append(f"| {cluster} | {c['n']} | {c['pos']}/{c['neu']}/{c['neg']} | {c['mu']:.3f} | {c['score']:.3f} |")
    lines.append('')
    lines.append('Nota: Octopus ed Enel sono riportati dal file `punteggio_finale_octopus_enel_latest.json`; Sorgenia e Plenitude sono calcolati in questa run v1.')
    (COMBINED_OUT / 'punteggio_finale_sorgenia_plenitude_v1.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    print(json.dumps({k: {'included': v['rows'], 'excluded': len(v['excluded']), 'overall': round(v['overall'], 4), 'avg_s': round(v['avg_s'], 4)} for k, v in final_results.items()}, ensure_ascii=False, indent=2))
    print('Wrote sentiment outputs to', SENTIMENT_OUT)
    print('Wrote combined scoring to', COMBINED_OUT)

if __name__ == '__main__':
    main()
