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

POS_LEX = {
    'ottimo': 1.0, 'ottima': 1.0, 'ottimi': 1.0, 'ottime': 1.0,
    'bene': 0.7, 'benissimo': 1.2, 'consigliato': 0.8, 'consiglio': 0.7, 'consigliare': 0.8,
    'impeccabile': 1.1, 'rapida': 0.7, 'rapido': 0.7, 'veloce': 0.7, 'chiara': 0.6,
    'trasparente': 0.7, 'onesto': 0.8, 'onesta': 0.8, 'oneste': 0.8,
    'risparmio': 0.8, 'risparmiare': 0.8, 'bassi': 0.6, 'inferiori': 0.5,
    'perfetto': 1.1, 'perfetta': 1.1, 'soddisfatto': 1.0, 'migliore': 0.8,
    'mai avuto problemi': 1.1, 'nessun problema': 1.0, 'senza sorprese': 0.8,
}

NEG_LEX = {
    'brutta esperienza': 1.4, 'errore': 0.8, 'errata': 0.9, 'conciliazione': 1.4,
    'non il massimo': 0.9, 'spam': 0.9, 'fregarti': 1.2, 'problema': 0.7, 'problemi': 0.7,
    'non mi hanno mai risposto': 1.2, 'dubitato': 0.6, 'difficile da pensare': 0.5,
    'più alta': 0.5, "non hanno un'app": 0.4,
}


def parse_comments(path: Path):
    sec_re = re.compile(r'^##\s+(.+?)\s*\((\d+)\)')
    item_re = re.compile(r'^\d+\. \*\*(.*?)\*\*.*$')
    current = None
    rows = []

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
                if not lines[j].strip():
                    j += 1
                    continue
                if lines[j].startswith('   '):
                    comment = lines[j].strip()
                break
            if comment:
                rows.append((current, comment))

    return rows


def normalized_section(section: str) -> str:
    if section.strip().lower().startswith('altro / brand / trasparenza'):
        return 'Reputazione e trasparenza'
    return section


def sentiment_s(text: str) -> float:
    t = text.lower()
    score = 0.0
    for k, v in POS_LEX.items():
        if k in t:
            score += v
    for k, v in NEG_LEX.items():
        if k in t:
            score -= v
    return math.tanh(score / 2.2)


def quality_q(text: str) -> float:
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


def run():
    rows = parse_comments(INPUT)

    by = defaultdict(list)
    for section, comment in rows:
        sec = normalized_section(section)
        s = sentiment_s(comment)
        q = quality_q(comment)
        r = 1.0  # Recenza non disponibile per singolo commento nel file
        w = (0.60 + 0.40 * q) * r
        by[sec].append({'s': s, 'q': q, 'r': r, 'w': w, 'comment': comment})

    result = {}
    for sec, arr in by.items():
        n = len(arr)
        sum_w = sum(x['w'] for x in arr)
        mu = sum(x['w'] * x['s'] for x in arr) / sum_w if sum_w else 0.0
        score_raw = 5 + 5 * mu
        lam = n / (n + 15)
        score = lam * score_raw + (1 - lam) * 5

        result[sec] = {
            'n': n,
            'mu': mu,
            'score_raw': score_raw,
            'lambda': lam,
            'score': score,
            'avg_q': sum(x['q'] for x in arr) / n,
            'pos': sum(1 for x in arr if x['s'] > 0.15),
            'neu': sum(1 for x in arr if -0.15 <= x['s'] <= 0.15),
            'neg': sum(1 for x in arr if x['s'] < -0.15),
        }

    ordered = [
        'Tariffe e risparmio',
        'Assistenza e cambio tariffa',
        'App, bolletta e digitale',
        'Attivazione e cambio fornitore',
        'Reputazione e trasparenza',
    ]

    overall = sum(ALPHA[k] * result[k]['score'] for k in ordered)

    print(f'Commenti analizzati: {len(rows)}')
    print('')
    for k in ordered:
        d = result[k]
        print(
            f"{k}: n={d['n']}, mu={d['mu']:.4f}, raw={d['score_raw']:.2f}, "
            f"lambda={d['lambda']:.3f}, score={d['score']:.2f}, "
            f"q_avg={d['avg_q']:.3f}, pos/neu/neg={d['pos']}/{d['neu']}/{d['neg']}"
        )
    print('')
    print(f'Overall: {overall:.2f}/10')


if __name__ == '__main__':
    run()
