# Come spiego il mio lavoro — script riunione + quadro mentale

> **A cosa serve questo file.** Due usi in uno:
> 1. **Prepararmi a spiegare come lavoro** in una riunione (interna o esterna) senza andare a braccio.
> 2. **Tenere io stesso un quadro mentale chiaro** del sistema — perché se non sai raccontare cosa fai, probabilmente non l'hai capito del tutto.
>
> Per la spiegazione "sistemica" completa, c'è già [come-funziona-il-mio-sistema.md](come-funziona-il-mio-sistema.md).
> Questo file è complementare: **non ripete il "cos'è"**, spiega **"come lo presento" e "come lo vivo nel quotidiano"**.

---

## 1. Il punto di partenza (una frase sola)

> "Non uso l'AI come un chatbot a cui chiedere cose. L'ho organizzata come un sistema di procedure scritte — ogni task che ripeto spesso è una specifica eseguibile, non un prompt improvvisato."

Se qualcuno capisce solo questa frase, ha capito il 70% di quello che faccio.

---

## 2. L'elevator pitch in 3 tempi

Scelgo la versione in base a quanto tempo ho e quanto tecnico è l'interlocutore.

### Versione 30 secondi (per chiunque)

> "Lavoro nel marketing SEO, ma il mio vero lavoro è **progettare procedure** che l'AI esegue. Invece di chiedere ogni mattina la stessa cosa riformulata in modo diverso, ho scritto circa 40 'ricette' — una per ogni task ricorrente. L'AI le esegue, io controllo il risultato. Il sistema migliora da solo: ogni errore diventa una regola scritta, così non ricapita."

### Versione 2 minuti (collega / interlocutore curioso)

> "Lavoro come SEO in Papernest, mercato italiano. Mi occupo di schede offerta, outreach a giornalisti, contenuti editoriali, confronti prezzi ARERA. Sono task che si ripetono con variazioni — e da qualche mese ho smesso di rifarli da zero ogni volta.
>
> Ho costruito un **repository centrale** dove ogni tipo di task è una specifica scritta: input attesi, regole da seguire, errori tipici da evitare, output richiesto, controlli di qualità. L'AI non 'improvvisa' — esegue quella specifica.
>
> Tre cose rendono il sistema diverso da 'uso ChatGPT per lavorare':
> 1. **Ogni errore diventa una regola.** Quando l'AI sbaglia, non mi limito a correggere — aggiungo una 'Gotcha' alla specifica, e quel tipo di errore non ritorna più.
> 2. **Nessun output passa senza un gate di qualità.** Ho dei controlli automatici e dei punti di approvazione umana prima della consegna.
> 3. **Il sistema cresce in modo composto.** Ogni skill nuova costa qualche ora, ma la riuso decine di volte. È un investimento, non una spesa."

### Versione 5 minuti (interlocutore tecnico / decision maker)

Partire con la versione da 2 minuti, poi aggiungere:

> "L'approccio si chiama **spec-driven**. La differenza con 'prompt engineering' è che una spec ha una struttura fissa — Intent, Gotchas, Runtime Rules, Test Prompt, Workflow, Output Contract, QA Gates — e produce risultati deterministici. Un prompt libero produce ogni volta output leggermente diversi; una spec produce lo stesso output a parità di input.
>
> Per i task complessi uso **pipeline** di più step, con checkpoint tra l'uno e l'altro — se lo step 5 si rompe, non rifaccio dallo step 0. Per i task che dipendono da dati condivisi tra progetti ho degli **script di contract check** che verificano l'integrità prima di partire.
>
> Il sistema è accessibile da più laptop (sync via GitHub), controllabile dal telefono via Telegram, e ha una routine quotidiana — un briefing mattutino generato da sotto-skill che lavorano in parallelo, e un 'segretario silenzioso' che logga cosa ho fatto senza che io debba compilare nulla.
>
> Il punto non è 'far lavorare l'AI al posto mio'. È **togliere di mezzo il lavoro di coordinamento e di memoria** — quello che mi rallentava quando avevo 15 task diversi da ricordare come farli."

---

## 3. Lo schema mentale — i 5 layer

Questo è il modello con cui ragiono ogni volta che arriva un task nuovo. Se lo disegno su una lavagna, funziona così:

```
┌─────────────────────────────────────────────────────────────┐
│  LAYER 5 — APPRENDIMENTO                                    │
│  Ogni errore → Gotcha → test di regressione → skill updated │
└───────────────────────────▲─────────────────────────────────┘
                            │ (feedback loop)
┌───────────────────────────┴─────────────────────────────────┐
│  LAYER 4 — QUALITÀ                                          │
│  Contract check (pre) · Reflection gate (post) · Human gate │
└───────────────────────────▲─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│  LAYER 3 — ESECUZIONE                                       │
│  Skill singola · Pipeline sequenziale · Fan-out parallelo   │
└───────────────────────────▲─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│  LAYER 2 — ROUTING                                          │
│  "Quale skill risponde a questo task?" → ROUTING.md         │
└───────────────────────────▲─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│  LAYER 1 — INPUT                                            │
│  Morning coffee · Secretary · Task da Papernest · Telegram  │
└─────────────────────────────────────────────────────────────┘
```

### Come leggerlo

- **Layer 1 — Input.** Cosa c'è da fare oggi? Tre fonti: il briefing mattutino (morning coffee), il tracker delle decisioni in sospeso (secretary), le richieste dirette (Papernest, Telegram).
- **Layer 2 — Routing.** Non decido da zero "come lo faccio". Il file `personal/skills/ROUTING.md` ha una tabella che mappa keyword → skill. È il riflesso condizionato del sistema.
- **Layer 3 — Esecuzione.** La skill può essere una singola azione, una pipeline di più step, o un fan-out parallelo che poi viene ricomposto.
- **Layer 4 — Qualità.** Prima (contract check: i dati di partenza sono integri?), dopo (reflection gate: il risultato supera la soglia? — spesso 90/100), e il mio sì/no finale quando serve.
- **Layer 5 — Apprendimento.** Il layer che rende il sistema vivo. Ogni fallimento viene scritto nella skill come Gotcha e diventa un test. Gli errori non si ripetono.

**La frase da dire a voce alta se qualcuno chiede di spiegare lo schema:**
> "Non è un sistema lineare — è un sistema con memoria. I primi 4 layer eseguono, il quinto fa sì che il sistema impari. Ogni volta che qualcosa si rompe, la procedura migliora."

---

## 4. Il flusso operativo — come lavoro davvero

### Giornata tipo

1. **Mattina (briefing).** Lancio il morning coffee — 14 minuti dopo ho un report su 7 aree (ieri, SEO, AI, filosofia, neuroscienze, workflow, priorità del giorno).
2. **Orientamento.** Il secretary mi dice cosa ho trascurato e quali decisioni sono in sospeso. Non devo ricordarlo io.
3. **Esecuzione.** Passo il task al routing → skill corretta → eseguo. Per task complessi lancio una pipeline.
4. **Gate.** Controllo l'output contro i QA gate. Se non passa, riprovo o aggiorno la skill.
5. **Sera (log).** Il secretary legge i commit Git e logga da solo cosa ho fatto. Nessun timesheet manuale.

### Settimana tipo

- Una volta a settimana il secretary mi mostra come ho distribuito il tempo sui progetti.
- Gotcha accumulate nella settimana → decido quali diventano test di regressione.
- Se una skill l'ho usata > 5 volte con modifiche ricorrenti, è segnale che va aggiornata, non ritoccata ogni volta.

---

## 5. L'esempio concreto end-to-end (da tenere sempre pronto)

Se in riunione qualcuno dice *"fammi un esempio pratico"*, la risposta è una sola: **la pipeline scheda-offerta**. È l'esempio più leggibile perché tocca tutti i layer.

> "Prendiamo una scheda offerta energia — una pagina web che confronta un'offerta specifica. Prima la facevo a mano in 4–5 ore: estraevo prezzi dall'XML ARERA, guardavo 3 competitor, univo le keyword Google e Ahrefs, scrivevo il brief, generavo i dati strutturati per Google, facevo un controllo finale.
>
> Oggi è una pipeline di 10 step numerati (`00_demo.py → 09_reflect.py`). Ogni step salva un checkpoint in `.tmp/`, quindi se qualcosa si rompe allo step 6 non rifaccio dall'inizio — riparto da lì.
>
> A metà pipeline c'è un checkpoint di riepilogo (anti-fatigue): serve a me per rileggere le decisioni prese prima di entrare nella fase di generazione vera e propria.
>
> All'ultimo step, lo script dà un punteggio da 0 a 100 secondo criteri prestabiliti. **Sotto 90 non si consegna.** Non è una regola che io posso ignorare 'perché ho fretta' — è cablata nel sistema.
>
> Il guadagno vero non è 'va più veloce' — è che **la qualità è costante**. Prima dipendeva da quanto ero stanco, dall'ora del giorno, da quante altre cose avevo in testa. Ora dipende solo dalla specifica scritta una volta."

---

## 6. Talking points per domande tipiche

Domande che mi verranno fatte e come rispondere senza esitare.

### "Ma quindi usi ChatGPT?"
> "Uso Claude Code, che è diverso — è un'AI che vive dentro il mio editor di codice e ha accesso al filesystem. Ma il punto non è quale modello uso. Il punto è che non chatto con l'AI — le faccio eseguire procedure che ho scritto io."

### "E se l'AI sbaglia?"
> "Sbaglia eccome. Per questo il sistema ha tre livelli di controllo: contract check prima, reflection gate dopo, approvazione mia quando l'output va fuori dal mio controllo (tipo prima di pubblicare o inviare). E ogni errore diventa una regola scritta — la probabilità che quell'errore specifico si ripeta scende a zero."

### "Quanto tempo ci hai messo a costruirlo?"
> "Non l'ho 'costruito' — è cresciuto nel tempo, in modo incrementale. Ogni volta che un task mi costava troppo lo trasformavo in skill. Il ROI è asimmetrico: una skill che scrivo in 2 ore, se la uso 50 volte, me ne fa risparmiare 100."

### "Ma è replicabile per qualcun altro?"
> "Sì e no. Le skill specifiche (es. scheda offerta Papernest) servono solo a me. Ma il *pattern* — spec-driven, gotcha-based learning, pipeline con gate — è replicabile in qualsiasi contesto dove fai lavoro ripetitivo con qualità variabile. Non serve sapere programmare per capirlo; basta saper scrivere una procedura."

### "Ma non ti senti sostituibile dall'AI?"
> "Al contrario. Il mio lavoro è **progettare come l'AI lavora**. È un livello sopra l'esecuzione. Il rischio di sostituzione è alto se fai solo esecuzione; è basso se sai costruire i sistemi che fanno lavorare l'AI. In questo senso sto investendo esattamente nella direzione opposta al rischio."

### "Chi controlla che l'AI stia facendo la cosa giusta?"
> "Due cose insieme: i gate automatici (contract check, reflection gate) e io, nei punti dove l'output esce dal mio sistema (prima di pubblicare, inviare, condividere). L'AI non ha autonomia decisionale su niente di esterno. Tutto ciò che diventa visibile ad altri passa dal mio sì."

### "Ma è una cosa che posso fare anch'io?"
> "Sì. La soglia d'ingresso è saper scrivere una procedura in Markdown — stesso livello di complessità di un documento Word con titoli e elenchi. Il primo passo è: prendi un task che rifai spesso con fatica, scrivilo come procedura (Intent, regole, errori comuni, output atteso), falla eseguire. Quando funziona, aggiungi la seconda. In 3 mesi hai un sistema."

---

## 7. Numeri da citare (solo se richiesti, senza sciorinarli)

Tenerli pronti ma usarli solo se l'interlocutore chiede *"in termini di scala"*. Sciorinare numeri senza richiesta suona come vantarsi.

- ~42 skill attive
- ~21 progetti in un unico repository
- ~17 manuali di progetto (CLAUDE.md)
- Pipeline più lunga: 10 step (scheda-offerta)
- Soglia qualità cablata: 90/100
- Gate di qualità: contract check, reflection gate, human gate
- Frequenza di aggiornamento delle skill: continua (ogni errore genera una Gotcha)

---

## 8. Cosa NON dire — trappole retoriche da evitare

- **Non dire "l'AI fa tutto".** Non è vero e fa pensare che sia un giocattolo. Dire: "l'AI esegue procedure scritte da me".
- **Non dire "ho 42 skill".** Da solo è un numero senza senso. Dire: "ho una skill per ogni tipo di task ricorrente — circa 40".
- **Non dire "è automatizzato".** Suggerisce cieco / senza controllo. Dire: "è procedurizzato, con gate di qualità".
- **Non dire "uso ChatGPT".** Impreciso e riduttivo. Dire: "uso Claude Code dentro il mio editor".
- **Non spiegare la tecnica prima della motivazione.** Prima il *perché* (prima non avevo qualità costante), poi il *come* (ho costruito un sistema spec-driven). L'ordine opposto perde l'interlocutore.
- **Non minimizzare con "è solo un hobby".** Non lo è. È un sistema di lavoro, e gli effetti sulla produttività sono misurabili.
- **Non esagerare con "è il futuro del lavoro".** Fa suonare tutto come marketing. Basta dire: "per me funziona, e il pattern è generalizzabile."

---

## 9. La chiusura — una frase per finire

Se devo chiudere un discorso o rispondere a un "e quindi?", la frase giusta è:

> "Il sistema non è importante perché usa l'AI. È importante perché **ogni errore migliora qualcosa di permanente**. Quello è il moltiplicatore."

---

## Quadro mentale — riassunto per me stesso

Quando sono in mezzo al lavoro e perdo il filo di *perché* lo faccio così, torno a queste tre frasi:

1. **Non improvviso.** Se un task lo rifarò, diventa una spec scritta.
2. **Non dimentico gli errori.** Ogni fallimento diventa una Gotcha + un test. Gli errori sono input del sistema, non interruzioni.
3. **Non salto i gate.** La qualità è strutturale, non motivazionale. Se sono stanco oggi, il gate lavora comunque.

Tutto il resto è implementazione.
