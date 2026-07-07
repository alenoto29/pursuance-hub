# Spec: further-summary

## ADDED Requirements

### Requirement: Riepilogo completo dell'offerta scelta
Il click su "Avanti" di una card (o dalla tabella confronto) SHALL aprire una schermata riepilogo inline (stile Verivox confirmation card) con: fornitore + logo, nome offerta, stima mensile quota energia e stima bolletta completa, risparmio vs benchmark, tabella dettagli (prezzo unitario, CCV, pricing_type, fasce, durata/garanzia, verde), badge partner/non-partner e nota metodologia. Il wording MUST usare "adattata al tuo profilo", mai "migliore". Un bottone indietro SHALL riportare alla lista senza perdere filtri e selezioni.

#### Scenario: Apertura riepilogo
- **WHEN** l'utente clicca "Avanti" su un'offerta
- **THEN** il riepilogo mostra tutti i dati dell'offerta coerenti con card e dettagli

#### Scenario: Ritorno alla lista
- **WHEN** l'utente torna indietro dal riepilogo
- **THEN** la lista riappare con gli stessi filtri, sort e checkbox confronto di prima

### Requirement: Doppia CTA di conversione
Il riepilogo SHALL offrire due CTA: (1) telefono verso il team sales, (2) bottone che apre il form lead riusato dal conversion-harness switch-funnel, a partire dallo step anagrafica (nome, cognome, contatti in poi). Il form MUST comportarsi come nello switch-funnel: submit stub, nessun dato lascia la pagina finché non esiste endpoint reale; l'offerta scelta e i dati intake (CAP, consumo) SHALL essere allegati allo stato del lead.

#### Scenario: CTA telefono
- **WHEN** l'utente clicca la CTA telefono
- **THEN** parte il tel: verso il numero sales papernest

#### Scenario: CTA form
- **WHEN** l'utente clicca la seconda CTA
- **THEN** appare il form anagrafica inline già associato all'offerta scelta, senza redirect

#### Scenario: Submit stub
- **WHEN** l'utente completa e invia il form
- **THEN** nessuna richiesta di rete parte e la conferma mostra lo stato stub come nello switch-funnel
