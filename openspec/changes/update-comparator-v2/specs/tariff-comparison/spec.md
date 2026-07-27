# Spec delta: tariff-comparison (update-comparator-v2)

## MODIFIED Requirements

### Requirement: Selezione offerte da confrontare
Ogni card SHALL avere un checkbox "Confronta". Su desktop, alla prima selezione SHALL apparire una barra sticky con il conteggio selezionate e il bottone "Confronta (N)". Su mobile (<768px), al posto della barra SHALL apparire una pill compatta «Confronta (N)» in `position:fixed`, posizionata SOPRA la CTA sticky di prodotto (numero telefono) tramite offset configurabile via CSS variable, visibile da 1+ selezione e nascosta a 0 — senza dover scorrere a fine lista. Il limite è 3 offerte: al tentativo di selezionarne una quarta il sistema MUST impedirlo e comunicarlo (nessuna sostituzione silenziosa).

#### Scenario: Selezione
- **WHEN** l'utente spunta 2 offerte
- **THEN** la barra sticky (desktop) o la pill fissa (mobile) mostra "Confronta (2)" attivo

#### Scenario: Pill visibile subito su mobile
- **WHEN** su viewport 375px l'utente spunta la prima offerta in cima alla lista
- **THEN** la pill «Confronta (1)» appare subito fissa in basso, sopra la CTA prodotto, senza scroll

#### Scenario: Pill sparisce
- **WHEN** l'utente deseleziona tutte le offerte
- **THEN** la pill scompare

#### Scenario: Limite
- **WHEN** 3 offerte sono selezionate e l'utente ne spunta una quarta
- **THEN** il checkbox non si attiva e un messaggio spiega il limite di 3

### Requirement: Tabella confronto side-by-side
Il bottone "Confronta" SHALL aprire una vista confronto con una colonna per offerta selezionata e righe: fornitore + offerta, rating, prezzo unitario, CCV, stima mensile quota energia, stima bolletta completa, risparmio vs benchmark, pricing_type, fasce, verde, durata/garanzia prezzo, badge partner. Su mobile (<768px) la vista MUST essere a card impilate (una card per offerta con le stesse righe label/valore), senza scroll orizzontale e senza elementi tagliati. I testi lunghi (es. garanzia prezzo) MUST essere troncati con ellissi (~120 caratteri) sia in tabella sia nelle card; il testo completo resta nel tab Condizioni. I valori MUST coincidere con quelli mostrati su card e tab Prezzo. Dalla vista confronto l'utente SHALL poter aprire il Further di una delle offerte o rimuoverla dal confronto.

#### Scenario: Coerenza valori
- **WHEN** la vista confronto è aperta
- **THEN** ogni valore coincide con la card e il breakdown della stessa offerta

#### Scenario: Mobile senza tagli
- **WHEN** l'utente apre il confronto con 3 offerte su viewport 375px
- **THEN** vede 3 card impilate complete, con bottoni Rimuovi/Avanti interamente visibili e nessuno scroll orizzontale

#### Scenario: Testo lungo troncato
- **WHEN** un'offerta ha una garanzia prezzo descritta in 400 caratteri
- **THEN** la cella/riga mostra il testo troncato con ellissi e il tab Condizioni conserva il testo completo

#### Scenario: Rimozione
- **WHEN** l'utente rimuove un'offerta dalla vista confronto
- **THEN** la colonna/card sparisce e il conteggio si aggiorna
