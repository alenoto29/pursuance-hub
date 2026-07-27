# Spec delta: further-summary (update-comparator-v2)

## MODIFIED Requirements

### Requirement: Riepilogo completo dell'offerta scelta
Il click su "Avanti" di una card (o dalla tabella confronto) SHALL aprire una schermata riepilogo inline (stile Verivox confirmation card) con: fornitore + logo, nome offerta, stima mensile quota energia e stima bolletta completa, risparmio vs benchmark, tabella dettagli (prezzo unitario, CCV, pricing_type, fasce, durata/garanzia, verde), badge «Partner papernest» o non-partner e nota metodologia. La griglia dei dettagli MUST essere su 2 colonne anche su mobile. Il wording MUST usare "adattata al tuo profilo", mai "migliore"; il testo visibile MUST NOT citare fonti o processi interni (O&R, Ops). Un bottone indietro SHALL riportare alla lista senza perdere filtri e selezioni.

#### Scenario: Apertura riepilogo
- **WHEN** l'utente clicca "Avanti" su un'offerta
- **THEN** il riepilogo mostra tutti i dati dell'offerta coerenti con card e dettagli

#### Scenario: Riepilogo 2 colonne mobile
- **WHEN** il riepilogo è aperto su viewport 375px
- **THEN** la griglia specs mostra 2 colonne (non 1), senza testi tagliati

#### Scenario: Ritorno alla lista
- **WHEN** l'utente torna indietro dal riepilogo
- **THEN** la lista riappare con gli stessi filtri, sort e checkbox confronto di prima
