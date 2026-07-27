# Spec: comparator-data-pipeline (delta su base add-verivox-comparator + update-comparator-v2)

## MODIFIED Requirements

### Requirement: Iniezione nel bundle con guardie
Lo step di build SHALL iniettare il dataset in ogni variante generata (lead, switch, headless) e MUST fallire (exit 1) se, in una qualunque variante: (a) un blocco `<script>` o `<style>` contiene il carattere `$` (divieto assoluto, invariato), (b) il markup fuori da script/style contiene un `$` che NON fa parte di un placeholder whitelisted `$IT_[A-Za-z_]+$`, (c) il file supera 500KB. Il messaggio di errore MUST indicare variante e contesto della violazione (script/style vs markup).

#### Scenario: Dollaro nel dataset
- **WHEN** un nome offerta contiene `$`
- **THEN** la build fallisce con messaggio che indica il campo incriminato

#### Scenario: Placeholder CTA legittimo
- **WHEN** il markup statico di una variante contiene `$IT_CTA_Testo$`
- **THEN** la build passa

#### Scenario: Dollaro fuori whitelist
- **WHEN** un `$IT_X$` compare dentro un `<script>`, o un `$99` compare nel markup
- **THEN** la build fallisce indicando variante e contesto
