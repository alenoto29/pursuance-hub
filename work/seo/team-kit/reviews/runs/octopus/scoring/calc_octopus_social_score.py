#!/usr/bin/env python3
import math
import re
from pathlib import Path

INPUT = Path('data/clustered/octopus_commenti_master_backup_per_cluster.md')

POS = {
    'ottimo': 1.0,
    'ottima': 1.0,
    'ottimi': 1.0,
    'ottime': 1.0,
    'benissimo': 1.2,
    'bene': 0.7,
    'consigliato': 0.8,
    'consigliare': 0.8,
    'consiglio': 0.7,
    'impeccabile': 1.1,
    'rapida': 0.7,
    'rapido': 0.7,
    'veloce': 0.7,
    'chiara': 0.6,
    'chiaro': 0.6,
    'trasparente': 0.7,
    'onesto': 0.8,
    'onesta': 0.8,
    'oneste': 0.8,
    'risparmio': 0.8,
    'risparmiare': 0.8,
    'bassi': 0.6,
    'inferiori': 0.5,
    'conveniente': 0.6,
    'perfetto': 1.1,
    'perfetta': 1.1,
    'disponibili': 0.6,
    'soddisfatto': 1.0,
    'migliore': 0.8,
    'nessun problema': 1.0,
    'mai avuto problemi': 1.1,
    'senza sorprese': 0.8,
    'senza penali': 0.8,
    'gratis': 0.7,
}

NEG = {
    'brutta esperienza': 1.4,
    'errore': 0.8,
    'errata': 0.9,
    'conciliazione': 1.4,
    'non risposto': 1.0,
    'non mi hanno mai risposto': 1.2,
    'non è mai uscita come la più conveniente': 0.9,
    'non il massimo': 0.9,
    'dubitato': 0.6,
    'difficile da pensare': 0.5,
    'spam': 0.9,
    'fregarti': 1.2,
    'problema': 0.7,
    'problemi': 0.7,
    'più alta': 0.5,
    'non hanno un\'app': 0.4,
}

INTENS_POS = {'molto': 0.15, 'stra': 0.2, 'super': 0.15, 'davvero': 0.1, 'estremamente': 0.2}
INTENS_NEG = {'mai': 0.1, 'assolutamente': 0.1}

ALPHA = {
    'Tariffe e risparmio': 0.30,
    'Assistenza e cambio tariffa': 0.30,
    'App, bolletta e digitale': 0.15,
    'Attivazione e cambio fornitore': 0.15,
    'Altro / brand / trasparenza': 0.10,
}

PRIOR_M = 30.0
PRIOR_SCORE = 5.0


def parse_comments(path: Path):
    lines = path.read_text(encoding='utf-8').splitlines()
    sec_re = re.compile(r'^##\s+(.+?)\s*\((\d+)\)')
    item_re = re.compile(r'^\d+\. \*\*(.*?)\*\* .*?(backup.*?)?$')

    sections = {}
    comments = []
    current = None

    for i, line in enumerate(lines):
        sec = sec_re.match(line.strip())
        if sec:
            current = sec.group(1).strip()
            sections[current] = []
            continue

        item = item_re.match(line.strip())
        if not item or not current:
            continue

        user = item.group(1)
        backup = 'backup' in line.lower()
        comment = ''
        j = i + 1
        while j < len(lines):
            nxt = lines[j]
            if nxt.strip() == '':
                j += 1
                continue
            if nxt.startswith('   '):
                comment = nxt.strip()
            break

        if comment:
            rec = {
                'section': current,
                'user': user,
                'comment': comment,
                'backup': backup,
            }
            comments.append(rec)
            sections[current].append(rec)

    return sections, comments


def sentiment_score(text: str) -> float:
    t = text.lower()
    score = 0.0

    for k, v in POS.items():
        if ' ' in k and k in t:
            score += v
    for k, v in NEG.items():
        if ' ' in k and k in t:
            score -= v

    tokens = re.findall(r"[a-zàèéìòù']+", t)
    for tok in tokens:
        if tok in POS and ' ' not in tok:
            score += POS[tok]
        if tok in NEG and ' ' not in tok:
            score -= NEG[tok]

    intens_p = sum(INTENS_POS.get(tok, 0.0) for tok in tokens)
    intens_n = sum(INTENS_NEG.get(tok, 0.0) for tok in tokens)

    if score > 0:
        score *= (1 + min(0.35, intens_p))
    elif score < 0:
        score *= (1 + min(0.35, intens_n))

    return math.tanh(score / 2.2)


def quality_score(text: str) -> float:
    t = text.lower()
    wc = len(re.findall(r'\w+', text))
    q = min(0.55, wc / 120)

    if re.search(r'\d+\s*(€|eur|mesi|anni|kwh|%|/)', t):
        q += 0.15
    if any(x in t for x in ['whatsapp', 'email', 'bollett', 'tariff', 'offerta', 'attivaz', 'voltura', 'conciliazione', 'app', 'sito web']):
        q += 0.18
    if any(x in t for x in ['per esempio', 'mi è successo', 'ho dovuto', 'ho cambiato', 'sono passato', 'da due anni', 'da un anno']):
        q += 0.12

    return min(1.0, q)


def run():
    sections, comments = parse_comments(INPUT)

    rows = []
    for c in comments:
        s = sentiment_score(c['comment'])
        q = quality_score(c['comment'])
        rel = 1.0
        engagement = 0.5
        recency = 0.9 if c['backup'] else 1.0
        authenticity = 1.0
        w = rel * (0.45 + 0.35 * q + 0.20 * engagement) * recency * authenticity

        rows.append({**c, 's': s, 'q': q, 'w': w})

    section_scores = {}
    for sec in sections:
        block = [r for r in rows if r['section'] == sec]
        sw = sum(r['w'] for r in block)
        sws = sum(r['w'] * r['s'] for r in block)
        s_theme = sws / sw if sw else 0.0
        raw = 5 + 5 * s_theme

        neff = (sw ** 2) / sum(r['w'] ** 2 for r in block) if block else 0.0
        adj = (neff / (neff + PRIOR_M)) * raw + (PRIOR_M / (neff + PRIOR_M)) * PRIOR_SCORE if neff else PRIOR_SCORE

        pos = sum(1 for r in block if r['s'] > 0.15)
        neg = sum(1 for r in block if r['s'] < -0.15)
        neu = len(block) - pos - neg

        section_scores[sec] = {
            'n': len(block),
            'pos': pos,
            'neu': neu,
            'neg': neg,
            'score_raw': raw,
            'score_adj': adj,
            'neff': neff,
        }

    overall = sum(ALPHA.get(sec, 0.0) * section_scores[sec]['score_adj'] for sec in section_scores)

    print(f'Commenti analizzati: {len(rows)}')
    print('')
    print('Punteggi per tema (scala 0-10)')
    for sec, data in section_scores.items():
        print(
            f"- {sec}: raw={data['score_raw']:.2f}, adj={data['score_adj']:.2f}, "
            f"n={data['n']}, pos/neu/neg={data['pos']}/{data['neu']}/{data['neg']}, Neff={data['neff']:.2f}"
        )

    print('')
    print(f'Overall (aggiustato): {overall:.2f}/10')


if __name__ == '__main__':
    run()
