#!/usr/bin/env python3
import math
import re
from collections import defaultdict
from pathlib import Path

INPUT = Path('data/clustered/octopus_commenti_master_backup_per_cluster.md')

ALPHA = {
    'Tariffe e risparmio': 0.30,
    'Assistenza e cambio tariffa': 0.30,
    'App, bolletta e digitale': 0.15,
    'Attivazione e cambio fornitore': 0.15,
    'Reputazione e trasparenza': 0.10,
}

B = 7.0
M = 10.0
R_DEFAULT = 0.80  # da metodologia: data mancante -> fascia entro 1 anno

POS = {
    'ottimo':1.0,'ottima':1.0,'ottimi':1.0,'ottime':1.0,
    'benissimo':1.2,'bene':0.7,'consigliato':0.8,'consigliare':0.8,'consiglio':0.7,
    'impeccabile':1.1,'rapida':0.7,'rapido':0.7,'veloce':0.7,'chiara':0.6,
    'trasparente':0.7,'onesto':0.8,'onesta':0.8,'oneste':0.8,
    'risparmio':0.8,'risparmiare':0.8,'bassi':0.6,'inferiori':0.5,'conveniente':0.6,
    'perfetto':1.1,'perfetta':1.1,'disponibili':0.6,'soddisfatto':1.0,'migliore':0.8,
    'nessun problema':1.0,'mai avuto problemi':1.1,'senza sorprese':0.8,
    'senza penali':0.8,'gratis':0.7,
}

NEG = {
    'brutta esperienza':1.4,'errore':0.8,'errata':0.9,'conciliazione':1.4,
    'non risposto':1.0,'non mi hanno mai risposto':1.2,
    'non il massimo':0.9,'dubitato':0.6,'difficile da pensare':0.5,
    'spam':0.9,'fregarti':1.2,'problema':0.7,'problemi':0.7,
    'più alta':0.5,"non hanno un'app":0.4,
}


def normalize_section(section: str) -> str:
    if section.strip().lower().startswith('altro / brand / trasparenza'):
        return 'Reputazione e trasparenza'
    return section


def parse_comments(path: Path):
    sec_re = re.compile(r'^##\s+(.+?)\s*\((\d+)\)')
    item_re = re.compile(r'^\d+\. \*\*(.*?)\*\*.*$')

    rows = []
    current = None
    lines = path.read_text(encoding='utf-8').splitlines()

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
                rows.append((normalize_section(current), comment, line))

    return rows


def sentiment_score(text: str) -> float:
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
        'sono con loro', 'sono in octopus', 'ho octopus', 'mi trovo',
        'sono passato', 'passato a', 'da due anni', 'da un anno', 'ho cambiato'
    ]) else 0
    d2 = 1 if re.search(r'\d+\s*(€|eur|kwh|%|anni|mesi)', t) or any(x in t for x in [
        'whatsapp', 'email', 'bollett', 'tariff', 'offerta', 'app', 'sito web', 'voltura'
    ]) else 0
    d3 = 1 if any(x in t for x in [
        'mai avuto problemi', 'problema', 'risolto', 'mi hanno contattato',
        'mi hanno fatto', 'conciliazione', 'attivato', 'rimbors'
    ]) else 0
    d4 = 1 if any(x in t for x in [
        'consiglio', 'consigliato', 'vale la pena', 'cambia subito',
        'senza pensarci', 'confronto', 'più conveniente'
    ]) else 0
    return (d1 + d2 + d3 + d4) / 4.0


def recency_score(_comment: str, _meta: str) -> float:
    # Nel file non c'è una data affidabile per singolo commento.
    return R_DEFAULT


def run():
    rows = parse_comments(INPUT)
    by = defaultdict(list)

    for section, comment, meta in rows:
        s = sentiment_score(comment)
        q = quality_score(comment)
        r = recency_score(comment, meta)
        w = 0.35 + 0.45 * q + 0.20 * r
        by[section].append({'s': s, 'q': q, 'r': r, 'w': w})

    ordered = [
        'Tariffe e risparmio',
        'Assistenza e cambio tariffa',
        'App, bolletta e digitale',
        'Attivazione e cambio fornitore',
        'Reputazione e trasparenza',
    ]

    result = {}
    for sec in ordered:
        arr = by[sec]
        n = len(arr)
        sw = sum(x['w'] for x in arr)
        mu = sum(x['w'] * x['s'] for x in arr) / sw if sw else 0.0
        raw = 5 + 5 * mu
        lam = n / (n + M)
        score = lam * raw + (1 - lam) * B

        result[sec] = {
            'n': n,
            'mu': mu,
            'raw': raw,
            'lambda': lam,
            'score': score,
            'avg_q': sum(x['q'] for x in arr) / n if n else 0.0,
            'avg_r': sum(x['r'] for x in arr) / n if n else 0.0,
            'avg_w': sum(x['w'] for x in arr) / n if n else 0.0,
            'pos': sum(1 for x in arr if x['s'] > 0.15),
            'neu': sum(1 for x in arr if -0.15 <= x['s'] <= 0.15),
            'neg': sum(1 for x in arr if x['s'] < -0.15),
        }

    raw_overall = sum(ALPHA[k] * result[k]['raw'] for k in ordered)
    overall = sum(ALPHA[k] * result[k]['score'] for k in ordered)

    print(f'Commenti analizzati: {len(rows)}')
    print(f'Parametri: B={B}, m={M}, r_default={R_DEFAULT}')
    print('')
    for sec in ordered:
        d = result[sec]
        print(
            f"{sec}: n={d['n']}, mu={d['mu']:.4f}, raw={d['raw']:.2f}, "
            f"lambda={d['lambda']:.3f}, score={d['score']:.2f}, "
            f"q_avg={d['avg_q']:.3f}, r_avg={d['avg_r']:.2f}, w_avg={d['avg_w']:.3f}, "
            f"pos/neu/neg={d['pos']}/{d['neu']}/{d['neg']}"
        )

    print('')
    print(f'Overall raw: {raw_overall:.2f}/10')
    print(f'Overall corretto: {overall:.2f}/10')


if __name__ == '__main__':
    run()
