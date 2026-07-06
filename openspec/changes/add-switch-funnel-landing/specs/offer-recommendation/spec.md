# Spec: offer-recommendation

## ADDED Requirements

### Requirement: Catalogo offerte baked-in dal normalizzatore harness
Il blocco SHALL includere inline (a build time) il catalogo offerte generato da `work/seo/conversion-harness/scripts/normalize_ops_offers.py`, filtrato a segmento B2C e `is_currently_available = Yes`, con data snapshot della fonte.

#### Scenario: Rigenerazione catalogo
- **WHEN** il CSV Ops viene aggiornato e il build viene rieseguito
- **THEN** il bundle inline riflette le nuove offerte/prezzi e riporta la nuova data snapshot

#### Scenario: Nessuna dipendenza runtime
- **WHEN** la pagina viene caricata
- **THEN** le offerte sono disponibili senza alcuna fetch di rete

### Requirement: Ranking client-side sui consumi reali
Il sistema SHALL calcolare per ogni offerta il costo annuo stimato usando i consumi reali stimati dello user (non assunzioni fisse di catalogo) — prezzo unitario effettivo × consumo + quota fissa annualizzata — e ordinare le offerte per costo crescente.

#### Scenario: Ordinamento deterministico
- **WHEN** due user inseriscono gli stessi dati
- **THEN** ottengono le stesse offerte nello stesso ordine con gli stessi importi

#### Scenario: Filtro per tipo fornitura
- **WHEN** lo user ha scelto solo luce (o solo gas)
- **THEN** vengono mostrate solo offerte del tipo corrispondente

### Requirement: Card offerta con risparmio e compliance
Ogni offerta mostrata SHALL presentare fornitore, nome offerta, tipo prezzo (fisso/variabile), costo mensile/annuo stimato e risparmio rispetto alla spesa attuale dichiarata; il wording SHALL usare "offerta adattata al tuo profilo" e MAI "offerta migliore", con disclaimer di stima indicativa.

#### Scenario: Visualizzazione card
- **WHEN** la schermata offerte viene mostrata
- **THEN** ogni card riporta fornitore, offerta, tipo prezzo, stima mensile/annua e delta di risparmio, e nella schermata è presente il disclaimer di stima

#### Scenario: Selezione offerta
- **WHEN** lo user seleziona un'offerta
- **THEN** l'offerta scelta viene registrata nello stato del funnel e il funnel avanza allo step dati 1 (intestatario)
