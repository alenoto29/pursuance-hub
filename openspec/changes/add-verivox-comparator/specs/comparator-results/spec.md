# Spec: comparator-results

## ADDED Requirements

### Requirement: Benchmark box esplicito ed editabile
In cima ai risultati un box SHALL mostrare la tariffa di confronto usata per calcolare i risparmi: default = tariffa di riferimento ARERA (dal CSV PLACET/tutela dello snapshot) applicata al consumo dichiarato. Un bottone di modifica SHALL aprire un popup con dropdown fornitore → dropdown offerta (dal dataset); alla conferma tutti i risparmi in lista MUST ricalcolarsi client-side contro il nuovo benchmark.

#### Scenario: Default
- **WHEN** l'utente arriva ai risultati senza toccare il benchmark
- **THEN** il box mostra la tariffa di riferimento ARERA con costo mensile stimato sul suo consumo

#### Scenario: Benchmark personalizzato
- **WHEN** l'utente sceglie Enel → Flex Web dal popup
- **THEN** ogni card mostra il risparmio ricalcolato rispetto a quella offerta e il box riflette la scelta

### Requirement: Sidebar filtri
La sidebar SHALL offrire: filtro pricing_type (fisso/variabile), filtro fasce (monoraria/bioraria/multioraria), filtro energia verde, switch vista prezzo (mensile/annuale) e ordinamento (default, prezzo, rating fornitore, nome). I filtri MUST operare client-side sul dataset inline e aggiornare il conteggio risultati. Su mobile la sidebar SHALL collassare sopra i risultati.

#### Scenario: Filtro combinato
- **WHEN** l'utente seleziona "fisso" + "verde"
- **THEN** restano visibili solo le card fisse e verdi e il conteggio si aggiorna

#### Scenario: Vista annuale
- **WHEN** l'utente passa da mensile ad annuale
- **THEN** stime e risparmi su tutte le card si mostrano su base annua senza ricalcoli errati (annuale = mensile × 12 coerente)

### Requirement: Ordinamento default partner-first con disclosure
L'ordine default SHALL mostrare prima le offerte dei fornitori partner (etichettate "In evidenza — partner di papernest"), poi le altre per stima mensile crescente. Dentro il gruppo partner l'ordine è per stima crescente. Quando l'utente sceglie un ordinamento esplicito (prezzo/rating/nome), il boost partner MUST sparire. Il wording MUST NOT usare "migliore" (compliance: "adattata al tuo profilo").

#### Scenario: Default
- **WHEN** i risultati si aprono
- **THEN** le card partner sono in testa con label disclosure visibile

#### Scenario: Sort prezzo
- **WHEN** l'utente ordina per prezzo
- **THEN** la lista è per stima crescente pura, partner mescolati agli altri, label disclosure sempre visibile sulle card partner

### Requirement: Card offerta
Ogni card SHALL mostrare: logo (o monogramma fallback), nome fornitore + nome offerta, rating fornitore con numero recensioni, prezzo unitario (€/kWh o €/Smc; per variabili "PUN/PSV + spread"), quota fissa CCV €/mese, stima mensile "quota energia" (materia + CCV) visivamente dominante, risparmio vs benchmark, badge partner o non-partner, checkbox "Confronta", bottone "Dettagli" e CTA "Avanti". La stima MUST essere etichettata come quota energia (non bolletta totale) con rimando al breakdown.

#### Scenario: Card variabile
- **WHEN** un'offerta è indicizzata PUN + 0,0332
- **THEN** la card mostra lo spread esplicito e la stima calcolata con PUN corrente dal dataset

#### Scenario: Nessun rating
- **WHEN** un fornitore non ha rating raccolto ma ha commenti social
- **THEN** la card omette le stelle senza mostrare valori inventati
