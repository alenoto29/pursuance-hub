# Spec delta: comparator-intake (update-comparator-v2)

## MODIFIED Requirements

### Requirement: Consumo diretto o stimato dal profilo casa
Il campo consumo annuo (kWh o Smc) SHALL essere visibile di default nella schermata intake, senza selezioni preliminari. Sotto il campo, un'azione secondaria «Non lo so, aiutami a stimarlo» SHALL aprire il pannello di stima (tipologia casa, persone, usi energetici) nascondendo il campo diretto; un'azione inversa SHALL riportare al campo diretto. La stima MUST usare coefficienti deterministici inclusi nel dataset. Il valore risultante (diretto o stimato) SHALL essere visibile e modificabile dal benchmark box nella schermata risultati.

#### Scenario: Consumo noto — percorso primario
- **WHEN** l'utente apre il comparatore
- **THEN** il campo consumo annuo è già visibile e compilabile senza click aggiuntivi

#### Scenario: Consumo noto
- **WHEN** l'utente inserisce 2700 kWh e avanza
- **THEN** tutte le stime usano 2700 kWh/anno

#### Scenario: Consumo ignoto
- **WHEN** l'utente clicca «Non lo so, aiutami a stimarlo», seleziona appartamento e 2-3 persone
- **THEN** il pannello stima sostituisce il campo diretto, il sistema calcola il consumo dai coefficienti e lo mostra esplicitamente come stima

#### Scenario: Ritorno al campo diretto
- **WHEN** l'utente ha aperto la stima e clicca l'azione per tornare all'inserimento diretto
- **THEN** il campo consumo riappare e i valori del pannello stima non vengono usati
