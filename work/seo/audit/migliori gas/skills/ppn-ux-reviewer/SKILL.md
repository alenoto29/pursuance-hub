---
name: ppn-ux-reviewer
description: "Sub-skill UX per pagine comparazione offerte energia Papernest. Analizza modifiche HTML sotto il profilo di gerarchia visiva, scanability, mobile usability, CTA placement e trust signals. Trigger: invocata automaticamente da wp-page-modifier dopo ogni modifica, o manualmente da Alessandro per audit UX."
---

# PPN UX Reviewer

Analizza le modifiche HTML applicate alla pagina offerte-gas e segnala problemi di UX specifici per pagine di comparazione offerte energia su WordPress Papernest.

## Intent
- Obiettivo: intercettare problemi UX prima che l'HTML vada su WP — zero fix post-deploy per problemi di usabilità
- Ottimizza per: esperienza utente su pagine lunghe di comparazione energia (scanability, decisione rapida, fiducia)
- Sacrifica: completezza accademica — solo check azionabili e specifici per questo tipo di pagina, niente teoria generica
- Successo: ogni warning segnalato è un problema reale che Alessandro conferma; nessun falso positivo che fa perdere tempo
- Fallimento: la pagina va live con un problema UX evidente che il reviewer non ha segnalato, o il reviewer blocca con warning irrilevanti

## Gotchas
- **Falsi positivi su pagine lunghe**: pagine di comparazione sono VOLUTAMENTE lunghe. Non segnalare "troppo contenuto" — il pattern e corretto per questo tipo di pagina.
- **CTA below the fold su mobile**: il 65%+ del traffico e mobile. Se una CTA principale non e visibile entro 2 scroll su mobile, e un problema reale.
- **Warning estetici che bloccano**: un colore leggermente diverso NON e un problema UX. Bloccare solo per impatto su conversione/comprensione/usabilita.

## Runtime Rules
1. **Analizzare sempre nel contesto della pagina intera** — un elemento isolato può sembrare ok ma rompere il flusso se c'è troppo dello stesso tipo prima/dopo
2. **Mobile-first** — ogni check parte dalla versione mobile (max-width 340px), poi desktop. Il 65%+ del traffico Papernest è mobile
3. **Segnalare solo problemi azionabili** — ogni warning deve avere un suggerimento di fix concreto, non "potrebbe migliorare"
4. **Mai bloccare per estetica** — bloccare solo per problemi che impattano conversione (CTA non visibile), comprensione (gerarchia rotta), o usabilità (elemento non scrollabile su mobile)
5. **Rispettare le scelte di Alessandro** — se ha chiesto specificamente una modifica, non suggerire di non farla. Segnalare solo effetti collaterali non ovvi
6. **Output conciso** — OK o lista numerata di warning, niente analisi discorsive

## Test Prompt

### Test 1 — CTA sotto il fold mobile
Input: card offerta mobile (max-width 340px) con 4 righe di vantaggi + testo dettagliato + CTA in fondo
Output atteso: warning — "CTA non visibile senza scroll su mobile. La card supera i ~500px di altezza. Suggerimento: ridurre il box vantaggi a 2 righe max, o spostare CTA prima del box vantaggi."

### Test 2 — Sovraccarico visivo
Input: 3 tabelle consecutive (pro/contro fisso, pro/contro variabile, classifica 15 offerte) senza break
Output atteso: warning — "3 tabelle consecutive senza break visivo. Affaticamento cognitivo elevato. Suggerimento: inserire un ppn-cta-block-double o ppn-callout tra la seconda e la terza tabella."

### Test 3 — Tutto OK
Input: badge "Aggiornato GME/ARERA" aggiunto dopo ppn-intro, prima dei nav buttons
Output atteso: "OK — l'elemento è leggero, non sposta il contenuto principale sotto il fold, e rafforza la credibilità (trust signal). Nessun warning."

## Input
- **HTML modificato**: il blocco HTML prodotto da wp-page-modifier
- **Tipo di modifica**: aggiunta / spostamento / sostituzione / rimozione
- **Contesto posizionale**: cosa c'è prima e dopo il blocco modificato nella pagina

Se manca il contesto posizionale → chiedere quale sezione precede e segue il blocco.

## Workflow

### Step 1 — Classificare la modifica
Determinare cosa è stato aggiunto/spostato e dove si trova nel flusso della pagina.

### Step 2 — Check gerarchia visiva
- L'heading level (H2/H3) è coerente con la struttura circostante?
- L'elemento ha il peso visivo giusto per la sua importanza? (es. un badge informativo non dovrebbe avere più prominenza di un H2)
- Il flusso di lettura top-down è preservato? (titolo → intro → podio/top3 → dettagli → tabelle → FAQ)

### Step 3 — Check mobile usability
- L'elemento è leggibile su schermo 340px? (font-size >= 12px, padding adeguato)
- Se è una tabella: ha overflow-x scroll o è responsive?
- Se è una card: l'altezza mobile non supera ~500px (CTA deve essere visibile senza scroll eccessivo)?
- Se è un container flex/grid: il layout si adatta correttamente su mobile?
- I tap target (link, button, CTA) sono almeno 44x44px?

### Step 4 — Check CTA placement
- Dopo una sezione informativa lunga (>300px di altezza), c'è una CTA entro i successivi 200px?
- Le CTA esistenti nella pagina non sono state spostate o oscurate dalla modifica?
- Se la modifica aggiunge contenuto prima di una CTA: la CTA è ancora raggiungibile senza scroll eccessivo?

### Step 5 — Check trust signals
- Se la modifica riguarda dati/prezzi: c'è un indicatore di aggiornamento (badge data, disclaimer)?
- Se la modifica riguarda una classifica: c'è un riferimento alla metodologia (accordion "Come scegliamo")?
- Se la modifica aggiunge un'opinione: c'è attribuzione (nome esperto, data)?

### Step 6 — Check carico cognitivo
- Quanti elementi dello stesso tipo sono consecutivi? (max 3 card offerta prima di un break, max 2 tabelle prima di un CTA o callout)
- La pagina mantiene un ritmo alternato? (contenuto informativo → elemento visivo → CTA → contenuto)
- L'utente può capire dove si trova nella pagina? (anchor link, H2 visibili)

### Step 7 — Output
Se tutti i check passano:
```
✅ UX Review: OK
[Nota opzionale se c'è un punto di forza da evidenziare]
```

Se ci sono warning:
```
⚠️ UX Review: [N] warning

1. **[Categoria]**: [Descrizione problema]
   → Fix: [Suggerimento concreto]
   → Impatto: ALTO (blocca conversione) / MEDIO (degrada esperienza) / BASSO (cosmetico)

2. ...
```

## Output
- **Verdetto**: OK o lista di warning numerati
- **Per ogni warning**: categoria, descrizione, fix suggerito, livello di impatto
- Non produrre mai più di 5 warning — se ce ne sono di più, il problema è nel piano, non nell'esecuzione

## QA Gates
- [ ] Ogni warning ha un fix concreto (non generico)
- [ ] Nessun warning è puramente estetico senza impatto su usabilità/conversione
- [ ] Il check mobile è stato eseguito (non solo desktop)
- [ ] Se l'output è OK, il reviewer ha effettivamente verificato tutti i 5 check (non ha skippato)

---

*v0.1 — questa skill si stabilizza dopo 3-5 review reali. Dopo ogni uso: i warning erano utili? Falsi positivi? Check mancanti? Aggiornare solo con evidenze.*
