# Anatomia di una skill — capire ogni sezione, con esempi veri

> **Per me.** Questo file serve a capire in profondità *cosa* va in ogni sezione di una `SKILL.md` e *perché*. Non è teoria astratta — uso una skill reale del mio repo, `work/seo/skills/arera-comparator/SKILL.md`, come esempio filo rosso per ogni sezione. Così vedo come la teoria si traduce in pratica nel mio stesso lavoro.
>
> **Metodo di lettura.** Per ogni sezione trovi: cosa è, perché esiste, esempio dal mio repo, errore tipico che devo evitare, una domanda di auto-verifica.

---

## Prima di tutto — perché esiste questa struttura

Una `SKILL.md` non è un documento descrittivo. **È una specifica eseguibile**: l'AI la legge e ne ricava abbastanza contesto per agire senza improvvisare. La struttura a 8 sezioni non è decorativa — ognuna risolve un problema diverso:

| Sezione | Risolve il problema di… |
|---------|-------------------------|
| **Intent** | *"L'AI ottimizza per la metrica sbagliata."* Definisce cosa conta come successo e cosa no. |
| **Gotchas** | *"Ho già visto questo errore, eppure è tornato."* Memoria degli errori passati. |
| **Runtime Rules** | *"L'AI ha improvvisato una regola sua."* Vincoli non negoziabili. |
| **Test Prompt** | *"Sembra funzionare, ma come lo verifico?"* Criteri oggettivi di qualità. |
| **Input** | *"Mancavano dei dati e l'AI ha tirato a indovinare."* Fail-fast sugli input incompleti. |
| **Workflow** | *"Ha saltato uno step."* Sequenza ordinata di azioni. |
| **Output (Contract)** | *"La skill successiva si è rotta perché l'output era mal formato."* Interfaccia tra skill. |
| **QA Gates** | *"Ho consegnato qualcosa di sbagliato."* Check pre-consegna binari. |

L'ordine nel file (`Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates`) non è casuale: prima il *perché*, poi i *vincoli*, poi *come verifichi*, poi *come esegui*, poi *cosa consegni*.

---

## 0. Intent — il "perché" (prologo necessario)

*Non me l'hai chiesto esplicitamente, ma salto questa e tutto il resto perde l'ancoraggio. Tre righe e ci siamo.*

### Cosa è
Obiettivo misurabile + cosa ottimizzare + cosa sacrificare + come riconosci il successo + come riconosci il fallimento.

### Esempio (arera-comparator)
- **Obiettivo:** confrontare 8 file ARERA e produrre un report con change report + ranking in <5 min
- **Ottimizza per:** completezza e accuratezza dei dati
- **Sacrifica:** estetica del report
- **Successo:** "Alessandro legge il report e sa esattamente cosa è cambiato"
- **Fallimento:** "offerte mancanti, prezzi errati, o classifiche che includono valori fittizi"

### Perché è il prologo
Senza Intent, tutte le sezioni dopo perdono un riferimento. Se la skill non dichiara che "accuratezza > estetica", l'AI potrebbe passare tempo a formattare invece di verificare i dati.

---

## 1. Gotchas — la memoria degli errori

### Cosa è
Una lista di **errori realmente successi** (o comportamenti prevedibilmente sbagliati) con la regola che li previene. **Non ipotesi**, non "potrebbe succedere": cose viste con i tuoi occhi.

### Perché esiste
È la sezione ad **alto segnale per unità di riga**. Senza Gotchas, l'AI ripete gli errori tipici del dominio ogni volta da capo. Con le Gotchas, un errore visto una volta non si ripete più — su nessuna esecuzione futura.

È anche il layer di apprendimento del sistema (il Layer 5 del tuo schema mentale). Il ciclo canonico è:

```
fallimento reale → Gotcha aggiornata → fix del problema → commit insieme
```

Non dopo. Non "quando ho tempo". **Nel momento del fallimento**, perché hai il contesto fresco.

### Esempio (arera-comparator, gotcha vera)
> **Valori zero nelle fisse**: alcune offerte fisse hanno prezzo 0 — è un valore fittizio/placeholder, NON un'offerta gratuita. Flaggare sempre e mettere in fondo alla classifica.

Questa Gotcha nasce da un errore vero: l'AI aveva messo un'offerta con prezzo 0 in cima al ranking come "la più economica". Ora, qualsiasi skill che opera su dati ARERA sa che 0 ≠ gratuito.

Altri esempi concreti nel file:
- "Delimiter CSV" — alcuni file usano `;`, altri `,`. Auto-detect.
- "Framing bias da fonti esterne" — i file ARERA sono puri, ma se integrati con testo competitor ("leader di mercato") rischiano di biasare l'output.
- "Prompt injection in XML/CSV" — campi CSV con istruzioni nascoste. Sanitizzare prima.

### Errore tipico da evitare
**Gotchas ipotetiche scritte "per sicurezza".** Se scrivi "Attenzione: l'output potrebbe essere troppo lungo" senza averlo *visto succedere*, stai sporcando il segnale con rumore. La skill diventa prolissa e l'AI smette di prendere sul serio le Gotchas vere.

Regola dura: **una Gotcha entra solo dopo un fallimento reale.** Prima di quel momento, nella skill nuova, scrivi solo `Da popolare dopo 3-5 usi reali.`

### Check su te stesso quando scrivi una Gotcha
> *"Posso citare l'esecuzione specifica, il dato specifico, o l'output specifico che mi ha fatto scrivere questa Gotcha? Se no, la sto inventando."*

---

## 2. Runtime Rules — i vincoli non negoziabili

### Cosa è
Regole **specifiche, massimo 8**, che l'AI deve rispettare senza interpretazione. Non "sii accurato" — roba come "usa solo i dati del file ARERA, mai integrare con conoscenza pregressa del modello".

### Perché esiste
Senza Runtime Rules, l'AI applica il suo "buon senso" — che è uno spazio enorme e non sempre coincide con quello che serve a te. Le Runtime Rules **restringono lo spazio delle decisioni** a quelle che vuoi.

Il limite di 8 non è arbitrario: oltre quella soglia l'AI perde il focus e tratta le regole come suggerimenti. Meno regole, più dure. Se ne hai 15, probabilmente 10 sono guidelines e non regole — e vanno spostate nel workflow o eliminate.

### Esempi (arera-comparator)
1. **Eseguire SEMPRE lo script Python** — il confronto è deterministico, non farlo "a mano"
2. **Zero = fittizio per fisse** — mai classificare un'offerta fissa con prezzo 0 come "la più economica"
3. **8 classifiche obbligatorie** — Luce ML fisse/var, Luce PLACET fisse/var, Gas ML fisse/var, Gas PLACET fisse/var
4. **Report in italiano** — il codice è in inglese, l'output è in italiano
5. **Se un file non viene parsato** — STOP e avvisare Alessandro, non procedere con dati parziali

Nota quanto sono **specifiche**: numeri esatti (8), categorie esatte (Luce ML fisse/var…), comportamento esatto su errore (STOP). Niente aggettivi.

### Errore tipico da evitare
**Runtime Rules generiche tipo "Sii preciso", "Verifica i dati", "Non inventare".** Queste non restringono niente — sono rumore che fa sembrare la skill più "solida" ma non cambia il comportamento. Una Runtime Rule generica = zero Runtime Rules.

Test: se puoi applicare la regola a 10 skill diverse senza cambiarla, è troppo generica.

### Check su te stesso
> *"Se togliessi questa regola, cambierebbe qualcosa nell'output? Se la risposta è 'non saprei', la regola è rumore."*

---

## 3. Test Prompt — i casi di verifica

### Cosa è
2-5 prompt concreti che puoi lanciare per **verificare se la skill fa ciò che deve fare**. Non testano "se l'AI ha seguito gli step" — testano **l'output finale**.

Tre categorie:
- **Happy path**: input normale, output atteso
- **Stress test / edge case**: input rotto, estremo, degenere
- **Regressione**: caso ricavato da una Gotcha passata

### Perché esiste
È l'unico modo per **sapere** se la skill funziona senza rifare il lavoro a mano ogni volta. Senza test, "funziona" è un'impressione; con test, è una misura.

Regola chiave: **i test non devono essere derivabili leggendo il workflow**. Se un test si risolve semplicemente eseguendo gli step scritti, non sta testando niente — sta confermando che hai scritto gli step che volevi scrivere. Un buon test è un *holdout set*: verifica se l'output è utile dal punto di vista del destinatario, indipendentemente dal processo.

### Esempi (arera-comparator)
**Happy path:**
> "I file Gas PLACET hanno 3 offerte in meno rispetto a prima — il report le elenca tutte e 3 come rimosse?"

**Stress test:**
> "I due snapshot sono identici (zero differenze tra before e after) — il change report mostra 'nessuna variazione' per ogni categoria, non sezioni vuote?"

**Regressione (dalla Gotcha "prezzo 0 = fittizio"):**
> "3 offerte fisse hanno prezzo 0.000000 — tutte e 3 sono in fondo alla classifica con flag ⚠️, nessuna appare nelle prime 10 posizioni?"

### Errore tipico da evitare
**Test che descrivono il processo invece dell'output.** Esempio sbagliato:
> "Lo script legge i file before, poi legge i file after, poi fa il diff."

Questo non è un test — è una descrizione. Il test giusto:
> "Dati questi 8 file specifici, l'output contiene esattamente 3 offerte rimosse nella categoria X?"

### Check su te stesso
> *"Se una persona che non ha mai visto il workflow prende il test e lo esegue, può dire 'sì funziona' o 'no non funziona' senza ambiguità? Se non può, il test è debole."*

---

## 4. Input — i dati in ingresso

### Cosa è
Lista dei file/dati che la skill si aspetta, **con formato esatto e comportamento fail-fast se mancano**.

### Perché esiste
L'errore più comune (e più caro) in una skill è partire con dati incompleti o in formato sbagliato e scoprirlo a metà pipeline. La sezione Input definisce **un contratto esplicito**: se i dati non sono in questo formato, la skill non parte — invece di tirare a indovinare.

È anche la prima difesa contro il **prompt injection / agent traps**: se la skill si aspetta un CSV con 4 colonne specifiche, un file con istruzioni nascoste in una colonna extra viene flaggato come input malformato.

### Esempio (arera-comparator)
> - **8 file ARERA** (4 per data, mix XML/CSV accettato):
>   - `*E_MLIBERO*` — Elettricità Mercato Libero
>   - `*E_PLACET*` — Elettricità PLACET
>   - `*G_MLIBERO*` — Gas Mercato Libero
>   - `*G_PLACET*` — Gas PLACET
> - I file vengono messi in `input/before/` e `input/after/`
> - Se i file non seguono la naming convention ARERA, **chiedere ad Alessandro quale file è quale**

Due cose importanti:
1. **Naming pattern esatto** (`*E_MLIBERO*`) — non "file di elettricità", ma il pattern che il parser cercherà
2. **Comportamento esplicito se il pattern non matcha**: chiedere, non improvvisare

### Errore tipico da evitare
**Input descritto in linguaggio naturale vago.** Esempio sbagliato:
> "I file ARERA degli ultimi due snapshot."

Questo lascia tutto alla libera interpretazione. Cosa significa "ultimi"? Dove li cerco? In che formato? Cosa faccio se ce ne sono 5 invece di 4? La sezione Input deve rispondere a queste domande *prima* che si presentino.

### Check su te stesso
> *"Se un'altra persona (o l'AI fra sei mesi) legge solo la sezione Input, sa dove mettere i file, con che nome, e cosa succede se ne manca uno?"*

---

## 5. Workflow — la sequenza delle azioni

### Cosa è
Step numerati e ordinati, con **decision points espliciti** dove serve, e **almeno uno step di validazione prima della consegna**.

### Perché esiste
Il Workflow è il "come" effettivo. È l'unica sezione dove è accettabile dire all'AI passo per passo cosa fare — perché gli altri sezioni hanno già definito il perché, i vincoli, e i criteri di successo. Qui è solo esecuzione.

Due regole cruciali:
1. **Mai skippare la validazione.** Lo step penultimo deve essere sempre un controllo di qualità sull'output, *prima* della consegna.
2. **Non essere railroading.** Se scrivi micro-istruzioni per ogni singola decisione, blocchi l'AI dall'adattarsi a casi non previsti. Dare informazioni + flessibilità, non script chirurgici.

### Esempio (arera-comparator, struttura reale)
```
Step 1 — Organizza input
  1. Ricevi i file
  2. Salva in before/ e after/
  3. Verifica: 4 file per cartella, 4 categorie coperte

Step 2 — Ispezione file
  1. Per ogni file: verifica formato, encoding, delimiter
  2. Leggi le prime 5 righe per confermare struttura
  3. Se formato inatteso → adatta il parser → torna a Step 2

Step 3 — Esecuzione script
  (comando bash esatto)

Step 4 — Validazione output     ← step di validazione obbligatorio
  1. Verifica 4 categorie nel change report
  2. Verifica 8 classifiche presenti
  3. Verifica che nessuna offerta con prezzo 0 sia in cima
  4. Se fallisce → correggi e riesegui

Step 5 — Consegna
```

Nota:
- **Decision point esplicito** nello Step 2: "se formato inatteso → torna a Step 2". Non "sii flessibile".
- **Step 4 è di validazione**, non di esecuzione.
- **Comando bash esatto** allo Step 3, non "esegui lo script".

### Errore tipico da evitare
**Workflow senza step di validazione.** Se il workflow va direttamente da "esegui" a "consegna", la qualità dipende dalla fortuna di quella esecuzione. Uno step di validazione esplicito prima della consegna è quasi sempre la cosa più importante del workflow.

Altro errore: **workflow troppo dettagliato sui decision point ovvi.** Se scrivi "Step 3.4.2.1: se il file è in italiano, leggilo comunque" stai rubando agibilità all'AI. Le regole speciali vanno nelle Runtime Rules, non annegate nel workflow.

### Check su te stesso
> *"Il workflow ha uno step di validazione prima della consegna? Se no, il gate di qualità della skill è solo nella mia attenzione — e la mia attenzione non è affidabile."*

---

## 6. Output / Output Contract — cosa esce, in che forma

### Cosa è
**Output**: i deliverable prodotti dalla skill, con naming convention e formato esatto.
**Output Contract** (solo se la skill è parte di una pipeline): i campi obbligatori che la skill *successiva* si aspetta, più un esempio minimo di output valido.

### Perché esiste
**Output** esiste per dare certezza al consumatore umano: "So cosa riceverò, dove, con che nome, con che struttura".

**Output Contract** esiste per un motivo diverso: quando una skill produce dati consumati da un'altra skill, l'handoff è un **contratto implicito** — e i contratti impliciti si rompono al primo cambio. Rendendo il contratto esplicito:
1. La skill ricevente può validare l'input *prima* di partire (fail-fast)
2. Se modifichi la skill produttrice, vedi subito se rompi il contratto
3. L'AI sa esattamente che campi deve produrre, senza "interpretare"

### Esempio output (arera-comparator)
> `output/report.md` — Report Markdown con:
> - **Parte 1 — Change Report**: per ogni categoria, tabelle di offerte rimosse/aggiunte/variate + conteggio invariate
> - **Parte 2 — Classifica**: 8 tabelle (luce/gas × ML/PLACET × fisse/var), top 20 per ciascuna, con nome, fornitore, prezzi, CCV, flag zero

**Nota:** arera-comparator non ha Output Contract perché **non è in pipeline** — produce un report per te, non input per un'altra skill. Va bene così. L'Output Contract è obbligatorio **solo** se la skill alimenta un'altra skill.

### Esempio dove l'Output Contract servirebbe
Nella pipeline `spec_offerte_ready → offer-page-generator` (Gate pattern), il Differentiation Report prodotto dalla prima deve avere campi fissi che la seconda legge. Se la prima cambia nomi di campi, la seconda si rompe senza errori — sembra funzionare ma produce spazzatura. L'Output Contract previene questo.

Uno schema di Output Contract tipico:
```markdown
## Output Contract

### Campi obbligatori
- `offer_id`: string, identificatore univoco
- `differentiators`: array di stringhe (min 3, max 7)
- `target_keyword`: string, keyword primaria

### Formato
Markdown con sezioni fisse: `## Intent`, `## Differentiators`, `## Target Keyword`

### Esempio minimo valido
(...esempio inline...)

### Regola
La skill ricevente valida il contratto PRIMA di partire. Campo mancante → STOP.
```

### Errore tipico da evitare
**Output descritto come "un report" senza formato esatto.** Se scrivi "la skill produce un report di analisi", hai 0 garanzie su cosa conterrà quel report. Specifica: file path, estensione, sezioni obbligatorie, campi chiave.

Errore parallelo: **Output Contract mancante quando serve.** Se due skill sono in pipeline e la prima non ha un Output Contract, è solo questione di tempo prima che la seconda si rompa per un cambio minimo a monte.

### Check su te stesso
> *"Questa skill alimenta un'altra skill? Se sì, ha un Output Contract? Se sì, l'Output Contract include un esempio minimo di output valido?"*

---

## 7. QA Gates — i check pre-consegna

### Cosa è
Una **checklist binaria** (sì/no per ogni item) che deve passare prima di dire "fatto". Non review aperta, non valutazione soggettiva — **criteri misurabili**.

### Perché esiste
Senza QA Gates, la qualità dipende dalla tua attenzione in quel momento. Con i QA Gates, la qualità è **strutturale**: anche se sei stanco, anche se hai fretta, anche se è venerdì sera, il gate lavora comunque.

Il formato binario è cruciale. Un QA Gate "il report è di buona qualità?" non è un gate — è una domanda retorica. Un QA Gate "il report contiene esattamente 8 classifiche?" è un gate vero: conti, è 8 o non è 8.

### Esempio (arera-comparator)
```
- [ ] Tutti i file parsati senza errori (0 file skippati)
- [ ] 4 categorie presenti nel change report
- [ ] 8 classifiche presenti nel ranking
- [ ] Nessuna offerta fissa con prezzo 0 nelle prime 10 posizioni
- [ ] CCV riportato dove disponibile
- [ ] Conteggio offerte before/after coerente
  (removed + unchanged + changed = before;
   added + unchanged + changed = after)
```

Ogni item è **verificabile in 5 secondi** e dà una risposta univoca. Non c'è spazio per "beh, dipende".

Nota l'ultimo item: è un **check di conservazione** (l'aritmetica deve tornare). Questi check "impossibili da ingannare" sono particolarmente preziosi — se l'aritmetica non torna, qualcosa è stato perso nel processo e lo scopri subito.

### Differenza con i Test Prompt
I Test Prompt servono a verificare che la skill *in generale* funzioni su input diversi. I QA Gates servono a verificare che *questa specifica esecuzione* sia consegnabile. Test = "la skill è buona", QA Gate = "questo output è consegnabile".

### Errore tipico da evitare
**QA Gates soggettivi.** "Il report è chiaro?", "L'output è di alta qualità?", "L'analisi è accurata?". Questi non sono gate — sono desideri. Un gate è binario: sì o no, senza interpretazione.

Altro errore: **QA Gates che ripetono le Runtime Rules.** Se una Runtime Rule dice "8 classifiche obbligatorie", il QA Gate non deve ridire "verifica che ci siano 8 classifiche" come regola — deve **verificare** che effettivamente ci siano. Una è la regola, l'altro è il controllo che la regola sia stata rispettata. Sembrano simili ma hanno ruoli opposti.

### Check su te stesso
> *"Potrei passare questa checklist a qualcuno che non sa niente del dominio e lui saprebbe dire per ogni item sì o no? Se no, gli item sono troppo soggettivi."*

---

## Come si legano tra loro — il cerchio completo

Le 8 sezioni non sono indipendenti. Sono un sistema circolare:

```
Intent → definisce il successo
  ↓
Gotchas + Runtime Rules → restringono lo spazio delle decisioni
  ↓
Test Prompt → come verifichi che la skill in generale funzioni
  ↓
Input → fail-fast sui dati malformati
  ↓
Workflow → esecuzione con validazione finale esplicita
  ↓
Output / Contract → cosa esce, in che forma, per chi
  ↓
QA Gates → verifica binaria che questa esecuzione sia consegnabile
  ↓
(se fallisce un gate o un test) → aggiorna Gotchas → fix → commit → cerchio si chiude
```

Il cerchio è il Layer 5 del tuo schema mentale — il layer di apprendimento. Ogni fallimento rialimenta le Gotchas, che restringono ulteriormente lo spazio delle decisioni, che rendono l'esecuzione successiva più precisa.

---

## Il riassunto in 7 frasi — una per sezione

Da tenere a mente quando scrivi (o modifichi) una skill:

1. **Gotchas**: solo errori realmente successi, mai ipotesi.
2. **Runtime Rules**: massimo 8, specifiche, se le togli cambia l'output.
3. **Test Prompt**: testano l'output, non il processo — almeno un edge case.
4. **Input**: formato esatto, comportamento esplicito se mancano.
5. **Workflow**: numerato, con uno step di validazione obbligatorio prima della consegna.
6. **Output / Contract**: formato esatto; Contract obbligatorio solo se la skill è in pipeline.
7. **QA Gates**: checklist binaria, ogni item verificabile in 5 secondi.

---

## L'auto-domanda finale

Quando ho finito di scrivere una skill, prima di salvarla mi fermo e mi chiedo:

> *"Se un'AI (o una me stessa di sei mesi fa) legge solo questo file, senza altro contesto, può eseguire la skill correttamente? Se no, cosa manca?"*

La risposta quasi sempre punta a una sola cosa: **un Test Prompt che verifichi l'output in modo oggettivo**. Se ho quello, le altre sezioni hanno un metro per auto-validarsi.
