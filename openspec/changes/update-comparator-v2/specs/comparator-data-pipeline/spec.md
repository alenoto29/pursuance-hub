# Spec delta: comparator-data-pipeline (update-comparator-v2)

## ADDED Requirements

### Requirement: Punteggi radar ancorati ai valori curati, mai saturi
I punteggi prof_luce e prof_gas SHALL usare i valori curati di `curated/radar_scores.json` (fonte: pagine x-or-y) per i fornitori che li hanno. Per i fornitori senza valore curato, lo script SHALL derivare il punteggio riscalandolo linearmente sull'intervallo dei valori curati. Nessun punteggio radar in output MUST essere 100 (cap 92); il build MUST fallire con assert se un valore ≥100 arriva in output.

#### Scenario: Fornitore con valore curato
- **WHEN** Enel ha prof_luce 85 in radar_scores.json
- **THEN** il dataset iniettato riporta 85, non un valore derivato

#### Scenario: Fornitore senza valore curato
- **WHEN** un fornitore non è presente in radar_scores.json
- **THEN** il suo punteggio derivato cade dentro l'intervallo dei valori curati, con massimo 92

#### Scenario: Guardia anti-100
- **WHEN** un qualsiasi punteggio radar calcolato risulta ≥100
- **THEN** la build fallisce indicando fornitore e asse incriminati

### Requirement: Condizioni fornitore curate per offerte partner scoperte
Un file `curated/partner_terms.json` SHALL contenere le condizioni per le offerte partner senza terms ARERA, raccolte one-shot dai siti fornitore. Ogni entry MUST avere `source_url`, `collected_at` e flag `generic` (true quando sono condizioni tipo del fornitore, non della singola offerta). Lo script SHALL merge-are queste condizioni nei terms dell'offerta corrispondente marcandone la provenienza. Lo script MUST stampare warning se `collected_at` è più vecchio di 90 giorni.

#### Scenario: Merge condizioni curate
- **WHEN** «Punto Fisso Luce» di Engie non ha terms ARERA ma ha entry in partner_terms.json
- **THEN** il dataset finale contiene i terms curati con flag di provenienza per il render

#### Scenario: Entry senza fonte
- **WHEN** una entry di partner_terms.json non ha source_url
- **THEN** la build fallisce (nessuna condizione non verificabile in pagina)

### Requirement: Build multi-variante da sorgente unica
`build_bundle.py` SHALL generare le varianti del bundle (lead-telefono, switch-funnel, headless per intro) da un'unica sorgente template, senza copie manuali divergenti. Le guardie esistenti (zero `$`, dimensione max) MUST applicarsi a ogni variante generata.

#### Scenario: Varianti coerenti
- **WHEN** un fix viene applicato alla sorgente e la build rigira
- **THEN** tutte le varianti generate contengono il fix

#### Scenario: Guardia su ogni variante
- **WHEN** una variante generata contiene il carattere `$`
- **THEN** la build fallisce indicando la variante incriminata
