# Spec: comparator-switch-funnel

## ADDED Requirements

### Requirement: Variante bundle con funnel switch completo
Una seconda variante del bundle (`comparator-switch.html`) SHALL essere identica alla variante lead in tutto tranne la schermata riepilogo: al posto di CTA telefono + «fatti richiamare», un bottone primario «Prosegui con questa offerta» SHALL avviare inline il form del conversion-harness switch-funnel (dallo step anagrafica in poi: nome, cognome, contatti, dati fornitura, IBAN). Le due varianti MUST essere generate dalla stessa sorgente build (nessuna copia manuale).

#### Scenario: Prosegui con questa offerta
- **WHEN** nella variante switch l'utente clicca «Prosegui con questa offerta» dal riepilogo
- **THEN** il form multi-step appare inline, già associato all'offerta scelta, senza redirect né chiamate di rete

#### Scenario: Variante lead invariata
- **WHEN** l'utente usa la variante lead (`comparator.html`)
- **THEN** la schermata riepilogo mostra CTA telefono + form richiamata come oggi, nessun form IBAN

### Requirement: Form switch senza collisioni e con submit stub
Il form importato dal conversion-harness MUST usare prefissi di classe/ID propri del comparatore (`cmp-`), mai le classi originali dello switch-funnel, per permettere coesistenza sulla stessa installazione WP. Il submit MUST essere stub: nessun dato lascia la pagina; lo stato finale (offerta scelta, dati intake CAP/consumo, campi form) SHALL essere serializzato in un punto unico e documentato del JS, pronto per l'aggancio Salesforce da parte di terzi.

#### Scenario: Nessuna collisione classi
- **WHEN** si cercano le classi `.ckq-` o gli ID dello switch-funnel originale nella variante switch
- **THEN** non esiste alcuna occorrenza

#### Scenario: Submit stub
- **WHEN** l'utente completa e invia il form
- **THEN** nessuna richiesta di rete parte, la conferma appare, e lo stato lead completo è disponibile nel punto di aggancio documentato

#### Scenario: Guardie build
- **WHEN** la variante switch viene generata
- **THEN** rispetta le stesse guardie del bundle principale (zero `$`, size max, zero fetch runtime)
