# Spec: comparator-intake

## ADDED Requirements

### Requirement: Step iniziale raccoglie CAP, commodity e consumo
La prima schermata del comparatore SHALL chiedere: CAP (campo numerico 5 cifre), commodity da analizzare (toggle luce/gas), e consumo annuo. Il CAP MUST essere validato solo formalmente (5 cifre) e salvato nello stato JS; MUST NOT influenzare filtri o risultati.

#### Scenario: CAP invalido
- **WHEN** l'utente inserisce "123" e prova ad avanzare
- **THEN** il campo mostra errore e la schermata risultati non si apre

#### Scenario: CAP valido qualunque
- **WHEN** due utenti inseriscono CAP di città diverse a parità di altri input
- **THEN** vedono esattamente le stesse offerte e le stesse stime

### Requirement: Consumo diretto o stimato dal profilo casa
L'utente SHALL poter inserire il consumo annuo (kWh o Smc) direttamente, oppure dichiarare di non conoscerlo: in quel caso il sistema MUST stimarlo da size appartamento e numero persone con coefficienti deterministici inclusi nel dataset. Il valore risultante (diretto o stimato) SHALL essere visibile e modificabile dal benchmark box nella schermata risultati.

#### Scenario: Consumo noto
- **WHEN** l'utente inserisce 2700 kWh e avanza
- **THEN** tutte le stime usano 2700 kWh/anno

#### Scenario: Consumo ignoto
- **WHEN** l'utente sceglie "non lo so", seleziona trilocale e 3 persone
- **THEN** il sistema calcola un consumo stimato dai coefficienti e lo mostra esplicitamente come stima nella schermata risultati

### Requirement: Navigazione interna al bundle
Il passaggio intake → risultati SHALL avvenire dentro lo stesso blocco Gutenberg (nessun redirect, nessuna richiesta di rete), con pattern a schermate come switch-funnel.

#### Scenario: Avanzamento
- **WHEN** l'utente completa lo step 1
- **THEN** la schermata risultati appare senza ricaricamento pagina e senza chiamate di rete
