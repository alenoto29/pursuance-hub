# Spec: comparator-results (delta su base add-verivox-comparator + update-comparator-v2)

## ADDED Requirements

### Requirement: Loading progressivo prima dei risultati
Tra intake e risultati SHALL esistere una schermata di loading dedicata: spinner + step progressivi con spunta ("Analizziamo il tuo profilo" → "Confronto con le offerte dei partner" → "Preparo il tuo confronto"), durata totale ~2-2,5 secondi, attiva anche sui re-submit da "Modifica dati". Il loading MUST essere solo percettivo: nessun calcolo aggiuntivo, nessuna richiesta di rete, risultati identici a quelli senza delay. Presente in tutte le varianti (vive nel template).

#### Scenario: Primo submit
- **WHEN** l'utente conferma l'intake
- **THEN** vede spinner e step che si completano in sequenza per ~2s, poi i risultati

#### Scenario: Nessun effetto sui numeri
- **WHEN** il loading termina
- **THEN** offerte, ordine e stime sono identici a quelli calcolati al momento del submit

### Requirement: Loghi fornitori da fonte curata
Il bundle SHALL contenere una mappa statica fornitore → URL logo costruita da `curated/loghi_fornitori_wordpress.md` (26 fornitori, URL CDN WP fornite da Alessandro 2026-07-16), con alias risolti verso i nomi fornitore del dataset (es. "Eni Plenitude" ↔ "Plenitude") e scelta esplicita per i fornitori con due varianti (Plenitude con scritta; Acea quadrata). Il logo SHALL apparire nelle card offerta, nelle intestazioni colonna della tabella confronto e nella card riepilogo. Fornitore fuori lista → monogramma colorato deterministico. Le immagini MUST avere box a dimensioni fisse (`object-fit:contain`, nessun layout shift) e `alt` col nome fornitore.

#### Scenario: Fornitore in lista
- **WHEN** una card Octopus Energy è visibile
- **THEN** mostra il logo dalla URL CDN del file curato

#### Scenario: Fornitore fuori lista
- **WHEN** un fornitore del dataset non è nel file loghi
- **THEN** la card mostra il monogramma colorato, mai un'immagine rotta

#### Scenario: Copertura completa
- **WHEN** la lista risultati è renderizzata
- **THEN** ogni card mostra logo o monogramma; nessuna card senza identità visiva

### Requirement: Spacing coerente tra le schermate
Tutte le schermate SHALL usare la stessa scala di spacing (variabili CSS condivise) per i salti tra blocchi. Nella schermata risultati MUST NOT esserci gap anomalo tra "Modifica dati" / heading e il primo contenuto (benchmark box / lista offerte).

#### Scenario: Risultati compatti
- **WHEN** la schermata risultati si apre
- **THEN** tra "Modifica dati", heading e benchmark box c'è lo spacing di scala, senza vuoti percepibili come errore
