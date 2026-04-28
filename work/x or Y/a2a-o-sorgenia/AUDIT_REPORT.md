# Pre-Publication Audit: A2A o Sorgenia
Data: 2026-04-28
URL target: papernest.it/luce-gas/compara/a2a-o-sorgenia/

## Verdetto: READY (post-fix)
Score: 91/100 (era 85, +6 dopo fix iterativi)

| Dimensione | Score | Note |
|---|---|---|
| Keyword | 18/20 | No GSC data — valutazione su intent |
| Content Quality | 23/25 | H2/H3 de-spam, frasi < 25 parole |
| Information Gain | 21/25 | Gap gas 30€ esplicito, dati specifici |
| E-E-A-T | 14/15 | Daniele Pjetri + ARERA + methodology |
| Humanization | 15/15 | Registro tu, opinione editoriale, simmetria rotta |

## Fix bloccanti (CRITICAL)
Nessuno.

## Fix applicati (iterazione 2026-04-28)

| # | Categoria | Prima | Dopo |
|---|---|---|---|
| 1 | H2 main | "Meglio A2A Energia o Sorgenia? Confronto offerte luce e gas, recensioni e convenienza" (91 char, spammy) | "A2A o Sorgenia: il verdetto" (28 char, GREEN) |
| 2 | H2 offerte | "Conviene di più A2A o Sorgenia? Offerte luce e gas a confronto" (60 char) | "Le offerte luce e gas a confronto" (33 char) |
| 3 | H3 luce | "Offerte luce: A2A Click Luce vs Sorgenia Next Energy Smart Luce" | "Luce: A2A Click vs Sorgenia Next Energy Smart" |
| 4 | H3 gas | "Offerte gas: A2A Energia o Sorgenia per il gas" | "Gas: A2A Click vs Sorgenia Next Energy Smart" |
| 5 | H3 reviews | "A2A Energia e Sorgenia: recensioni e opinioni reali dei clienti" | "Recensioni e opinioni reali dei clienti" |
| 6 | Radar font | 12px font-weight 700 (illeggibile) | 20px font-weight 800 + halo bianco (visibile) |
| 7 | Radar position | offset esterno (collide labels) | offset interno (DENTRO al polygon) |
| 8 | "100% green" | 11 menzioni (over-emphasis) | 3 menzioni (alternato con "fonti rinnovabili certificate", "Garanzie d'Origine") |
| 9 | p_intro_1 | frase singola 41 parole stock | 7 frasi corte, dato specifico apertura (gap 30€ gas) |
| 10 | p_offerte_1 | 1 frase 27w avg (Gulpease 53.2 hard) | 6 frasi 11w avg (Gulpease 67.2 easy) |
| 11 | Registro | "puo' consultare" (Lei) | "puoi consultare" (tu) |
| 12 | Pro/cons | simmetria A2A vs Sorgenia (3+3 stessa lunghezza) | bullet variati lunghezza, pattern AI rotto |

## Pre-pub checks (post-fix)

### score_headings.py (page-checker pillar 1)

```
H1 GREEN ai=0 spam=0
H2 #1 "A2A o Sorgenia: il verdetto" GREEN ai=0 spam=15
H2 #2 "Le offerte luce e gas a confronto" GREEN ai=0 spam=0
page_avg_ai: 0.0
page_avg_spam: 5.0
page_verdict: GREEN
```

### compute_gulpease.py (page-checker pillar 3)

| Paragrafo | Words | Index | Band | Status |
|---|---|---|---|---|
| p_intro_1 | 106 | 63.3 | easy | ✓ |
| p_offerte_1 | 69 | 67.2 | easy | ✓ |
| offer notes A | 218 | 57.4 | hard | ⚠ in target (lista bullet) |
| review carousel | 89 | 69.3 | easy | ✓ |
| expert_p | ~85 | 59.5 | hard | ⚠ (in target) |
| ARERA disclaimer | 30 | 46.8 | hard | ⚠ (testo legale, accettabile) |
| **Media** | — | **60.6** | **target 55-70** | **✓** |

### italian-proofreader

- Accenti: ✓ no errori (HTML entities corrette)
- Registro: ✓ tu coerente (fix "puo'" → "puoi")
- Doppi spazi: ✓ none
- Coniugazioni: ✓ no errori
- Frasi > 25 parole: ✓ 0 (era 1 in p_offerte_1, splittato)

## Note (INFO)

1. Step 1 (Keyword Mapping) saltato — `exports/` assente. Pagina nuova, GSC data inesistente. Coerente con prassi sister pages.
2. Recensioni: 6 totali (2 A2A reddit/youtube, 4 Sorgenia x/youtube/reddit). Diversità fonti OK. Allineate al gold standard xlsx.
3. Stime mensili: A2A luce 35€, gas 59€; Sorgenia luce 39€, gas 89€. Calcolate con formula 1.200 kWh + 800 Smc, moltiplicatori 1.5/1.4.
4. Subtitle deal cards: formato semplice, "Fonti rinnovabili certificate" / "Garanzie d'Origine" (non "100% green" generico).
5. Radar values canonici da pagine sorelle (A2A da a2a-o-hera, Sorgenia da eni-o-sorgenia). 10/10 numerini visibili in 20px.
6. Keyword density: A2A 33, Sorgenia 28 su ~1300 parole TESTO. ~2.3% combinato, sotto soglia 2.5%.

## Compliance check

- [x] $IT_* placeholder intatti (14 totali)
- [x] Info-text non-partnership corretto
- [x] Stime "editoriali" dichiarate in methodology
- [x] Link `rel="noopener noreferrer"` su esterni
- [x] No inline JS — script in `setTimeout` + `try/catch`
- [x] Deal links: slug A2A + Sorgenia
- [x] Citazioni recensioni letterali da xlsx/reviews.json
- [x] Expert card con `/redazione/daniele-pjetri/` link
- [x] H2/H3 anti-spam pattern canonico applicato
- [x] Radar 20px visibile
- [x] Registro tu coerente
- [x] Gulpease 60.6 in target

## Output finale

```
work/x or Y/a2a-o-sorgenia/
├── A2A-O-SORGENIA_INTRO.html  (14.4 KB)
├── A2A-O-SORGENIA_TESTO.html  (30.6 KB)
├── WP_METADATA.md
└── AUDIT_REPORT.md
```

Pronta per WP paste-in.
