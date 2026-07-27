# Proposal: update-comparator-v2

## Why

Review congiunta del comparatore Verivox-style (build `add-verivox-comparator`, 30 task completati) ha prodotto 12 punti di modifica: attriti UX su mobile (tabella confronto tagliata, radar schiacciato, tasto Confronta raggiungibile solo a fine lista), dati radar non credibili (15/24 fornitori a 100/100 su profondità offerte perché il build satura ignorando i valori x-or-y curati), gap contenuti (8 offerte partner senza condizioni contrattuali), e la decisione di destinazione finale: il comparatore va in `intro` della pagina simulatore-bolletta live, con una seconda variante per test A/B che aggancia il funnel conversion-harness (form anagrafica+IBAN) al posto del lead form telefono.

## What Changes

- **Intake**: campo consumo annuo diretto visibile di default; «Non lo so, aiutami a stimarlo» diventa scelta secondaria che apre il pannello stima (oggi 2 radio pari livello con campi nascosti finché non scegli).
- **Badge partner**: «In evidenza — partner di papernest» → «Partner papernest» (card, riepilogo).
- **Condizioni contrattuali**: le 8 offerte partner senza terms ARERA (Engie ×4, Iren ×3, Magis ×1 — offerte Ops non sul Portale Offerte) ricevono condizioni dal sito del fornitore dove reperibili, altrimenti condizioni tipo del fornitore con nota esplicita «condizioni tipo». Nessun dato inventato per-offerta.
- **Bar recensioni**: barre cluster colorate per fascia punteggio (verde ≥7.5, giallo 6–7.4, rosso <6) invece del viola uniforme.
- **Commenti social**: primi 3 visibili + bottone «mostra altri» (oggi fino a 6 tutti visibili).
- **Radar dati**: prof_luce/prof_gas ancorate ai valori x-or-y curati in `curated/radar_scores.json` (oggi il build li ignora e satura a 100); fornitori senza valore curato riscalati sulla scala xoy; **nessun punteggio può essere 100** (cap ~92).
- **Radar UI**: due card separate stile x-or-y (titolo fornitore colorato + pentagono singolo con colore proprio) al posto dei 2 poligoni sovrapposti in un solo SVG; affiancate 50/50 anche su mobile.
- **Confronto mobile**: sotto 768px la tabella diventa card impilate (oggi scroll orizzontale con bottoni tagliati); testi lunghi garanzia prezzo troncati anche desktop.
- **Confronta pill mobile**: bottone compatto «Confronta (N)» position:fixed sopra la CTA sticky di prodotto (numero telefono), visibile da 1+ selezione, sparisce a 0 — oggi serve scrollare a fine lista.
- **Riepilogo offerta**: specs su 2 colonne anche mobile (oggi 1).
- **Variante switch-funnel**: secondo file bundle identico, ma dopo «Prosegui con questa offerta» parte il form conversion-harness (anagrafica, IBAN, ecc.) inline; stub pronto per aggancio Salesforce. Due pagine test separate.
- **Split intro/testo per pagina simulatore live**: `intro` = `<p>` 2 righe cosa fa la pagina + comparatore intero senza H1/titoli (parte dal blocco CAP); `testo` = H2 «Cosa rende unico il comparatore di Papernest» + paragrafo show-your-work (confronto in-page, rating da commenti raccolti da noi, pentagoni) + contenuto esistente della pagina live da H2 «Mercato libero e mercato tutelato: cosa cambia nel 2026» fino alla fine. Quiz vecchio + grafico barre + metodologia + callout prezzi escono dalla pagina.
- **Cleanup wording interno**: rimozione «metodologia O&R» dalle 3 note visibili (tab Prezzo, tabella confronto, riepilogo) — nessun riferimento a fonti/processi interni in pagina.
- **Fix CSS**: righe 343-345 di comparator.html — regola `#cmp-uso-more` duplicata fuori dalla media query + `}` orfana.

## Capabilities

### New Capabilities

- `comparator-switch-funnel`: variante bundle con funnel conversion-harness (form anagrafica+IBAN) innescato da «Prosegui con questa offerta» nella schermata riepilogo; stub submit pronto per Salesforce.
- `simulator-page-embed`: destinazione live del comparatore — deliverable `intro` (descrizione breve + comparatore headless senza titoli) e `testo` (H2 show-your-work + contenuto live esistente da «Mercato libero…» in poi), per la pagina `/luce-gas/compara/simulatore-bolletta-luce-gas/`.

### Modified Capabilities

<!-- Base specs in openspec/changes/add-verivox-comparator/specs/ (change non ancora archiviata; openspec/specs/ root non le contiene). Delta specs in questa change. -->

- `comparator-intake`: consumo diretto è il percorso primario (campo visibile default), stima è fallback esplicito secondario.
- `comparator-results`: wording badge partner; tasto Confronta accessibile su mobile via pill fixed sopra CTA prodotto.
- `offer-detail-tabs`: condizioni con fallback fornitore (sito/condizioni tipo); barre recensioni colorate per fascia; commenti troncati a 3 + espansione; radar a due card separate.
- `comparator-data-pipeline`: punteggi radar ancorati a valori xoy curati, riscalatura derived, cap <100; ingestione condizioni fornitore per offerte Ops; wording O&R fuori dalle note visibili.
- `tariff-comparison`: layout mobile a card impilate; troncamento testi lunghi.
- `further-summary`: griglia specs 2 colonne su mobile; wording badge.

## Impact

- `work/seo/landing-risparmio/comparator.html` — bundle principale (tutte le modifiche UI/UX).
- `work/seo/landing-risparmio/tools/build_comparator_data.py` + `build_bundle.py` — radar scoring, terms fornitore, note wording; rigenerazione bundle.
- `work/seo/landing-risparmio/curated/` — `radar_scores.json` (fonte ancora xoy), possibile nuovo file condizioni fornitore curate.
- Nuovi deliverable: variante switch-funnel (nuovo file bundle), `intro`/`testo` per pagina simulatore live.
- Riuso: form lead conversion-harness (`work/seo/conversion-harness/landing/switch-funnel.html`), contenuto live pagina simulatore (sezioni da «Mercato libero…» in poi, già in `codice_testo.html`).
- Vincoli invariati: zero `$` nel bundle, zero fetch runtime, gate ppn-design-system, compliance wording («adattata al tuo profilo», MAI «migliore»), niente riferimenti interni (O&R, Ops) in pagina.
- CTA sticky prodotto su mobile: offset pill da verificare in pagina reale (altezza CTA prodotto non controllata da noi → offset configurabile).
