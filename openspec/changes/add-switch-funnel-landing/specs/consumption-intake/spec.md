# Spec: consumption-intake

## ADDED Requirements

### Requirement: Bivio di ingresso OCR/manuale
La prima schermata dopo l'hero SHALL offrire due percorsi: "Analizza la bolletta" (upload) e "Inserisci i consumi" (manuale).

<!-- Riconciliato 2026-07-06 (archive di add-bill-text-extraction): il percorso upload NON è più
     stub — l'estrazione text-layer client-side è specificata dalla capability `bill-text-extraction`
     (openspec/specs/bill-text-extraction/spec.md). Qui resta solo il bivio. -->

#### Scenario: Scelta percorso manuale
- **WHEN** lo user sceglie "Inserisci i consumi"
- **THEN** il funnel entra nella sequenza di raccolta consumi manuale

#### Scenario: Percorso upload
- **WHEN** lo user seleziona o trascina un file nella dropzone
- **THEN** nessun byte del file viene inviato in rete e il funnel procede secondo la capability `bill-text-extraction` (estrazione client-side con gate qualità; fallimento → percorso manuale senza vicolo cieco)

### Requirement: Raccolta scelte one-tap con auto-advance
Le domande a scelta discreta (tipo fornitura luce/gas/entrambe, tipo casa, numero persone, uso energia) SHALL essere una per schermata; il tap su un'opzione registra la risposta e avanza automaticamente senza bottone di conferma.

#### Scenario: Tap su opzione
- **WHEN** lo user tocca un'opzione in una schermata a scelta
- **THEN** l'opzione risulta selezionata e il funnel avanza alla schermata successiva senza ulteriori interazioni

### Requirement: Form consumi in una schermata
I campi digitati del profilo consumi (spesa mensile attuale, regione, fornitore attuale) SHALL essere raggruppati in un'unica schermata con validazione inline.

#### Scenario: Campi mancanti
- **WHEN** lo user tenta di avanzare con spesa, regione o fornitore mancanti/invalidi
- **THEN** i soli campi problematici vengono evidenziati con messaggio d'errore e il funnel non avanza

### Requirement: Stima consumi deterministica
Il sistema SHALL calcolare kWh/anno (e Smc/anno se gas incluso) dai dati raccolti con formula deterministica client-side e mostrare il profilo consumo stimato prima delle offerte.

#### Scenario: Profilo calcolato
- **WHEN** lo user completa la raccolta consumi
- **THEN** il funnel mostra kWh (e Smc) stimati annui e la spesa attuale annualizzata, valori riproducibili a parità di input
