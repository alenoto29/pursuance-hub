# Spec delta: offer-detail-tabs (update-comparator-v2)

## MODIFIED Requirements

### Requirement: Tab Prezzo — breakdown bolletta completa
Il tab Prezzo SHALL mostrare il calcolo riga per riga stile Verivox: consumo dichiarato × prezzo unitario, quota fissa CCV annuale, subtotale quota energia (= stima card), poi le componenti regolate parametrizzate sul consumo (trasporto e gestione contatore t1/t2/t3, oneri di sistema ASOS+ARIM, imposte con esenzione primi 150 kWh mensili residenti / scaglioni accise gas, IVA 10%), e il totale stimato bolletta completa mensile e annuale. Ogni riga MUST derivare dai parametri nel dataset; il tab SHALL chiudere con nota fonte (ARERA/GME/Snam) e data snapshot. Il testo visibile in pagina MUST NOT citare fonti o processi interni (O&R, Ops).

#### Scenario: Coerenza card-breakdown
- **WHEN** il tab Prezzo è aperto
- **THEN** il subtotale quota energia coincide al centesimo con la stima mostrata sulla card

#### Scenario: Componenti regolate
- **WHEN** l'utente ha dichiarato 2700 kWh/anno
- **THEN** trasporto, oneri e imposte sono calcolati su 2700 kWh (non su valori fissi di esempio) e il totale supera la sola quota energia

#### Scenario: Nessun riferimento interno
- **WHEN** si cerca "O&R" o "Ops" nel testo renderizzato di qualsiasi tab o nota
- **THEN** non esiste alcuna occorrenza

### Requirement: Tab Condizioni contrattuali
Il tab SHALL mostrare, dalle descrizioni ARERA nel dataset: durata/rinnovo, garanzia di prezzo (per i fissi), modalità di attivazione, modalità di pagamento, eventuali vincoli dichiarati, e link all'offerta del venditore quando presente nell'XML. Per le offerte senza terms ARERA (offerte partner non pubblicate sul Portale Offerte), il tab SHALL mostrare le condizioni dal file curato `partner_terms.json`: condizioni della singola offerta raccolte dal sito del fornitore quando reperibili, altrimenti condizioni tipo del fornitore accompagnate da nota esplicita «condizioni tipo del fornitore». Campi assenti da ogni fonte MUST essere omessi, mai riempiti con valori presunti.

#### Scenario: Campo mancante
- **WHEN** un'offerta non ha durata dichiarata nell'export
- **THEN** la riga durata non compare (nessun "12 mesi" di default)

#### Scenario: Offerta partner con condizioni dal sito fornitore
- **WHEN** l'utente apre il tab Condizioni di un'offerta Engie senza terms ARERA ma con condizioni raccolte dal sito Engie
- **THEN** il tab mostra le condizioni raccolte con link alla scheda ufficiale del venditore

#### Scenario: Offerta partner con sole condizioni tipo
- **WHEN** un'offerta partner ha solo condizioni generiche del fornitore
- **THEN** il tab le mostra con la nota «condizioni tipo del fornitore» ben visibile

### Requirement: Tab Recensioni
Il tab SHALL mostrare: rating medio e numero recensioni con distribuzione per cluster (dalle pagine `/recensioni/` papernest, con link alla pagina), e i commenti social dal dataset con testo, autore, badge piattaforma (Reddit/X/YouTube/Facebook) e link alla fonte. Le barre dei cluster MUST essere colorate per fascia di punteggio: verde per ≥7.5, giallo per 6–7.4, rosso per <6 (token CAT success/yellow/error). Al massimo 3 commenti SHALL essere visibili inizialmente; se ce ne sono altri, un bottone «mostra altri» SHALL espanderli. MUST essere presente il disclaimer che i commenti provengono da fonti pubbliche e non sono verificati da papernest. MUST NOT esistere rating o commenti senza fonte.

#### Scenario: Commenti con fonte
- **WHEN** il tab Recensioni di Iren è aperto
- **THEN** ogni commento ha link cliccabile alla fonte originale e il rating linka alla pagina /recensioni/ di Iren

#### Scenario: Barre colorate per fascia
- **WHEN** un fornitore ha cluster con valori 7.6, 6.8 e 5.4
- **THEN** le tre barre sono rispettivamente verde, gialla e rossa

#### Scenario: Commenti troncati
- **WHEN** un fornitore ha 6 commenti nel dataset
- **THEN** solo i primi 3 sono visibili e «mostra altri» rivela i restanti 3

#### Scenario: Pochi commenti
- **WHEN** un fornitore ha 2 commenti nel dataset
- **THEN** entrambi sono visibili e il bottone «mostra altri» non compare

### Requirement: Tab Fornitore con radar compare
Il tab SHALL mostrare la scheda provider (dati da `providers.json`: sede, anno fondazione, dimensioni — solo campi sourced) e il modulo radar a 5 assi (Notorietà brand, Servizio clienti, Profondità offerte luce, Profondità offerte gas, Ranking fornitore) come DUE card separate affiancate stile x-or-y: ciascuna con header nel colore brand del fornitore, nome fornitore, pentagono singolo con punteggi sui vertici. La prima card è il fornitore corrente; la seconda è pilotata dal dropdown «Confronta con». Le due card MUST restare affiancate sulla stessa riga (50/50) anche su mobile. I pentagoni MUST essere disegnati da JS dai punteggi nel dataset.

#### Scenario: Confronto radar
- **WHEN** l'utente apre il tab Fornitore di Engie e seleziona "Octopus" dal dropdown
- **THEN** appaiono due card affiancate — pentagono Engie nel colore Engie, pentagono Octopus nel colore proprio — ciascuna con i propri punteggi sui vertici

#### Scenario: Radar mobile stessa riga
- **WHEN** il tab Fornitore è aperto su viewport 375px
- **THEN** le due card pentagono restano affiancate sulla stessa riga, leggibili, senza sovrapposizione di etichette

#### Scenario: Punteggio derivato
- **WHEN** un fornitore ha punteggi con source "derived"
- **THEN** i valori mostrati provengono dal file curato generato dallo script, identici tra sessioni
