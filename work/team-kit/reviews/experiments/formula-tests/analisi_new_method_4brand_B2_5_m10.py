#!/usr/bin/env python3
import math
import re
from pathlib import Path
from collections import defaultdict

FILES = {
    'Octopus': Path('data/clustered/octopus_commenti_master_backup_per_cluster.md'),
    'Enel': Path('data/clustered/commenti_enel_cluster.md'),
    'Plenitude': Path('data/clustered/plenitude_commenti_cluster.md'),
    'Sorgenia': Path('data/clustered/sorgenia_commenti_cluster.md'),
}

ALPHA = {
    'Tariffe e risparmio': 0.30,
    'Assistenza e cambio tariffa': 0.30,
    'App, bolletta e digitale': 0.15,
    'Attivazione e cambio fornitore': 0.15,
    'Reputazione e trasparenza': 0.10,
}

CLUSTER_TO_THEME = {
    1: 'Tariffe e risparmio',
    2: 'Assistenza e cambio tariffa',
    3: 'App, bolletta e digitale',
    4: 'Attivazione e cambio fornitore',
    5: 'Reputazione e trasparenza',
}

S_MAP = {'positivo': 1.0, 'neutro': 0.0, 'negativo': -1.0}

# Metodo corrente
B = 2.5
M = 10.0
R_DEFAULT = 0.80

# Parser con sentiment etichettato (Enel/Plenitude/Sorgenia)
cluster_re = re.compile(r'^###\s+Cluster\s+(\d+)')
sent_re = re.compile(r'^-\s+Sentiment:\s+(positivo|negativo|neutro)\s*$', re.I)
start_re = re.compile(r'^\*\*Commento\*\*')
next_comment_re = re.compile(r'^####\s+Commento\s+\d+\.\d+')

# Parser Octopus (senza etichetta sentiment in quel formato)
sec_re = re.compile(r'^##\s+(.+?)\s*\((\d+)\)')
item_re = re.compile(r'^\d+\. \*\*(.*?)\*\*.*$')

POS = {
    'ottimo':1.0,'ottima':1.0,'ottimi':1.0,'ottime':1.0,'benissimo':1.2,'bene':0.7,
    'consigliato':0.8,'consigliare':0.8,'consiglio':0.7,'impeccabile':1.1,'rapida':0.7,
    'rapido':0.7,'veloce':0.7,'chiara':0.6,'trasparente':0.7,'onesto':0.8,'onesta':0.8,
    'oneste':0.8,'risparmio':0.8,'risparmiare':0.8,'bassi':0.6,'inferiori':0.5,
    'conveniente':0.6,'perfetto':1.1,'perfetta':1.1,'disponibili':0.6,'soddisfatto':1.0,
    'migliore':0.8,'nessun problema':1.0,'mai avuto problemi':1.1,'senza sorprese':0.8,
    'senza penali':0.8,'gratis':0.7,
}

NEG = {
    'brutta esperienza':1.4,'errore':0.8,'errata':0.9,'conciliazione':1.4,
    'non risposto':1.0,'non mi hanno mai risposto':1.2,'non il massimo':0.9,
    'dubitato':0.6,'difficile da pensare':0.5,'spam':0.9,'fregarti':1.2,
    'problema':0.7,'problemi':0.7,'più alta':0.5,"non hanno un'app":0.4,
}


def parse_labeled(path: Path):
    lines = path.read_text(encoding='utf-8').splitlines()
    rows = []
    cluster = None
    sentiment = None
    collect = False
    buf = []

    def flush():
        nonlocal collect, buf
        txt = ' '.join(x.strip('> ').strip() for x in buf if x.strip().startswith('>'))
        if txt and cluster and sentiment:
            rows.append({'theme': CLUSTER_TO_THEME[cluster], 'sentiment': sentiment, 'comment': txt})
        collect = False
        buf = []

    for line in lines:
        cm = cluster_re.match(line.strip())
        if cm:
            if collect:
                flush()
            cluster = int(cm.group(1))
            sentiment = None
            continue

        sm = sent_re.match(line.strip())
        if sm:
            sentiment = sm.group(1).lower()
            continue

        if start_re.match(line.strip()):
            if collect:
                flush()
            collect = True
            buf = []
            continue

        if collect and (next_comment_re.match(line.strip()) or cluster_re.match(line.strip())):
            flush()

        if collect:
            buf.append(line)

    if collect:
        flush()

    return rows


def parse_octopus(path: Path):
    lines = path.read_text(encoding='utf-8').splitlines()
    rows = []
    current = None

    for i, line in enumerate(lines):
        sec = sec_re.match(line.strip())
        if sec:
            current = sec.group(1).strip()
            continue

        if current and item_re.match(line.strip()):
            comment = ''
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    j += 1
                    continue
                if nxt.startswith('   '):
                    comment = nxt.strip()
                break

            if comment:
                theme = 'Reputazione e trasparenza' if current.lower().startswith('altro / brand / trasparenza') else current
                rows.append({'theme': theme, 'comment': comment})

    return rows


def sentiment_octopus(text: str) -> float:
    t = text.lower()
    score = 0.0
    for k, v in POS.items():
        if k in t:
            score += v
    for k, v in NEG.items():
        if k in t:
            score -= v
    return math.tanh(score / 2.2)


def quality_score(text: str) -> float:
    t = text.lower()
    d1 = 1 if any(x in t for x in [
        'sono con', 'mi trovo', 'ho cambiato', 'sono passato', 'passato a', 'esperienza', 'cliente', 'da anni', 'da due anni', 'da un anno'
    ]) else 0
    d2 = 1 if re.search(r'\d+\s*(€|eur|kwh|kw/h|%|anni|mesi|giorni|ore)', t) or any(x in t for x in [
        'whatsapp', 'email', 'bollett', 'tariff', 'offerta', 'app', 'sito', 'portale', 'conciliazione', 'voltura'
    ]) else 0
    d3 = 1 if any(x in t for x in [
        'problema', 'risolto', 'mai avuto', 'non risponde', 'risposto', 'rimbor', 'attivato', 'staccato', 'conciliazione'
    ]) else 0
    d4 = 1 if any(x in t for x in [
        'consiglio', 'consigliato', 'cambia', 'non passate', 'evitate', 'conveniente', 'sconsiglio', 'vale la pena'
    ]) else 0
    return (d1 + d2 + d3 + d4) / 4.0


def compute(rows, labeled=True):
    by = defaultdict(list)

    for r in rows:
        s = S_MAP[r['sentiment']] if labeled else sentiment_octopus(r['comment'])
        q = quality_score(r['comment'])
        rr = R_DEFAULT
        w = 0.35 + 0.45 * q + 0.20 * rr
        by[r['theme']].append({'s': s, 'q': q, 'w': w})

    ordered = list(ALPHA.keys())
    result = {}

    for theme in ordered:
        arr = by[theme]
        n = len(arr)
        sw = sum(x['w'] for x in arr)
        mu = sum(x['w'] * x['s'] for x in arr) / sw if sw else 0.0

        bonus_raw = 2.5 + 2.5 * mu
        lam = n / (n + M) if n else 0.0
        bonus = lam * bonus_raw + (1 - lam) * B if n else B
        score = 5 + bonus

        result[theme] = {
            'n': n,
            'mu': mu,
            'bonus_raw': bonus_raw,
            'lambda': lam,
            'score': score,
            'pos': sum(1 for x in arr if x['s'] > 0.15),
            'neu': sum(1 for x in arr if -0.15 <= x['s'] <= 0.15),
            'neg': sum(1 for x in arr if x['s'] < -0.15),
        }

    overall_raw = sum(ALPHA[k] * (5 + result[k]['bonus_raw']) for k in ordered)
    overall = sum(ALPHA[k] * result[k]['score'] for k in ordered)
    return result, overall_raw, overall


def main():
    print(f'PARAMS B={B} M={M} R_DEFAULT={R_DEFAULT}')
    print('')
    for brand in ['Sorgenia', 'Plenitude', 'Enel', 'Octopus']:
        if brand == 'Octopus':
            rows = parse_octopus(FILES[brand])
            result, raw_overall, overall = compute(rows, labeled=False)
        else:
            rows = parse_labeled(FILES[brand])
            result, raw_overall, overall = compute(rows, labeled=True)

        print(f'{brand.upper()} comments={len(rows)} overall_raw={raw_overall:.2f} overall={overall:.2f}')
        for theme in ALPHA:
            d = result[theme]
            print(
                f"{theme}|n={d['n']}|mu={d['mu']:.3f}|bonus_raw={d['bonus_raw']:.2f}|"
                f"lambda={d['lambda']:.3f}|score={d['score']:.2f}|pos/neu/neg={d['pos']}/{d['neu']}/{d['neg']}"
            )
        print('')


if __name__ == '__main__':
    main()
