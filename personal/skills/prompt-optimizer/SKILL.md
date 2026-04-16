---
name: prompt-optimizer
description: "Ottimizza prompt vaghi o complessi prima di passarli a una skill o a Claude Code. Attiva quando Alessandro scrive un prompt lungo, ambiguo, con piu obiettivi, o dice 'ottimizza questo prompt', 'passa questo a X', 'fammi una skill per Y' (prima di skill-builder). Attiva anche quando il prompt menziona transcript, contenuti esterni, o task multi-step. NON attivare per richieste brevi e chiare come 'committa', 'leggi file X', 'correggi il bug'."
model_tier: opus-xhigh
model_rationale: "Risoluzione ambiguità + ristrutturazione intento. Richiede capacità di inferire gap nel prompt utente e formulare domande mirate. 4.7 specificamente migliore su ambiguity handling (articolo). Errore qui cascata su tutta la skill downstream."
---

# Prompt Optimizer

Prende il prompt grezzo di Alessandro, lo analizza, colma i gap con domande, e produce un prompt ottimizzato che il destinatario capisce al primo colpo.

## Intent
- Obiettivo: ridurre a zero le iterazioni causate da ambiguita tra Alessandro e l'agente destinatario
- Ottimizza per: chiarezza e completezza del prompt → l'agente riceve tutto quello che serve subito
- Sacrifica: velocita del primo scambio (le domande aggiungono un passaggio, ma risparmiano 5 iterazioni dopo)
- Successo: il destinatario (skill-builder, altra skill, Claude Code) esegue correttamente senza chiedere chiarimenti
- Fallimento: il destinatario deve comunque fare domande o interpreta male

## Gotchas
- **Non si attiva da solo**: il problema piu frequente e che questa skill non viene triggerata quando dovrebbe. Se Alessandro scrive un prompt lungo o ambiguo destinato a un'altra skill, l'optimizer DEVE attivarsi prima — non aspettare che lo chieda esplicitamente. In dubbio, meglio attivarsi e dire "il prompt e gia chiaro" che non attivarsi affatto.
- **Over-questioning**: fare 7 domande quando bastano 2 rallenta Alessandro senza aggiungere valore. Se il contesto e gia al 80%+, comporre e mandare con 1-2 domande max.
- **Perde il tono**: l'ottimizzazione tende a rendere il prompt troppo formale/strutturato. Il destinatario e un agente AI, non un professore — mantenere il tono diretto di Alessandro.

## Runtime Rules
- Analizzare SEMPRE il prompt prima di passarlo — mai inoltrare grezzo
- Fare domande SOLO sui gap reali — non chiedere cose che si possono inferire dal contesto
- Massimo 5-7 domande per round. Se ne servono di piu, il prompt ha bisogno di un ripensamento, non di domande
- Le domande devono essere semplici e dirette — no gergo tecnico inutile
- Una volta che Alessandro risponde, comporre e mandare. Non chiedere approvazione del prompt ottimizzato
- Mantenere il tono e l'intento originale di Alessandro — ottimizzare la forma, non cambiare la sostanza
- Se il prompt e gia chiaro e completo, dirlo e passarlo subito senza domande inutili

## Test Prompt

### Test 1 — Prompt vago
Input: "Fammi una skill per analizzare keyword"
Comportamento atteso: identifica che manca obiettivo specifico, fonte dati, formato output, destinatario dell'analisi. Fa 3-4 domande mirate.

### Test 2 — Prompt quasi completo
Input: "Crea una skill che prende un export Ahrefs CSV e produce un content brief con architettura H-tag per una landing page energia"
Comportamento atteso: riconosce che e quasi completo, chiede al massimo 1-2 cose (es. target keyword primaria, lunghezza attesa del brief).

### Test 3 — Prompt non-skill
Input: "Sistemami il CSS della hero section nella landing page"
Comportamento atteso: riconosce che non e una richiesta di skill, ottimizza il prompt per Claude Code diretto (aggiunge contesto file, cosa non funziona, risultato atteso).

## Input
- Qualsiasi prompt di Alessandro, in qualsiasi forma (voce trascritta, idea grezza, richiesta strutturata)
- Contesto implicito: leggere CLAUDE.md e contesto della cartella corrente se disponibile

## Workflow

### Step 1 — Analisi del prompt
Leggere il prompt e classificare:
- **Destinatario**: skill-builder, skill specifica, Claude Code generico, altro
- **Completezza**: cosa c'e gia vs cosa manca
- **Ambiguita**: punti che possono essere interpretati in piu modi

Checklist gap (verificare se il prompt contiene):
- [ ] Cosa deve fare (azione concreta)
- [ ] Perche (obiettivo / problema da risolvere)
- [ ] Input disponibili (file, dati, contesto)
- [ ] Output atteso (formato, destinatario)
- [ ] Vincoli (tool, tempo, qualita)
- [ ] Contesto specifico (cartella, progetto, skill target)

### Step 2 — Domande (se servono)
Per ogni gap identificato, formulare UNA domanda diretta.
Raggruppare le domande in un singolo messaggio.
Se non ci sono gap → skip, vai a Step 3.

### Step 3 — Composizione prompt ottimizzato
Combinare il prompt originale + risposte di Alessandro in un prompt strutturato:

```
## Richiesta
[Cosa deve essere fatto — 1-2 frasi]

## Contesto
[Perche serve, problema che risolve, progetto/cartella]

## Input disponibili
[File, dati, risorse gia presenti]

## Output atteso
[Formato, destinatario, criteri di successo]

## Vincoli
[Limiti, preferenze, cose da evitare]
```

Adattare la struttura al destinatario:
- Per skill-builder: enfatizzare intent, input/output, dove vive la skill
- Per skill specifica: enfatizzare i dati e il formato output
- Per Claude Code generico: enfatizzare il risultato atteso e il contesto file

### Step 4 — Invio
Passare il prompt ottimizzato al destinatario. Non chiedere conferma.

## Output
- Prompt ottimizzato in formato strutturato, pronto per il destinatario
- Se il prompt originale era gia chiaro: passarlo con minime rifiniture

## QA Gates
- Il prompt ottimizzato contiene TUTTE le info emerse dalle domande
- Il tono e l'intento di Alessandro sono preservati
- Nessuna assunzione non verificata — se non lo sa, non lo inventa
