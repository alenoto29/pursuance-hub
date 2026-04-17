# Gulpease Index — Italian Readability

Indice di leggibilita standard per l'italiano (Lucisano & Piemontese, 1988). Calcolato automaticamente da `scripts/compute_gulpease.py`.

## Formula

```
Gulpease = 89 + (300 * N_frasi - 10 * N_lettere) / N_parole
```

- `N_frasi` = numero di periodi (split su `. ! ? …`)
- `N_lettere` = numero totale di caratteri alfabetici nelle parole
- `N_parole` = numero di parole (token alfabetici)

## Scala

| Range | Banda | Comprensibilita |
|---|---|---|
| 0-40 | very hard | Richiede livello universitario |
| 40-60 | hard | Richiede licenza media superiore |
| 60-80 | easy | Richiede licenza media |
| 80-100 | very easy | Accessibile con licenza elementare |

## Target papernest.it

**Range ottimale: 55-70** per contenuti informativi / landing energia.

Motivazione:
- Sotto 50 → testo troppo denso per pubblico consumer
- Sopra 75 → testo troppo semplificato, suona infantile e perde autorevolezza
- 55-70 = sweet spot leggibile ma adulto

## Calcolo

```bash
echo "Testo da analizzare." | python3 work/team-kit/skills/page-checker/scripts/compute_gulpease.py

# Oppure direttamente:
python3 work/team-kit/skills/page-checker/scripts/compute_gulpease.py "Testo da analizzare."
```

Output:
```
index: 70.2
words: 26
sentences: 2
letters: 109
avg_word_len: 4.19
avg_sent_len: 13.0
band: easy
target: 55-70  verdict: OK | OUT OF TARGET
```

## Uso nel report

Pilastro 3 deve includere:

```markdown
### Gulpease Readability

| Metrica | Valore | Benchmark |
|---|---|---|
| Gulpease index | 62.3 | 55-70 |
| Avg word length | 4.8 | 4.5-5.2 |
| Avg sentence length | 17.2 | 15-22 |
| Banda | easy | easy |
| Verdetto | OK | — |
```

## Campioni da misurare

Non calcolare Gulpease su tutto il DOM — include noise (nav, footer, tabelle).

Campionare:
1. Paragrafo sotto H1 (intro)
2. Primo paragrafo di ogni H2
3. Chiusura pagina / FAQ prime 2 risposte

Media dei campioni = index di pagina.

Se 1 campione e fuori range e gli altri no → flag la sezione specifica (non la pagina).

## Limiti del Gulpease

Da usare come segnale **quantitativo**, non come verdetto finale. Un testo puo avere Gulpease 60 perfetto ma:
- Grammatica sbagliata (Gulpease non vede errori)
- Topic drift (Gulpease non vede coerenza semantica)
- Tono marketing aggressivo (Gulpease non vede tono)

Pilastro 3 valuta anche qualita linguistica profonda (vedi `italian-patterns.md`), non solo readability.

## Anti-complacency

Se Gulpease e nel range 55-70 ma:
- Score italiano complessivo viene proposto >= 4/5
- Allora controllare almeno 1 campione aggiuntivo dal corpo pagina
- E documentare i campioni nel report

Un Gulpease "OK" non autorizza un verdetto "Pubblicabile" se gli altri pilastri hanno finding.
