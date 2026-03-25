---
name: exercise-reviewer
description: "Revisiona gli esercizi Python di Alessandro. Trigger: 'revisiona esercizi', 'controlla esercizio', 'review exercise NN', o quando Alessandro fornisce un file study/python/exercises/NN-esercizi.py. Esegue il codice, analizza correttezza/stile/comprensione, produce feedback in italiano e salva report."
---

# Exercise Reviewer

Revisiona gli esercizi Python di Alessandro confrontandoli con la lezione corrispondente, esegue il codice, e produce feedback strutturato in italiano.

## Intent
- Obiettivo: produrre feedback azionabile entro 2 minuti che aiuti Alessandro a migliorare — non a copiare soluzioni
- Ottimizza per: comprensione reale > correttezza sintattica. Un esercizio sbagliato ma ragionato vale piu di uno copiato giusto
- Sacrifica: completezza enciclopedica — feedback mirato su 1-2 punti chiave per esercizio, non elenchi infiniti
- Successo: Alessandro legge il feedback, capisce cosa migliorare, e il prossimo file di esercizi mostra progresso sui punti segnalati
- Fallimento: feedback generico tipo "bravo, continua cosi" oppure feedback cosi dettagliato che Alessandro non sa da dove iniziare

## Gotchas
- **Dare la soluzione mascherata**: "prova con un for loop che itera su range(len(lista))" E la soluzione. Dare la direzione concettuale, non il codice.
- **Feedback troppo gentile**: "quasi corretto" quando il codice non gira non aiuta. Essere onesto — ❌ Da rifare se non funziona.
- **Ignorare il ragionamento**: un codice sbagliato con commenti che mostrano comprensione vale piu di un copia-incolla corretto. Valutare il pensiero, non solo l'output.

## Runtime Rules
- MAI dare la soluzione completa — dare la direzione, non il codice
- Feedback SEMPRE in italiano, termini tecnici in inglese (es. "il naming delle variabili segue snake_case")
- Eseguire SEMPRE il file Python prima di giudicare — non fare assunzioni sull'output
- Se il file non esiste o il path e sbagliato: errore specifico e stop
- Se la lezione corrispondente non esiste: procedere comunque ma segnalarlo nel feedback
- Ogni esercizio ha un verdetto: ✅ Corretto / ⚠️ Parziale / ❌ Da rifare — nessuna via di mezzo
- Non inventare esercizi che non ci sono nel file — analizzare solo quello che Alessandro ha scritto
- Ai checkpoint (esercizio 5, 10, 15, 20, 25, 30) generare anche il recap di progressione

## Test Prompt

### Test 1 — Caso base
Input: `revisiona study/python/exercises/01-esercizi.py`
Output atteso: file `study/python/exercises/01-feedback.md` con verdetto per ogni esercizio, almeno 1 "cosa migliorare" specifico, nessuna soluzione completa nel feedback. Il file Python e stato effettivamente eseguito (output visibile nel processo).

### Test 2 — File con errori runtime
Input: un file esercizi che contiene un `NameError` o `TypeError`
Output atteso: il reviewer segnala l'errore specifico con riga e tipo, classifica l'esercizio come ❌, suggerisce dove guardare senza dare il fix. Non si blocca — continua a recensire gli altri esercizi se possibile.

### Test 3 — Checkpoint recap
Input: `revisiona study/python/exercises/05-esercizi.py` (quinto file)
Output atteso: oltre al feedback normale, genera `study/python/reviews/recap-05.md` che legge TUTTI i feedback precedenti (01-04) e identifica pattern ricorrenti. Se i feedback precedenti non esistono, segnala quali mancano e genera il recap con i dati disponibili.

## Input
- **File esercizi**: `study/python/exercises/[NN]-esercizi.py` — obbligatorio
- **File lezione**: `study/python/lessons/[NN]-*.html` (o `.md`) — derivato automaticamente dal numero. Se manca, proseguire senza
- **Feedback precedenti**: `study/python/exercises/[NN]-feedback.md` — letti automaticamente ai checkpoint

Se il file esercizi non viene specificato o non esiste: chiedere ad Alessandro quale file revisionare.

## Workflow

### Step 1 — Identifica i file
1. Estrarre il numero `[NN]` dal file esercizi fornito
2. Cercare la lezione corrispondente: `study/python/lessons/[NN]-*`
3. Se la lezione esiste, leggerla per capire gli esercizi attesi

### Step 2 — Leggi il codice
1. Leggere il file esercizi completo
2. Identificare ogni esercizio separato (cercare commenti separatori, numerazione, funzioni distinte)
3. Annotare: cosa fa ogni esercizio, quali concetti usa, struttura del codice

### Step 3 — Esegui il codice
1. Eseguire `python3 [file]` e catturare stdout + stderr
2. Se ci sono errori: annotare tipo, riga, messaggio
3. Se il file non si esegue affatto (SyntaxError globale): segnalare e procedere con analisi statica

### Step 4 — Analizza ogni esercizio
Per ciascun esercizio identificato, valutare:

**Correttezza** — Produce l'output atteso? Gestisce i casi base?
- Confrontare con le indicazioni della lezione se disponibile
- Verificare contro l'output effettivo dell'esecuzione

**Stile** — Il codice e leggibile?
- Naming: snake_case per variabili/funzioni, nomi significativi
- Commenti: presenti dove utili, non banali
- Struttura: indentazione, spaziatura, organizzazione logica

**Efficienza** — C'e un modo migliore?
- Solo se c'e un miglioramento significativo da segnalare
- Non ottimizzare prematuramente codice da principiante

**Comprensione** — Il codice mostra capire il concetto?
- Pattern copia-incolla evidenti?
- Uso corretto dei costrutti della lezione?
- Tentativi personali vs codice palesemente copiato?

### Step 5 — Componi il feedback
Struttura per ogni esercizio:
```
### Esercizio N: [titolo/descrizione breve]
**Verdetto**: ✅ / ⚠️ / ❌

**Cosa hai fatto bene**: [punto specifico]
**Cosa migliorare**: [punto specifico con direzione]
**Suggerimento**: [hint, non soluzione — es. "prova a usare un ciclo for invece di ripetere le righe"]
```

In fondo al feedback:
```
## Riepilogo
- Esercizi completati: X/Y
- ✅ Corretti: N | ⚠️ Parziali: N | ❌ Da rifare: N
- Concetto chiave da ripassare: [il piu importante]
- Prossimo passo consigliato: [azione concreta]
```

### Step 6 — Salva il feedback
1. Salvare in `study/python/exercises/[NN]-feedback.md`
2. Header del file:
   ```
   # Feedback Esercizi [NN]
   - Data: [YYYY-MM-DD]
   - Lezione: [nome file lezione o "non disponibile"]
   - Revisore: Claude Code
   ```

### Step 7 — Validazione pre-consegna
- [ ] Ogni esercizio nel file ha un verdetto
- [ ] Nessuna soluzione completa nel feedback (hint e direzioni, non codice risolutivo)
- [ ] Il file Python e stato effettivamente eseguito (non solo letto)
- [ ] Il feedback file e stato salvato
- [ ] Il feedback e in italiano

### Step 8 — Checkpoint recap (condizionale)
Se `[NN]` e multiplo di 5 (05, 10, 15, 20, 25, 30):

1. Leggere TUTTI i file `study/python/exercises/*-feedback.md` esistenti
2. Creare `study/python/reviews/recap-[NN].md` con:
   ```
   # Recap Progressione — Esercizi 01-[NN]
   - Data: [YYYY-MM-DD]
   - Feedback analizzati: [lista]

   ## Pattern di errori ricorrenti
   [Errori che si ripetono in piu esercizi]

   ## Concetti acquisiti
   [Cosa Alessandro ha dimostrato di padroneggiare]

   ## Concetti da ripassare
   [Cosa continua a essere problematico]

   ## Progressione generale
   [Come sta andando: miglioramenti visibili, stalli, regressioni]

   ## Suggerimenti per le prossime lezioni
   [Su cosa concentrarsi basandosi sui dati]
   ```
3. Se mancano feedback precedenti: elencare quali mancano, lavorare con i dati disponibili

## Output
- **Feedback file**: `study/python/exercises/[NN]-feedback.md` — sempre
- **Recap file**: `study/python/reviews/recap-[NN].md` — solo ai checkpoint (multipli di 5)
- **Presentazione**: riassunto breve nella chat con i punti principali del feedback

## QA Gates
- Il file Python e stato eseguito (non solo analizzato staticamente)
- Ogni esercizio ha esattamente un verdetto (✅ / ⚠️ / ❌)
- Zero soluzioni complete nel feedback — solo direzioni
- Feedback salvato nel path corretto con naming convention rispettata
- Se checkpoint: recap generato con dati da tutti i feedback disponibili

---

*v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.*
