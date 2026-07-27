# Spec delta: comparator-results (update-comparator-v2)

## MODIFIED Requirements

### Requirement: Ordinamento default partner-first con disclosure
L'ordine default SHALL mostrare prima le offerte dei fornitori partner (etichettate «Partner papernest»), poi le altre per stima mensile crescente. Dentro il gruppo partner l'ordine è per stima crescente. Quando l'utente sceglie un ordinamento esplicito (prezzo/rating/nome), il boost partner MUST sparire. Il wording MUST NOT usare "migliore" (compliance: "adattata al tuo profilo").

#### Scenario: Default
- **WHEN** i risultati si aprono
- **THEN** le card partner sono in testa con label «Partner papernest» visibile

#### Scenario: Sort prezzo
- **WHEN** l'utente ordina per prezzo
- **THEN** la lista è per stima crescente pura, partner mescolati agli altri, label disclosure sempre visibile sulle card partner

#### Scenario: Wording badge
- **WHEN** una card o il riepilogo mostra il badge partner
- **THEN** il testo è «Partner papernest» (non «In evidenza — partner di papernest»)
