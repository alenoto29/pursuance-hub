# Proposal: add-verivox-comparator

## Why

Il quiz "Check-up energia" della landing risparmio converte poco e mostra solo 3 offerte partner: l'utente non può esplorare il mercato, filtrare, né confrontare tariffe — deve fidarsi di un ranking opaco. Verivox dimostra che un comparatore trasparente (lista offerte, filtri, dettagli tabbed, riepilogo pre-conversione) tiene l'utente in pagina e qualifica meglio il lead. Abbiamo già tutte le fonti dati necessarie (export ARERA, O&R Ops xlsx, commenti social, pagine recensioni papernest, radar xoy).

## What Changes

- **BREAKING**: il quiz 5-step attuale della landing risparmio viene sostituito da un comparatore Verivox-style. Stessa pagina WP, ma l'output passa da campo Flavor `codice_testo` a **blocco HTML Gutenberg** (stile switch-funnel).
- Nuovo step 1: CAP (solo raccolta dato, nessun filtro) + consumo annuo (input diretto o stima da size appartamento/persone) + toggle luce/gas.
- Nuova schermata risultati: sidebar filtri (fisso/variabile, monoraria/fasce, energia verde, vista prezzo mensile/annuale + sort), box benchmark "tariffa di confronto" (default: tariffa di riferimento ARERA, editabile via popup fornitore+offerta), lista card offerta (~15-20 fornitori noti, 1-2 offerte curate per tipo per commodity, ~30-40 card).
- Card offerta: logo, nome offerta, rating fornitore + n° recensioni, prezzo unitario, quota fissa (CCV), stima mensile (materia energia + CCV), risparmio vs benchmark, badge partner/non-partner, checkbox confronto, "Dettagli", CTA "Avanti".
- Tab dettagli per offerta: **Prezzo** (breakdown completo bolletta stile Verivox: materia + trasporto + oneri + imposte + IVA, da metodologia O&R), **Condizioni contrattuali** (da descrizioni export ARERA), **Recensioni** (commenti social xlsx + rating/voti per cluster dalle pagine `/recensioni/` papernest), **Fornitore** (info provider + radar pentagono confronto con dropdown altro fornitore, componente `ppn-radar-compare` da xoy). Tab energy sources: esclusa.
- Confronto tariffe: checkbox su card → barra sticky → tabella side-by-side max 3 offerte.
- Flusso "Avanti" (Further): riepilogo inline completo dell'offerta scelta + CTA telefono + CTA che apre il form lead del conversion-harness (da step anagrafica in poi).
- Ordinamento default: partner prima, poi il resto — richiede label di disclosure ("In evidenza — partner") e aggiornamento testo metodologia (compliance Legal).
- Pipeline dati: script Python deterministico legge 4 fonti (XML ARERA snapshot, O&R xlsx, commenti social xlsx, rating/provider raccolti one-shot) → JSON statico inline nel bundle. Zero fetch runtime, zero Google Sheet.

## Capabilities

### New Capabilities

- `comparator-data-pipeline`: script build deterministico che produce il dataset JSON del comparatore da ARERA XML + O&R xlsx + commenti social xlsx + file rating/provider raccolti manualmente.
- `comparator-intake`: step 1 di raccolta input (CAP, consumo/stima, toggle luce/gas) e handoff alla schermata risultati.
- `comparator-results`: schermata risultati — sidebar filtri, benchmark box editabile, lista card offerta ordinata partner-first, sorting.
- `offer-detail-tabs`: tab espandibili per offerta (Prezzo con breakdown bolletta completa, Condizioni, Recensioni, Fornitore con radar compare).
- `tariff-comparison`: selezione multipla offerte e tabella confronto side-by-side (max 3).
- `further-summary`: riepilogo post-selezione con CTA telefono + form lead conversion-harness.

### Modified Capabilities

<!-- Nessuna: openspec/specs/ non contiene capability esistenti per la landing risparmio -->

## Impact

- `work/seo/landing-risparmio/` — nuovo bundle Gutenberg (nuovo file output), nuovo script pipeline in `tools/`; `codice_testo.html` resta come legacy finché la nuova pagina non è live. Quiz e CTA simulatore esistenti non toccati fino al cutover.
- Fonti dati: `work/seo/arera/2026-06-22/` (ultimo snapshot valido — `2026-06-29/` è VUOTO), `Italy O&R __ Ops offers overview.xlsx`, `work/seo/x or Y/commenti social fornitori (2).xlsx`, pagine `papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/recensioni/` (raccolta one-shot), punteggi radar da pagine xoy esistenti.
- Riuso: componente `ppn-radar-compare` (x or Y), form lead switch-funnel (`work/seo/conversion-harness/landing/`), design system CAT (`design-system/design_tokens.css`).
- Vincoli: gate ppn-design-system obbligatorio; vincoli Gutenberg da verificare (zero `$` nel file come switch-funnel); compliance wording ("adattata al tuo profilo", MAI "migliore"); disclosure partner-first sort da validare con Legal.
- Skill locali landing-risparmio (`wp-page-builder`, `landing-validator`, `card-offerta`) sono tarate su Flavor/`codice_testo`: non si applicano al nuovo bundle così come sono — la spec definisce i nuovi gate.
