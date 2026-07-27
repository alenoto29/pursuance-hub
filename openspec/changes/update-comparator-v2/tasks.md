# Tasks: update-comparator-v2

## 1. Dati (build-side)

- [x] 1.1 Radar scoring in `build_comparator_data.py`: usa valori curati xoy da `curated/radar_scores.json` as-is; derived riscalati sull'intervallo curato; cap 92; assert build su ≥100. Eyeball test tabella 24 provider prima/dopo
- [x] 1.2 Raccogliere condizioni delle 8 offerte partner scoperte dai siti fornitore (Engie ×4, Iren ×3, Magis ×1) → `curated/partner_terms.json` con `source_url`, `collected_at`, flag `generic`
- [x] 1.3 Merge `partner_terms.json` nei terms offerta in `build_comparator_data.py` + guardia: entry senza source_url = build fail; warning se collected_at >90gg
- [x] 1.4 Wording note: sostituire «metodologia O&R» con wording neutro in tutte le stringhe visibili; grep guard `O&R`/`Ops` nel bundle a fine build

## 2. Bundle UI — schermate

- [x] 2.1 Fix CSS righe 343-345 (regola `#cmp-uso-more` duplicata fuori media query + `}` orfana)
- [x] 2.2 Intake: campo consumo diretto visibile default, toggle secondario «Non lo so, aiutami a stimarlo» apre stima e nasconde campo diretto (+ ritorno); rimozione radio `cmp-consumo-mode`; validazione aggiornata
- [x] 2.3 Badge partner: «In evidenza — partner di papernest» → «Partner papernest» (card, riepilogo; tabella confronto già «Partner»)
- [x] 2.4 Tab Recensioni: barre cluster colorate per fascia (verde ≥7.5 / giallo 6–7.4 / rosso <6, token CAT); commenti max 3 visibili + «mostra altri»
- [x] 2.5 Tab Condizioni: render condizioni curate partner con link scheda fornitore e nota «condizioni tipo del fornitore» quando generic
- [x] 2.6 Tab Fornitore: radar a 2 card separate stile x-or-y (header colore brand + nome, pentagono singolo, score sui vertici), affiancate 50/50 anche mobile; via poligoni sovrapposti
- [x] 2.7 Confronto: render doppio (tabella desktop + card impilate mobile via media query); troncamento ellissi ~120 char su garanzia/testi lunghi
- [x] 2.8 Pill «Confronta (N)» mobile: fixed sopra CTA prodotto, offset CSS var documentata in testa al file; comparebar attuale solo desktop
- [x] 2.9 Riepilogo: `.cmp-further-specs` 2 colonne anche mobile

## 3. Varianti build

- [x] 3.1 Refactor `build_bundle.py` a build multi-variante da sorgente unica (lead / switch / headless); guardie zero-`$` e size su ogni variante
- [x] 3.2 Variante switch: «Prosegui con questa offerta» nel riepilogo → form conversion-harness inline (da anagrafica a IBAN), prefissi `cmp-`, submit stub con stato lead serializzato in punto documentato per aggancio Salesforce
- [x] 3.3 Verificare su `work/seo/conversion-harness/landing/switch-funnel.html` quali step entrano (da anagrafica in poi) prima di portare il markup

## 4. Deliverable pagina simulatore

- [x] 4.1 Fetch pagina live `/luce-gas/compara/simulatore-bolletta-luce-gas/`, diff contro `codice_testo.html`, partire dal live
- [x] 4.2 `deliverable-intro.html`: `<p>` 2 righe + comparatore headless (no H1/sub, parte dal CAP)
- [x] 4.3 `deliverable-testo.html`: H2 «Cosa rende unico il comparatore di Papernest» + paragrafo show-your-work + contenuto live da «Mercato libero…» alla fine; JS quiz/barre rimosso, JS mappa/torta funzionante
- [x] 4.4 Grep guard deliverable: zero «O&R», «Ops», «Sheet» nel testo visibile

## 5. QA e gate

- [ ] 5.1 Rebuild completo + preview browser entrambe le varianti: flusso intake→risultati→dettagli→confronto→riepilogo, desktop + 375px
- [x] 5.2 Gate ppn-design-system su output modificato
- [x] 5.3 italian-proofreader sui testi nuovi (p intro, H2 show-your-work, note riscritte)
- [x] 5.4 landing-validator / checklist WP: zero `$`, zero fetch runtime, no handler inline, classi prefissate
- [ ] 5.5 Review finale Alessandro su pill offset mobile (da tarare in pagina test con CTA prodotto reale)
