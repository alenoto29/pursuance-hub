# Spec: simulator-page-embed (delta su base update-comparator-v2)

## ADDED Requirements

### Requirement: Gate sostituzione costanti nel campo intro
Prima del publish, su una pagina test WP SHALL essere verificato che il campo **intro** della pagina simulatore esegua la sostituzione delle costanti `$...$`. Verifica positiva → la CTA `ppn-cta-block-double` resta con i placeholder `$IT_*$` as-is. Verifica negativa (placeholder renderizzati come testo letterale) → la CTA MUST passare alla versione con valori risolti a testo pieno (stesso layout ppn, zero `$`), prima del publish. L'esito MUST essere annotato nel change (tasks).

#### Scenario: Campo intro sostituisce
- **WHEN** la pagina test mostra orari/stelle/testo al posto dei placeholder
- **THEN** il deliverable resta con `$IT_*$` e il gate è superato

#### Scenario: Campo intro non sostituisce
- **WHEN** la pagina test mostra `$IT_CTA_Stars$` come testo letterale
- **THEN** il deliverable passa ai valori risolti prima del publish

### Requirement: Separazione visiva intro editoriale e primo blocco funnel
In `deliverable-intro.html` il primo blocco del funnel (CAP) SHALL essere visivamente staccato dal paragrafo introduttivo (spazio verticale dedicato, ≥32px), così che descrizione e inizio del form si leggano come blocchi distinti sotto l'H1 manuale della pagina.

#### Scenario: Pagina a colpo d'occhio
- **WHEN** l'utente apre la pagina simulatore
- **THEN** H1 (WP), paragrafo intro e campo CAP appaiono come tre blocchi distinti, senza che il CAP sembri parte della descrizione
