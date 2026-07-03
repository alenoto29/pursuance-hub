# Spec: funnel-shell

## ADDED Requirements

### Requirement: Blocco Gutenberg autocontenuto
La landing SHALL essere un singolo file HTML (markup + CSS + JS inline) incollabile in un blocco Gutenberg HTML di WordPress papernest, senza plugin, librerie esterne, font esterni o richieste di rete a runtime.

#### Scenario: Incolla in blocco Gutenberg
- **WHEN** il file HTML viene incollato in un blocco Gutenberg HTML e la pagina viene pubblicata
- **THEN** il funnel si renderizza e funziona senza errori console e senza alcuna richiesta di rete verso servizi esterni

#### Scenario: Vincoli JS WordPress
- **WHEN** si ispeziona il sorgente del blocco
- **THEN** tutto il JS è wrappato in `setTimeout(fn, 300)` + try/catch, non esistono handler inline (`onclick`/`onchange`) e i radio gate sono dentro wrapper `<div>` (mai figli diretti del root)

### Requirement: Nessun carattere dollaro nel bundle
Il file HTML consegnato NON SHALL contenere il carattere `$` in alcuna posizione (JS, CSS, commenti, dati inline): il sistema costanti WordPress papernest interpreta le coppie `$...$` come placeholder e corrompe il contenuto intermedio.

#### Scenario: Audit pre-consegna
- **WHEN** si esegue `grep -c '\$'` sul file consegnato
- **THEN** il conteggio è 0

#### Scenario: Sopravvivenza in produzione
- **WHEN** il file è incollato in un blocco Gutenberg su papernest.it e la pagina è pubblicata
- **THEN** il JS del funnel arriva al browser sintatticamente intatto e il funnel si avvia

### Requirement: Namespace CSS dedicato
Tutte le classi CSS e gli ID SHALL usare il prefisso `swf-`; nessun selettore generico (tag-only o classi non prefissate) SHALL essere introdotto.

#### Scenario: Coesistenza con altri blocchi
- **WHEN** il blocco è pubblicato su una pagina che contiene altri blocchi papernest (es. quiz `.ckq-`)
- **THEN** nessuna regola CSS o listener JS del funnel altera elementi esterni al proprio root

### Requirement: Navigazione a schermate con progress persistente
Il funnel SHALL mostrare una schermata alla volta con progress bar sempre visibile e navigazione indietro disponibile da ogni schermata successiva alla prima, senza perdita dei dati già inseriti.

#### Scenario: Avanzamento
- **WHEN** lo user completa una schermata
- **THEN** la schermata successiva appare, la progress bar avanza e lo scroll torna in cima al funnel

#### Scenario: Torna indietro
- **WHEN** lo user torna a una schermata precedente e poi riavanza
- **THEN** i valori già inseriti sono ancora presenti e selezionati

### Requirement: Responsive mobile e desktop
Il layout SHALL essere pienamente usabile da 360px a desktop, con target touch adeguati su mobile.

#### Scenario: Viewport mobile
- **WHEN** la pagina è visualizzata a 360-420px di larghezza
- **THEN** ogni schermata è fruibile senza scroll orizzontale e i controlli tap hanno target ≥ 44px

### Requirement: Conformità design system papernest
Tutto il CSS SHALL usare i token del design system papernest e SHALL passare il gate ppn-design-system prima della consegna; i token non vengono mai sovrascritti.

#### Scenario: Gate design system
- **WHEN** il CSS del blocco viene sottoposto al gate ppn-design-system
- **THEN** il gate passa senza violazioni sui token (colori, spacing, radius, font)
