# Spec: comparator-intake (delta su base add-verivox-comparator + update-comparator-v2)

## MODIFIED Requirements

### Requirement: Navigazione interna al bundle
Il passaggio intake → risultati SHALL avvenire dentro lo stesso blocco (nessun redirect, nessuna richiesta di rete), con pattern a schermate come switch-funnel, transitando SEMPRE per la schermata di loading progressivo (vedi `comparator-results`). Il calcolo dei risultati resta deterministico e client-side; il loading è solo percettivo. La separazione visiva tra intro editoriale e primo blocco del funnel è specificata in `simulator-page-embed`.

#### Scenario: Avanzamento
- **WHEN** l'utente completa lo step 1
- **THEN** appare la schermata di loading e poi i risultati, senza ricaricamento pagina e senza chiamate di rete

#### Scenario: Re-submit dopo modifica dati
- **WHEN** l'utente torna a "Modifica dati" e riconferma
- **THEN** la schermata di loading riappare prima dei nuovi risultati
