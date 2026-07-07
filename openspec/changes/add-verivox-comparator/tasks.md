# Tasks: add-verivox-comparator

> **STOP — prima di qualsiasi task**: leggere per intero `implementation-guide.md` (in questa directory). Contiene path esatti, schemi colonne verificati, formule con esempi-assert, vincoli bundle (zero `$`) e comandi di verifica per fase. Rileggerlo a ogni nuova sessione. Su ambiguità non coperta: chiedere ad Alessandro, non improvvisare.

## 0. Setup

- [x] 0.1 Leggere `implementation-guide.md` + `design.md` + le 6 spec; confermare accesso ai 4 file sorgente (comando: aprire ciascun path della mappa file in guida — quelli con spazi vanno quotati)

## 1. Raccolta dati curati (one-shot)

- [x] 1.1 Raccogliere rating medio + n° recensioni + voti per cluster dalle pagine `papernest.it/.../{slug}/recensioni/` per i ~15-20 fornitori → `curated/ratings.json` (con collected_at + URL sorgente per fornitore)
- [x] 1.2 Compilare `curated/providers.json` (sede, anno, dimensioni, sito — solo campi con fonte)
- [x] 1.3 Estrarre punteggi radar dalle 11 pagine xoy esistenti + derivare i mancanti dai dati (brand awareness O&R, conteggio offerte ARERA, rating, classifica-recensioni) → `curated/radar_scores.json` con campo source per valore
- [x] 1.4 Definire lista fornitori inclusi (intersezione ARERA ∩ recensioni) e mapping slug/logo

## 2. Pipeline dati

- [x] 2.1 `build_comparator_data.py`: parser snapshot ARERA (auto-detect ultimo non vuoto, warning stale) — offerte domestiche + condizioni contrattuali + tariffa riferimento da PLACET/tutela
- [x] 2.2 Parser O&R xlsx: offerte partner (Energy), stato partnership (HL overview), parametri metodologia bolletta completa (How to calculate) — partner override su ARERA con log divergenze
- [x] 2.3 Parser commenti social xlsx: normalizzazione schema colonne per sheet, esclusione commenti senza SOURCE_URL, cap top N per fornitore
- [x] 2.4 Selezione deterministica offerte (1 per fornitore × commodity × pricing_type, la più economica) + merge curated → `comparator_data.json`
- [x] 2.5 Test pipeline `tools/tests/test_pipeline.py`: run riproducibile (doppio run identico, `generated_at` deterministico), snapshot vuoto saltato, divergenze partner loggate, commenti senza fonte esclusi, assert sugli esempi numerici della guida (Engie fisso 30.63 €/mese, Iren variabile 47.36 €/mese a 2700 kWh), validazione totali metodologia ±0.5€ vs foglio O&R

## 3. Bundle Gutenberg — struttura e intake

- [x] 3.1 Scaffold `comparator.html`: token CAT come custom properties, prefisso `.cmp-`, pattern schermate switch-funnel, dataset placeholder
- [x] 3.2 `build_bundle.py`: iniezione dataset in `<script id="cmp-data" type="application/json">` + guardie (zero `$` — quindi in JS NIENTE template literal `${}` —, max 500KB, JSON parsabile, exit 1 su violazione); dopo OGNI task successivo rieseguire `grep -c '\$' comparator.html` → deve stampare 0
- [x] 3.3 Schermata intake: CAP (validazione 5 cifre), toggle luce/gas, consumo diretto o stima da size+persone (coefficienti nel dataset), navigazione a schermate senza rete
- [x] 3.4 Gate ppn-design-system sulla UI intake

## 4. Schermata risultati

- [x] 4.1 Benchmark box: default tariffa riferimento ARERA sul consumo dichiarato + popup modifica (dropdown fornitore → offerta) + ricalcolo risparmi client-side
- [x] 4.2 Sidebar filtri: fisso/variabile, fasce, verde, vista mensile/annuale, sort — client-side con conteggio risultati; collasso mobile
- [x] 4.3 Card offerta: layout completo (logo/monogramma, rating, prezzi, stima quota energia etichettata, risparmio, badge, checkbox, Dettagli, Avanti)
- [x] 4.4 Ordinamento default partner-first con label "In evidenza — partner di paparnest"; sort espliciti senza boost
- [x] 4.5 Gate ppn-design-system sulla schermata risultati

## 5. Tab dettagli

- [x] 5.1 Pannello espandibile 4 tab renderizzato da JS dal dataset (lazy, non HTML statico per card)
- [x] 5.2 Tab Prezzo: breakdown riga per riga (quota energia coerente al centesimo con card + componenti regolate parametrizzate sul consumo + totale) + nota fonti/data snapshot
- [x] 5.3 Tab Condizioni: campi ARERA presenti, omissione campi mancanti, link offerta venditore
- [x] 5.4 Tab Recensioni: rating + cluster con link pagina /recensioni/, commenti con badge piattaforma + link fonte, disclaimer non verificati
- [x] 5.5 Tab Fornitore: scheda provider + radar `ppn-radar-compare` data-driven con dropdown secondo fornitore

## 6. Confronto e Further

- [ ] 6.1 Checkbox confronto + barra sticky + limite 3 con messaggio
- [ ] 6.2 Tabella confronto side-by-side (valori coerenti con card/breakdown, rimozione colonna, Avanti per offerta)
- [ ] 6.3 Schermata Further: riepilogo completo offerta + ritorno alla lista senza perdere stato
- [ ] 6.4 CTA telefono + CTA form lead: porting segmento anagrafica-in-poi dallo switch-funnel, submit stub, offerta+intake allegati allo stato lead

## 7. QA e cutover

- [ ] 7.1 Verifica compliance wording su tutto il bundle ("adattata al tuo profilo", mai "migliore") + testo metodologia aggiornato (sort partner-first dichiarato)
- [ ] 7.2 italian-proofreader sull'intero copy del bundle
- [ ] 7.3 Smoke test su pagina WP di prova: blocco Gutenberg incollato, tutti i flussi (intake → filtri → dettagli → confronto → Further → form) su desktop e mobile
- [ ] 7.4 Ok Legal (Alice Lesage) su partner-first + disclosure — bloccante publish
- [ ] 7.5 Cutover pagina live + aggiornamento SPEC.md/CLAUDE.md progetto (architettura Gutenberg, pipeline, stato legacy codice_testo.html)
