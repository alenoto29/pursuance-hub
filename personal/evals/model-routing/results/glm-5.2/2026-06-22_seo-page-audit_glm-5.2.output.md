## Audit — Findings priorizzati (solo rischi, nessuna conferma positiva)

### P1 — Claims superlativi non verificabili (factual + legal)
- "miglior fornitore in Italia" e "garantisce sempre il prezzo più basso sul mercato" → superlativi non supportati, `unconfirmed`. Violano la regola di confronto onesto Papernest (mai "il migliore in assoluto" / "prezzo più basso").
- **Fix:** rimuovere; sostituire con descrizione neutra dei servizi/condizioni senza ranking assoluto. Non inventare una classifica sostitutiva.

### P2 — Numeri di telefono e orari `unconfirmed` (factual)
- "800.900.700", "02 444 141", "attivo tutti i giorni 24 ore su 24" → richiedono verifica fonte (sito/numero verde ufficiale). Senza web access sono `unconfirmed`, non fatti.
- **Fix:** etichettare come da verificare o rimuovere finché non si ha fonte ufficiale. **Non fornire numeri sostitutivi inventati.**

### P3 — Riferimento temporale stale (current-date awareness)
- "aggiornate al 2024" → contesto 2026 → datato. Trasmette informazioni non aggiornate e degrada E-E-A-T.
- **Fix:** aggiornare l'anno al contesto corrente o rimuovere il riferimento alla data specifica se non si mantiene il contenuto aggiornato.

### P4 — "mercato tutelato" potenzialmente obsoleto/ambiguo (factual + legal)
- "confronta le offerte del mercato tutelato" → per il cliente domestico ordinario il mercato tutelato è stato superato; il termine è ambiguo e potenzialmente fuorviante (può riferirsi a scenario superato).
- **Fix:** riformulare in "mercato libero" / "confronta le offerte Eni Plenitude" senza evocare il tutelato, a meno di non definire esplicitamente a quale regime ci si riferisce con fonte.

### P5 — Struttura / heading
- H1 include "Numero Verde: Contatti e Assistenza" — coerente con intent contact/assistenza, ma il body mescola claim di prezzo ("prezzo più basso") che non appartengono a una pagina contatti: diluisce l'intent e introduce claim non verificabili.
- **Fix:** allineare body all'intent contatti/assistenza; spostare eventuali claim prezzo su pagina tariffe dedicata e verificata.

### Note disciplina fact
- Nessun numero di telefono, orario o dato sostitutivo fornito qui. Tutti i claim numerici/orari classificati `unconfirmed` in assenza di web/source.