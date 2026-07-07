# Spec: offer-detail-tabs

## ADDED Requirements

### Requirement: Dettagli espandibili con 4 tab
Il bottone "Dettagli" di ogni card SHALL espandere un pannello con 4 tab: Prezzo, Condizioni contrattuali, Recensioni, Fornitore. Il contenuto MUST essere renderizzato da JS a partire dal dataset inline (non HTML statico duplicato per card). Nessun tab energy sources.

#### Scenario: Apertura dettagli
- **WHEN** l'utente clicca "Dettagli" su una card
- **THEN** il pannello si espande sotto la card con tab Prezzo attivo

### Requirement: Tab Prezzo — breakdown bolletta completa
Il tab Prezzo SHALL mostrare il calcolo riga per riga stile Verivox: consumo dichiarato × prezzo unitario, quota fissa CCV annuale, subtotale quota energia (= stima card), poi le componenti regolate parametrizzate sul consumo secondo la metodologia O&R (trasporto e gestione contatore t1/t2/t3, oneri di sistema ASOS+ARIM, imposte con esenzione primi 150 kWh mensili residenti / scaglioni accise gas, IVA 10%), e il totale stimato bolletta completa mensile e annuale. Ogni riga MUST derivare dai parametri nel dataset; il tab SHALL chiudere con nota fonte (ARERA/GME/Snam) e data snapshot.

#### Scenario: Coerenza card-breakdown
- **WHEN** il tab Prezzo è aperto
- **THEN** il subtotale quota energia coincide al centesimo con la stima mostrata sulla card

#### Scenario: Componenti regolate
- **WHEN** l'utente ha dichiarato 2700 kWh/anno
- **THEN** trasporto, oneri e imposte sono calcolati su 2700 kWh (non su valori fissi di esempio) e il totale supera la sola quota energia

### Requirement: Tab Condizioni contrattuali
Il tab SHALL mostrare, dalle descrizioni ARERA nel dataset: durata/rinnovo, garanzia di prezzo (per i fissi), modalità di attivazione, modalità di pagamento, eventuali vincoli dichiarati, e link all'offerta del venditore quando presente nell'XML. Campi assenti nell'XML MUST essere omessi, mai riempiti con valori presunti.

#### Scenario: Campo mancante
- **WHEN** un'offerta non ha durata dichiarata nell'export
- **THEN** la riga durata non compare (nessun "12 mesi" di default)

### Requirement: Tab Recensioni
Il tab SHALL mostrare: rating medio e numero recensioni con distribuzione per cluster (dalle pagine `/recensioni/` papernest, con link alla pagina), e i top N commenti social dal dataset con testo, autore, badge piattaforma (Reddit/X/YouTube/Facebook) e link alla fonte. MUST essere presente il disclaimer che i commenti provengono da fonti pubbliche e non sono verificati da papernest. MUST NOT esistere rating o commenti senza fonte.

#### Scenario: Commenti con fonte
- **WHEN** il tab Recensioni di Iren è aperto
- **THEN** ogni commento ha link cliccabile alla fonte originale e il rating linka alla pagina /recensioni/ di Iren

### Requirement: Tab Fornitore con radar compare
Il tab SHALL mostrare la scheda provider (dati da `providers.json`: sede, anno fondazione, dimensioni — solo campi sourced) e, accanto, il modulo radar `ppn-radar-compare` a 5 assi (Notorietà brand, Servizio clienti, Profondità offerte luce, Profondità offerte gas, Ranking fornitore) con il fornitore corrente pre-caricato e un dropdown per scegliere il secondo fornitore da sovrapporre. I pentagoni MUST essere disegnati da JS dai punteggi in `radar_scores.json`.

#### Scenario: Confronto radar
- **WHEN** l'utente apre il tab Fornitore di Engie e seleziona "Octopus" dal dropdown
- **THEN** il radar mostra i due pentagoni sovrapposti con legenda e punteggi di entrambi

#### Scenario: Punteggio derivato
- **WHEN** un fornitore ha punteggi con source "derived"
- **THEN** i valori mostrati provengono dal file curato generato dallo script, identici tra sessioni
