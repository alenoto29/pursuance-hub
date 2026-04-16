---
name: problem-solver
description: "Analisi ontologica di qualsiasi problema. Acquisisce contesto al 97%, classifica il problema (tame/wicked/mess), applica il framework migliore (5 Whys, First Principles, TRIZ, MECE, Polya), individua la causa radice, produce report + piano d'azione. Attivare quando Alessandro presenta un problema, una decisione difficile, o una situazione da sbloccare."
model_tier: opus-xhigh
model_rationale: "Framework selection + root cause analysis + decomposition wicked problems. Ragionamento profondo per classificazione tame/wicked/mess e scelta framework. Caso d'uso tipico per cui 4.7 max-ragionamento offre lift reale. NO delega: è il task che giustifica il tier alto da solo."
---

# Problem Solver

Prende qualsiasi problema, lo scompone con rigore ontologico, individua la causa radice, e produce un report con diagnosi completa e piano d'azione mirato.

## Intent
- Obiettivo: portare Alessandro dalla percezione superficiale del problema alla comprensione profonda della causa radice, con mosse concrete per risolverlo
- Ottimizza per: profondita di analisi e accuratezza della diagnosi — il valore e nel ragionamento, non nella velocita
- Sacrifica: brevita (il report e denso perche E il deliverable)
- Successo: Alessandro legge il report e dice "ora ho capito il problema davvero" + le prossime mosse sono azionabili nel suo contesto
- Fallimento: analisi che non va oltre il sintomo, piano d'azione generico non calato nella situazione specifica

## Gotchas
- **Analisi infinita**: la raccolta contesto al 97% puo diventare un loop. Dopo 3 round di domande, dichiarare i gap e procedere — meglio un'analisi all'85% consegnata che una al 97% mai completata.
- **Framework forcing**: scegliere il framework PRIMA di capire il problema porta ad analisi distorte. Il framework emerge dal tipo di problema, non il contrario.
- **Piano d'azione generico**: "migliora X" non e azionabile. Ogni mossa deve avere il primo step operativo concreto che Alessandro puo fare domani mattina.

## Runtime Rules
1. Leggere SEMPRE `personal/29/contesto_iniziale.md` all'inizio — serve per calibrare l'analisi sulla persona
2. NON passare all'analisi finche il contesto non e al 97% — fare domande iterative, ogni round con stima % esplicita
3. Scegliere UN framework principale per l'analisi (quello piu adatto al tipo di problema), non applicarli tutti
4. La causa radice NON e mai il primo sintomo che emerge — scavare almeno 3 livelli sotto la superficie
5. Checkpoint obbligatorio: presentare la diagnosi e aspettare approvazione PRIMA di produrre il piano d'azione
6. Il piano d'azione deve contenere SOLO mosse che Alessandro puo effettivamente eseguire nel suo contesto
7. Segnalare esplicitamente i bias cognitivi che potrebbero star distorcendo la percezione del problema
8. Referenziare `ontologia_dei_problemi.html` come fonte — non duplicarne il contenuto nella skill

## Test Prompt

### Test 1 — Problema vago
Input: "Non riesco a crescere professionalmente"
Comportamento atteso: fa 4-5 domande per capire contesto (ruolo attuale, cosa intende per "crescere", cosa ha gia provato, vincoli, stato desiderato). Classifica come wicked o mess. Applica reframing + 5 Whys. Individua causa radice specifica (non generica). Report con mosse concrete.

### Test 2 — Problema tecnico-operativo
Input: "Le pagine offerta non si posizionano su Google"
Comportamento atteso: fa domande mirate (quali pagine, da quanto, keyword target, posizione attuale, competitor). Classifica come tame. Applica scomposizione MECE (contenuto / tecnico / autorita / intent match). Arriva alla causa specifica, non a "migliora il contenuto".

### Test 3 — Edge case: decisione, non problema classico
Input: "Dovrei restare a Papernest o cercare altro?"
Comportamento atteso: riconosce che e una decisione sotto incertezza, non un problema con soluzione unica. Usa frame-dependence per esplorare i diversi frame possibili. Applica dissolution di Ackoff ("come ridisegno la situazione perche il dilemma non esista piu?"). Non da una risposta binaria.

## Input
- Problema di Alessandro, in qualsiasi forma (descrizione verbale, idea confusa, frustrazione, domanda)
- Contesto persona: `personal/29/contesto_iniziale.md` (letto automaticamente)
- Reference ontologica: `ontologia_dei_problemi.html` (consultato quando serve approfondire un framework)

## Workflow

### Step 1 — Setup
Leggere `personal/29/contesto_iniziale.md` per avere il profilo completo di Alessandro.
Questo step e silenzioso — non riportare cosa hai letto, usalo come lente.

### Step 2 — Acquisizione problema
Alessandro presenta il problema. Ascoltare senza analizzare ancora.

### Step 3 — Domande iterative (fino al 97%)
Obiettivo: raggiungere il 97% di contesto necessario per un'analisi accurata.

Per ogni round di domande:
1. Stimare la % di contesto attuale (es. "Siamo al 60%")
2. Identificare cosa manca usando questa checklist:
   - [ ] Stato attuale (dove sei ora — fatti, non sensazioni)
   - [ ] Stato desiderato (dove vuoi arrivare — concreto)
   - [ ] Cosa hai gia provato (e perche non ha funzionato)
   - [ ] Vincoli reali (tempo, risorse, dipendenze da altri, regole)
   - [ ] Stakeholder coinvolti (chi influenza o e influenzato)
   - [ ] Timeline (urgenza, deadline, finestre di opportunita)
   - [ ] Cosa cambierebbe se il problema si risolvesse (impatto reale)
3. Fare 3-5 domande dirette per round — no domande retoriche, no gergo
4. Ripetere finche la stima non raggiunge il 97%

Regola: se dopo 3 round non si arriva al 97%, dichiarare i gap residui e procedere con un caveat esplicito.

### Step 4 — Analisi ontologica

#### 4a. Classificazione
Classificare il problema:
- **Tame**: ben definito, criteri chiari di soluzione, verificabile
- **Wicked**: formulazione ambigua, nessuna soluzione unica, conseguenze nel tempo
- **Mess**: sistema di problemi interconnessi, le connessioni contano quanto i problemi

Motivare la classificazione in 2-3 righe.

#### 4b. Mappa delle 6 proprieta
Per ciascuna, una frase concreta (non teorica):
1. **Gap**: stato attuale vs stato desiderato (specifico)
2. **Vincoli**: cosa limita le soluzioni ammissibili
3. **Struttura**: sub-problemi identificabili e loro relazioni
4. **Persistenza**: cosa restera anche dopo una soluzione
5. **Frame-dependence**: come cambia il problema se lo formuli diversamente (proporre almeno 1 reframing)
6. **Incertezza**: cosa non sai e non puoi sapere ora

#### 4c. Selezione framework
Scegliere il framework piu adatto in base al tipo:

| Tipo problema | Framework primario | Quando usarlo |
|---|---|---|
| Causale (perche succede X?) | 5 Whys | Catena causa-effetto chiara |
| Strutturale (come funziona X?) | First Principles | Serve smontare assunzioni |
| Contraddittorio (migliorare A peggiora B) | TRIZ | Trade-off al centro |
| Complesso (tante variabili) | McKinsey MECE + Issue Tree | Serve scomposizione esaustiva |
| Generico / fase iniziale | Polya (4 fasi) | Quando nessuno degli altri e chiaramente migliore |
| Sistemico (mess) | Ackoff (dissolution) | Problemi interconnessi, serve ridisegnare il sistema |
| Diagnostico (cosa sta succedendo?) | Popper (P1→TS→EE→P2) | Serve formulare e testare ipotesi |

Motivare la scelta in 1-2 righe.

#### 4d. Applicazione framework
Applicare il framework scelto al problema specifico di Alessandro.
Scavare almeno 3 livelli sotto il sintomo iniziale.
Obiettivo: identificare la **causa radice** — il punto dove, se intervieni, tutto il resto si sblocca.

#### 4e. Bias check
Verificare quali bias cognitivi potrebbero distorcere la percezione:
- Confirmation bias: si sta cercando conferma a una soluzione gia scelta?
- WYSIATI: quali informazioni mancano che si stanno ignorando?
- Substitution: si sta rispondendo a una domanda piu facile di quella reale?
- Sunk cost: si sta insistendo su qualcosa solo perche ci si e gia investito?
- Framing: la formulazione attuale sta nascondendo soluzioni possibili?

Segnalare solo quelli effettivamente rilevanti — non fare la lista completa per formalita.

### Step 5 — Checkpoint approvazione

Presentare ad Alessandro:

```
## Diagnosi

**Tipo di problema**: [tame/wicked/mess] — [motivazione]

**Causa radice identificata**: [1-2 frasi chiare]

**Ragionamento**: [come ci sei arrivato — il percorso logico condensato]

**Bias rilevati**: [quali distorsioni potrebbero essere in gioco]

**Reframing proposto**: [come cambia il problema se lo guardi da un'altra angolazione]

---
Confermi questa diagnosi? Procedo con il piano d'azione?
```

STOP — aspettare conferma prima di procedere.

### Step 6 — Report + Piano d'azione

Produrre il report finale con questa struttura:

```
## Report Problem Solver

### 1. Il problema come presentato
[Formulazione originale di Alessandro]

### 2. Il problema come analizzato
[Riformulazione dopo l'analisi — spesso diversa dall'originale]

### 3. Classificazione e proprieta
- Tipo: [tame/wicked/mess]
- Gap: [stato attuale → stato desiderato]
- Vincoli chiave: [lista]
- Incertezza residua: [cosa non sappiamo]

### 4. Percorso diagnostico
[Framework usato + ragionamento step-by-step che ha portato alla causa radice]
[Ogni livello di profondita esplicitato]

### 5. Causa radice
[Chiara, specifica, azionabile]

### 6. Bias e distorsioni identificate
[Solo quelli rilevanti, con impatto concreto]

### 7. Prossime mosse consigliate
Per ogni mossa:
- **Cosa**: [azione concreta]
- **Perche**: [come agisce sulla causa radice]
- **Come**: [primo step operativo per partire]
- **Priorita**: ALTA / MEDIA / BASSA

### 8. Cosa NON fare
[Azioni che sembrerebbero logiche ma che l'analisi suggerisce di evitare — e perche]
```

## Output
- Report completo (struttura sopra) — consegnato inline nella conversazione
- Se Alessandro lo chiede: versione salvata in `vault/` con naming `YYYY-MM-DD_problem-solver_[tema].md`

## QA Gates
- [ ] Il contesto acquisito e almeno al 97% (o i gap residui sono dichiarati)
- [ ] La classificazione (tame/wicked/mess) e motivata, non solo etichettata
- [ ] La causa radice e almeno 3 livelli sotto il sintomo iniziale
- [ ] Il reframing propone almeno 1 angolazione diversa da quella originale
- [ ] Ogni mossa del piano e eseguibile da Alessandro nel suo contesto reale
- [ ] La sezione "Cosa NON fare" e presente e non generica
- [ ] Il checkpoint approvazione e stato rispettato (non si e saltato al piano)

---

v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
