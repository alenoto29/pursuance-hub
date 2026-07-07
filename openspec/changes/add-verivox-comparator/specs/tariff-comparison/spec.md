# Spec: tariff-comparison

## ADDED Requirements

### Requirement: Selezione offerte da confrontare
Ogni card SHALL avere un checkbox "Confronta". Alla prima selezione SHALL apparire una barra sticky con il conteggio selezionate e il bottone "Confronta (N)". Il limite è 3 offerte: al tentativo di selezionarne una quarta il sistema MUST impedirlo e comunicarlo (nessuna sostituzione silenziosa).

#### Scenario: Selezione
- **WHEN** l'utente spunta 2 offerte
- **THEN** la barra sticky mostra "Confronta (2)" attivo

#### Scenario: Limite
- **WHEN** 3 offerte sono selezionate e l'utente ne spunta una quarta
- **THEN** il checkbox non si attiva e un messaggio spiega il limite di 3

### Requirement: Tabella confronto side-by-side
Il bottone "Confronta" SHALL aprire una vista tabella con una colonna per offerta selezionata e righe: fornitore + offerta, rating, prezzo unitario, CCV, stima mensile quota energia, stima bolletta completa, risparmio vs benchmark, pricing_type, fasce, verde, durata/garanzia prezzo, badge partner. I valori MUST coincidere con quelli mostrati su card e tab Prezzo. Dalla tabella l'utente SHALL poter aprire il Further di una delle offerte o rimuoverla dal confronto.

#### Scenario: Coerenza valori
- **WHEN** la tabella confronto è aperta
- **THEN** ogni valore coincide con la card e il breakdown della stessa offerta

#### Scenario: Rimozione
- **WHEN** l'utente rimuove un'offerta dalla tabella
- **THEN** la colonna sparisce e il conteggio nella barra si aggiorna
