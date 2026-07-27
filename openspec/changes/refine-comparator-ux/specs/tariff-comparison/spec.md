# Spec: tariff-comparison (delta su base add-verivox-comparator + update-comparator-v2)

## MODIFIED Requirements

### Requirement: Selezione offerte da confrontare
Ogni card SHALL avere un checkbox "Confronta". Alla prima selezione SHALL apparire un controllo di confronto **ancorato al viewport** (`position:fixed`): su desktop la barra con conteggio e bottone "Confronta (N)", su mobile la pill compatta (invariata da v2). Il controllo MUST essere visibile appena selezionata la prima offerta, a prescindere dalla posizione di scroll. Limite 3 offerte: al tentativo di selezionarne una quarta il sistema MUST impedirlo e comunicarlo.

#### Scenario: Barra visibile subito su desktop
- **WHEN** l'utente su desktop spunta la prima offerta a metà lista
- **THEN** la barra appare fissa in basso nel viewport senza dover scrollare a fondo pagina

#### Scenario: Limite
- **WHEN** 3 offerte sono selezionate e l'utente ne spunta una quarta
- **THEN** il checkbox non si attiva e un messaggio spiega il limite di 3

### Requirement: Tabella confronto side-by-side
Il bottone "Confronta" SHALL aprire UNA vista tabella per tutti i viewport: una colonna per offerta selezionata, righe come da base spec, valori coincidenti con card e tab Prezzo. Le colonne offerta MUST restare affiancate sulla stessa riga anche su mobile (scroll orizzontale dentro il wrapper, MAI impilate) — questo ANNULLA il render a card impilate mobile introdotto da update-comparator-v2 (task 2.7), il cui markup e CSS MUST essere rimossi. La struttura colonne MUST essere definita via classi CSS, non inline style. Il troncamento dei testi lunghi (garanzia prezzo) resta.

#### Scenario: Mobile side-by-side
- **WHEN** l'utente apre il confronto con 3 offerte da mobile (375px)
- **THEN** le 3 colonne sono affiancate e scorribili orizzontalmente, mai una sopra l'altra

#### Scenario: Nessun residuo card impilate
- **WHEN** si ispeziona il bundle
- **THEN** markup e CSS del render card mobile non esistono più

#### Scenario: Coerenza valori
- **WHEN** la tabella confronto è aperta
- **THEN** ogni valore coincide con la card e il breakdown della stessa offerta

## ADDED Requirements

### Requirement: CTA incollata sopra la tabella confronto
La schermata confronto SHALL mostrare la coppia CTA papernest (`ppn-cta-block-double`, varianti `show-call-opened`/`show-call-closed`) come markup statico immediatamente sopra la tabella, senza gap, con comportamento sticky-top best-effort (degrado accettabile: statica in cima). La CTA MUST NOT essere generata da JS (vincolo placeholder `$IT_*$`, vedi `comparator-data-pipeline`). Se la doppia istanza ppn (confronto + riepilogo) rompe il wcb sulla pagina test, il fallback è CTA solo nel riepilogo + bottone-anchor nel confronto.

#### Scenario: CTA presente sopra il confronto
- **WHEN** la schermata confronto si apre (desktop o mobile)
- **THEN** la CTA papernest è adiacente al bordo superiore della tabella, prima riga visibile della schermata
