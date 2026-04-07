---
name: cta-simulatore
description: "Genera e modifica la CTA quiz compatta (cta-simulatore.html) per la landing check-up bollette. Mini-quiz 4 step che raccoglie dati utente e rimanda alla landing page con pre-fill. Attivare quando Alessandro chiede: modifica CTA simulatore, aggiorna box quiz, cambia step CTA, aggiungi step, modifica redirect CTA, aggiorna handoff quiz."
---

# CTA Simulatore — Quiz compatto per redirect a landing

Genera e modifica il box quiz compatto (`cta-simulatore.html`) usato come costante WP in altre pagine per rimandare traffico alla landing check-up bollette con dati pre-compilati.

## Intent
- Obiettivo: mantenere la CTA sincronizzata con il quiz principale, raccogliere i primi 4 step e fare handoff pulito alla landing per step 5
- Ottimizza per: handoff senza perdita dati > compattezza (max 468px) > estetica
- Sacrifica: completezza del quiz (step 5 resta sulla landing per dare tempo al Sheet di caricare)
- Successo: l'utente compila 4 step nella CTA, arriva alla landing, vede step 5 pre-compilato con step 1-4, compila solo spesa/regione/fornitore
- Fallimento: dati persi nel redirect, utente deve ricompilare, o vede lo step sbagliato sulla landing

## Gotchas

**Sibling combinator obbligatorio per radios**: i radio tipo, casa e persone sono "hoisted" a livello `.ckq-wb` (fuori dai div step) perché il CSS `~` funziona solo tra siblings diretti. Le label restano dentro i div step → serve un selettore esplicito per l'highlight: `#ck-p-1:checked ~ .ckq-s3 label[for="ck-p-1"]`. Dimenticare questo = card selezionata senza feedback visivo.

**Checkbox NON vanno hoisted**: step 4 (uso energia) usa checkbox con `input:checked + label` che funziona perché input e label sono adiacenti dentro `.ckq-s4`. Hoistarli romperebbe l'highlight.

**Stesse classi `.ckq-*` del quiz principale**: la CTA non va MAI nella stessa pagina del quiz completo. Conflitto CSS garantito.

**WP può strippare query params**: il redirect usa sessionStorage come canale primario e URL params come fallback. Sempre salvare in entrambi.

**Il flag URL distingue la versione CTA**: `cta=4` o `full=1` → il pre-fill in `codice_testo.html` salta a step 5. Senza flag → fallback legacy (step 3).

**Offerte flash non-partner**: quando il quiz mostra risultati, le card statiche HTML (non-partner) appaiono prima che il Sheet risponda con le card partner. Fix: `.ckq-offers` parte con `opacity:0`, diventa visibile solo dopo `buildQuizOffers`.

## Runtime Rules
1. Leggere `SPEC.md` e la sezione "CTA Simulatore" del `CLAUDE.md` progetto PRIMA di modificare
2. ID e name dei radio DEVONO essere identici a quelli del quiz in `codice_testo.html` — sono il contratto di handoff
3. Radios (tipo, casa, persone) hoisted a livello `.ckq-wb`; checkbox dentro il div step
4. JS wrappato in `setTimeout(fn, 300) + try/catch` — vincolo WP
5. Dopo modifica alla CTA, verificare che il pre-fill in `codice_testo.html` (blocco "URL PARAM PRE-FILL") gestisca i nuovi dati
6. Se aggiungi/rimuovi step: aggiornare gate radios, CSS gate rules, progress dots, e il bottone redirect
7. Il bottone finale è `<span id="ckq-cta-go">` con JS event listener, non un `<label>` (perché fa redirect, non gate CSS)

## Test Prompt
1. **Happy path**: "Aggiungi un nuovo step 'Hai il fotovoltaico?' con radio sì/no tra step 3 e step 4" → la CTA deve avere 5 step, gate CSS per tutti, highlight funzionante, il nuovo dato in sessionStorage e URL, e il pre-fill aggiornato
2. **Edge case**: "Togli step 3 (persone)" → la CTA passa a 3 step, i gate si rinumerano, il redirect non include `pers`, il pre-fill non cerca `pers`, nessun riferimento residuo a `ck-pers`
3. **Sync check**: "Cambia le opzioni di tipo casa nel quiz principale" → la CTA deve essere aggiornata con le stesse opzioni, stessi ID, stessi valori

## Input
- Richiesta di modifica (aggiunta/rimozione step, cambio opzioni, fix layout)
- Se aggiunta step: domanda da porre, opzioni con valori, se radio o checkbox

## Workflow
1. Leggere `cta-simulatore.html` e il blocco pre-fill in `codice_testo.html` (cercare "URL PARAM PRE-FILL")
2. Applicare la modifica alla CTA (CSS gate + HTML + JS redirect)
3. Aggiornare il pre-fill in `codice_testo.html` per gestire i nuovi/rimossi dati
4. Verificare coerenza: gli ID radio/checkbox nella CTA matchano quelli nel quiz principale
5. Aggiornare la sezione "CTA Simulatore" nel `CLAUDE.md` del progetto

## Output
- `cta-simulatore.html` aggiornato
- Blocco pre-fill in `codice_testo.html` aggiornato
- Sezione CTA nel `CLAUDE.md` aggiornata

## Output Contract (handoff CTA → landing)
- **URL params**: `tipo`, `casa`, `pers` + flag `cta=4`
- **sessionStorage keys**: `ckq-tipo`, `ckq-casa`, `ckq-pers`, `ckq-uso` (JSON array)
- **Pre-fill behavior**: se `cta` o `full` presente → pre-check step 1-4, gate a `ck-g5`, scroll al quiz
- **Cleanup**: tutte le chiavi sessionStorage rimosse dopo lettura

## QA Gates
- [ ] Tutti gli step navigabili avanti/indietro in browser locale
- [ ] Card highlight visibile al click su ogni step
- [ ] Progress dots corretti (N/5 per ogni step)
- [ ] Bottone "Avanti" nascosto finché selezione non fatta (step 1-3)
- [ ] Redirect URL contiene tutti i params attesi
- [ ] Pre-fill sulla landing salta allo step corretto
- [ ] Nessun riferimento a ID/name inesistenti nel quiz principale

---

*v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si è rotto, cosa era ambiguo. Aggiornare solo con evidenze.*
