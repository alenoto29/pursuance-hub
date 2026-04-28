# Pre-Publication Audit: Edison o Sorgenia
Data: 2026-04-28
URL target: papernest.it/luce-gas/compara/edison-o-sorgenia/

## Verdetto: READY
Score: 91/100

| Dimensione | Score | Note |
|---|---:|---|
| Keyword | 18/20 | No GSC data — valutazione su intent pagina nuova |
| Content Quality | 23/25 | H2/H3 de-spam, prezzi Edison verificati, struttura X-or-Y preservata |
| Information Gain | 21/25 | Gap Edison/Sorgenia esplicito, radar, recensioni reali e stime editoriali |
| E-E-A-T | 14/15 | Fonti ufficiali Edison/Sorgenia, ARERA methodology, expert card |
| Humanization | 15/15 | Registro tu, verdetto chiaro, simmetria rotta tra i due fornitori |

## Fix bloccanti (CRITICAL)
Nessuno.

## Pre-pub checks

### score_headings.py

```
H1 GREEN ai=0 spam=0
H2 #1 "Edison o Sorgenia: il verdetto" GREEN ai=0 spam=15
H2 #2 "Le offerte luce e gas a confronto" GREEN ai=0 spam=0
page_avg_ai: 0.0
page_avg_spam: 5.0
page_verdict: GREEN
```

### compute_gulpease.py

| Paragrafo | Index | Status |
|---|---:|---|
| p_intro_1 | 70.0 | OK |
| p_offerte_1 | 67.2 | OK |
| expert_p | 59.7 | OK |
| **Media** | **65.6** | **Target 55-70** |

### italian-proofreader

- Accenti: OK, con entity HTML coerenti.
- Registro: OK, "tu" coerente nel testo editoriale.
- Doppi spazi: OK.
- Frasi lunghe: solo in citazioni recensioni letterali o metodologia legale; non modificate per preservare fonte/template.

## Note

1. Keyword Mapping completo saltato: `exports/` assente per pagina nuova. Coerente con la prassi delle pagine sorelle nuove.
2. Edison Web verificata su pagina ufficiale: luce 0,114 €/kWh, gas 0,47 €/Smc, canone 100 €/anno, validita' 29/04/2026.
3. Sorgenia Next Energy Smart verificata su pagina ufficiale per prezzo fisso 12 mesi, energia luce rinnovabile, bolletta digitale, assenza cauzione/attivazione. Il prezzo finale passa dal preventivo.
4. Link interni presi dal database canonico `work/internal-linking-database.md`.
5. Radar: valori canonici Edison `[82,64,77,85,81]`, Sorgenia `[88,73,15,17,85]`; 10 numerini in 20px con halo bianco.
6. Recensioni: carousel da `reviews.json`, citazioni non modificate.

## Compliance check

- [x] H2/H3 anti-spam applicati
- [x] Div bilanciati
- [x] Placeholder `$IT_*` intatti
- [x] Info-text non-partnership corretto
- [x] No FAQ, no calc box, no dati Ahrefs/GSC user-facing
- [x] Script carousel in `setTimeout` + `try/catch`
- [x] Link esterni con `rel="noopener noreferrer"`
- [x] Deal links con slug Edison + Sorgenia
- [x] Stime dichiarate come editoriali

## Output finale

```
work/x or Y/edison-o-sorgenia/
├── EDISON-O-SORGENIA_INTRO.html
├── EDISON-O-SORGENIA_TESTO.html
├── FINAL_INTRO.html
├── FINAL_TESTO.html
├── WP_METADATA.md
└── AUDIT_REPORT.md
```

Pronta per WP paste-in.
