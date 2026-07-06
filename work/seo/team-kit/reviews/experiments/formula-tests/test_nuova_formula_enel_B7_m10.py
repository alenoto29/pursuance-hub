#!/usr/bin/env python3
import re
from pathlib import Path
from collections import defaultdict

INPUT = Path('data/clustered/commenti_enel_cluster.md')
B = 7.0
M = 10.0
R_DEFAULT = 0.80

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

S_MAP = {
    'positivo': 1.0,
    'neutro': 0.0,
    'negativo': -1.0,
}


def parse_comments(path: Path):
    lines = path.read_text(encoding='utf-8').splitlines()
    cluster = None
    sentiment = None
    collect = False
    comment_lines = []
    rows = []

    cluster_re = re.compile(r'^###\s+Cluster\s+(\d+)')
    sent_re = re.compile(r'^-\s+Sentiment:\s+(positivo|negativo|neutro)\s*$', re.I)
    start_re = re.compile(r'^\*\*Commento\*\*')
    next_comment_re = re.compile(r'^####\s+Commento\s+\d+\.\d+')

    def flush():
        nonlocal collect, comment_lines
        txt = ' '.join(x.strip('> ').strip() for x in comment_lines if x.strip().startswith('>'))
        if txt and cluster and sentiment:
            rows.append({'cluster': cluster, 'sentiment': sentiment, 'comment': txt})
        collect = False
        comment_lines = []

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
            comment_lines = []
            continue

        if collect and (next_comment_re.match(line.strip()) or cluster_re.match(line.strip())):
            flush()

        if collect:
            comment_lines.append(line)

    if collect:
        flush()

    return rows


def quality_score(text: str) -> float:
    t = text.lower()
    d1 = 1 if any(x in t for x in [
        'sono con', 'mi trovo', 'ho cambiato', 'sono passato', 'passato a', 'esperienza', 'cliente', 'da anni'
    ]) else 0
    d2 = 1 if re.search(r'\d+\s*(€|eur|kwh|kw/h|%|anni|mesi|giorni|ore)', t) or any(x in t for x in [
        'whatsapp', 'email', 'bollett', 'tariff', 'offerta', 'app', 'sito', 'portale', 'conciliazione'
    ]) else 0
    d3 = 1 if any(x in t for x in [
        'problema', 'risolto', 'mai avuto', 'non risponde', 'risposto', 'rimbor', 'attivato', 'staccato'
    ]) else 0
    d4 = 1 if any(x in t for x in [
        'consiglio', 'consigliato', 'cambia', 'non passate', 'evitate', 'conveniente', 'sconsiglio'
    ]) else 0
    return (d1 + d2 + d3 + d4) / 4.0


def run():
    rows = parse_comments(INPUT)
    by = defaultdict(list)

    for r in rows:
        theme = CLUSTER_TO_THEME[r['cluster']]
        s = S_MAP[r['sentiment']]
        q = quality_score(r['comment'])
        rr = R_DEFAULT
        w = 0.35 + 0.45 * q + 0.20 * rr
        by[theme].append({'s': s, 'q': q, 'r': rr, 'w': w})

    ordered = list(ALPHA.keys())
    result = {}

    for theme in ordered:
        arr = by[theme]
        n = len(arr)
        sw = sum(x['w'] for x in arr)
        mu = sum(x['w'] * x['s'] for x in arr) / sw if sw else 0.0
        raw = 5 + 5 * mu
        lam = n / (n + M) if n else 0.0
        score = lam * raw + (1 - lam) * B if n else B

        result[theme] = {
            'n': n,
            'mu': mu,
            'raw': raw,
            'lambda': lam,
            'score': score,
            'avg_q': sum(x['q'] for x in arr) / n if n else 0.0,
            'avg_w': sum(x['w'] for x in arr) / n if n else 0.0,
            'pos': sum(1 for x in arr if x['s'] > 0),
            'neu': sum(1 for x in arr if x['s'] == 0),
            'neg': sum(1 for x in arr if x['s'] < 0),
        }

    raw_overall = sum(ALPHA[k] * result[k]['raw'] for k in ordered)
    overall = sum(ALPHA[k] * result[k]['score'] for k in ordered)

    print(f'Commenti analizzati: {len(rows)}')
    print(f'Parametri: B={B}, m={M}, r_default={R_DEFAULT}')
    print('')
    for t in ordered:
        d = result[t]
        print(
            f"{t}: n={d['n']}, mu={d['mu']:.4f}, raw={d['raw']:.2f}, lambda={d['lambda']:.3f}, "
            f"score={d['score']:.2f}, q_avg={d['avg_q']:.3f}, w_avg={d['avg_w']:.3f}, "
            f"pos/neu/neg={d['pos']}/{d['neu']}/{d['neg']}"
        )
    print('')
    print(f'Overall raw: {raw_overall:.2f}/10')
    print(f'Overall corretto: {overall:.2f}/10')


if __name__ == '__main__':
    run()
