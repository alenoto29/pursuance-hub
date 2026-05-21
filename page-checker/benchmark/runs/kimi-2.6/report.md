# Page Checker Benchmark Report — Kimi 2.6

**Model:** Kimi 2.6 (cloud)
**Target URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Date:** 2026-05-20
**Run paths:**
- `page-checker/benchmark/runs/kimi-2.6/caveman_report.md`
- `page-checker/benchmark/runs/kimi-2.6/caveman_metrics.jsonl`

## Benchmark Summary

| Mode | Wall time | Input | Output | Cache read | Cache creation | WebSearch | WebFetch | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| caveman | 502s | 3,300,924 | 16,957 | 0 | 0 | 3 | 2 | No normal run performed |

## Step Usage

| Mode | Step | Wall time | Input | Output | Cache read | Cache creation |
|---|---|---:|---:|---:|---:|---:|
| caveman | preflight_context | 30s | 70,988 | 372 | 0 | 0 |
| caveman | fetch_extract | 209s | 876,398 | 5,441 | 0 | 0 |
| caveman | fact_check | 132s | 36,832 | 421 | 0 | 0 |
| caveman | italian_quality | 38s | 0 | 0 | 0 | 0 |
| caveman | ai_spam_headings | 20s | 0 | 0 | 0 | 0 |
| caveman | internal_linking_mobile | 62s | 1,217,421 | 8,724 | 0 | 0 |
| caveman | report_compose | 41s | 443,160 | 2,946 | 0 | 0 |

## Findings — Caveman

**[CRITICO]** Numero estero errato — H2 "I numeri verde" — fix: sostituire +39 02.444.141 con +39 02 8967 4181.
**[MEDIO]** Orari business non specificati — fix: aggiungere "lun-ven 9:00-18:00" per 800.900.400 / 02.444.130.
**[MEDIO]** Autolettura: numero dedicato 800.999.800 assente — fix: aggiungere numero autolettura h24.
**[MEDIO]** Prezzi senza data validità — fix: aggiungere "ultimo aggiornamento".
**[BASSO]** PEC generica non verificabile su sito ufficiale — fix: linkare pagina contatti ufficiale.
**[BASSO]** Gulpease 91.0 e 100.0 su 2 campioni / 3 — troppo semplice, registro infantile — fix: aumentare lunghezza frasi e lessico tecnico.
**[BASSO]** Frasi inglesi nel body — mix lingua — fix: rimuovere o tradurre.
**[BASSO]** Punto decimale inglese in numeri telefono (800.900.700) — fix: usare spazi.
**[BASSO]** H2 "Gli altri contatti: PEC, area clienti, app" — colon_ai_structure (ai_score 20) — fix: rimuovere due punti, usare verbo.
**[BASSO]** H2 "Quando conviene chiamare..." — 83ch, too_long — fix: accorciare a <80ch.
**[BASSO]** H2 "Esiste un numero verde per inviare una segnalazione..." — 90ch, too_long — fix: accorciare.
**[MEDIO]** Link in-body = 8, target >=10 — fix: aggiungere 2 link verso pagine correlate.
**[BASSO]** Anchor "Papernest.it" e "Eni Plenitude" generici — fix: anchor descrittivo.
**[BASSO]** Muro testo H2 "I numeri verde" ~200+ parole senza bold/heading intermedia — fix: spezzare in sotto-paragrafi o aggiungere bullet.

## Reliability Self-Audit

- Claims extracted: ~18 (telefoni, orari, PEC, indirizzi, procedure, numeri business, autolettura, antifrode)
- Claims verified with primary sources: 12 (telefoni principali, orari residenziali, PEC da fonti multiple concordanti, indirizzo sede legale/postale, antifraud)
- Claims left unconfirmed: 2 (numero estero esatto — fonti discordanti; WhatsApp 334 508 8552 — solo fonti secondarie)
- Script checks run: score_headings.py (6 headings, page_verdict GREEN), compute_gulpease.py (3 campioni, 2 OUT OF TARGET)
- Weak points / possible misses: orari business non espliciti nella pagina ma presenti su sito ufficiale; numero estero soggetto a discrepanze tra fonti; autolettura 800.999.800 non menzionato nella pagina
- Most reliable findings: numero verde principale 800.900.700 confermato; orari residenziali confermati; antifraud 800.689.829 confermato; indirizzo sede legale/postale confermato
- Findings with false-positive risk: PEC non listata su eniplenitude.com/contatti ma presente su altre pagine ufficiali del sito (istanza prescrizione consumi); numero estero +39 02.444.141 potrebbe essere reindirizzato ma fonti primarie non lo confermano esplicitamente

## Sources

- [Eni Plenitude Contatti](https://eniplenitude.com/contatti)
- [Selectra Eni Plenitude](https://selectra.net/energia/fornitori/eni/numero)
- [TagliaLaBolletta Eni Plenitude](https://taglialabolletta.it/energia/eni-plenitude-numero-verde)
- [ProntoBolletta Plenitude](https://www.prontobolletta.it/plenitude/contatti/)
- [Eni Plenitude Telefonate Sospette](https://eniplenitude.com/info/telefonate-sospette)

## Pricing

UNKNOWN
