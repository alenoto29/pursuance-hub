# Feedback su `advisor-prompt.md`

## Verdetto

Il prompt è molto forte e già sopra la media: fornisce contesto, dati, decisioni contestabili, limiti e un output ordinato. Prima di usarlo correggerei però alcuni problemi strutturali; altrimenti rischia di generare una risposta brillante ma troppo sicura di sé, dispersiva o basata su inferenze trattate come fatti.

Il deck reale chiude il principale gap iniziale — la mancanza del deliverable da esaminare — ma soltanto se viene allegato al modello e il prompt gli ordina esplicitamente di ispezionarlo.

## Modifica prioritaria: rendere il deck la fonte di verità

Aggiungerei all'inizio del prompt:

> The attached PowerPoint is the deliverable under review. Inspect every slide visually before answering. The deck itself is the source of truth; section 7 is only an orientation map. Cite the slide number for every deck-specific finding. Include clipping, overflow, unfinished placeholders, hierarchy and readability under “what would embarrass me”.

Senza questa istruzione, il modello potrebbe limitarsi a giudicare il riassunto delle 24 slide anziché il contenuto che il Brand team vedrà davvero.

Ora che il `.pptx` è disponibile, si può anche ridurre sensibilmente la sezione 7. Conviene conservare i dati grezzi, le decisioni bloccate e i dubbi reali, eliminando invece buona parte del duplicato slide-by-slide.

## Problemi principali del prompt

### 1. Manca una gerarchia esplicita delle evidenze

Nel prompt convivono:

- dati misurati dell'account;
- inferenze strategiche;
- label algoritmiche di Google;
- ipotesi ASO;
- claim di prodotto non verificati;
- giudizi linguistici.

L'advisor potrebbe trattarli come fatti equivalenti. Aggiungerei:

> For every criticism, label the basis as `ACCOUNT DATA`, `PLATFORM DOCUMENTATION`, `INFERENCE`, or `MARKETING JUDGMENT`. State confidence as high, medium, or low. Do not turn directional asset data into causal conclusions.

### 2. Il tono adversarial può produrre disaccordo artificiale

Le formule “find what is wrong” e “what would embarrass me” sono utili, ma possono spingere un modello a inventare problemi per dimostrare severità. Inserirei:

> Do not manufacture disagreement. Explicitly mark decisions that are defensible, even if imperfect, and distinguish “wrong” from “reasonable but weakly evidenced”.

### 3. Il claim centrale non è ancora production-safe

La strategia rende i 20 crediti gratuiti permanenti e li stampa su ogni asset, ma expiry, copertura del flusso completo ed eligibility non sono confermati da Product. Non è un semplice known hole: può invalidare C1, metadata, screenshot e parte del piano produttivo.

Aggiungerei:

> Treat “20 free inspections” as provisionally available but not production-safe until Product confirms expiry, full-flow coverage and eligibility rules. Say which recommendations are blocked by this dependency.

Anche “Everything below is real data. Nothing is hypothetical” è troppo assoluto. Meglio:

> All account metrics are real; product mechanics explicitly marked as unconfirmed remain unverified.

### 4. La review linguistica è definita troppo largamente

“Every FR string above” include anche recensioni verbatim, copy dei competitor, query e metadata live. Probabilmente non è ciò che serve. Suggerimento:

> Review every French string proposed for production in slides 8–21. Do not correct review verbatims, competitor quotations, raw search terms or the current store description unless they affect a strategic conclusion.

### 5. Il ruolo richiesto combina troppe specializzazioni senza separarle

Il modello deve agire contemporaneamente come esperto UA, ASO, measurement, copywriter francese e revisore di rischi legali. È possibile, ma il prompt dovrebbe imporgli di lavorare per lens e di non trasferire automaticamente la stessa confidenza da un dominio all'altro.

### 6. Manca una metrica aziendale primaria

Il prompt fornisce CPI e cost per credit used, ma non chiarisce quale decisione economica il deck debba migliorare. Se il giudizio deve fermarsi all'acquisition, va dichiarato. Se deve valutare il valore dell'offerta, servono almeno paid conversion, tempi di consumo dei crediti, retention o un target economico.

## Miglioramenti secondari

- Chiarire “cite the number”: chiedere di citare numero di slide o decisione e metrica esatta, quando applicabile.
- Rendere neutra la domanda sulla caution. “Did I reject one execution, the underlying message, or neither?” orienta meno della risposta suggerita nella formulazione attuale.
- Per affermazioni mutevoli su Apple, Google Play, formati e attribution, richiedere verifica su documentazione ufficiale aggiornata con link.
- Limitare ogni sezione a 3–5 finding, esclusa la copy review, per evitare una risposta dispersiva.
- Rimuovere l'ID della campagna: non aiuta il ragionamento e aggiunge un dettaglio sensibile non necessario.
- Specificare che i known holes non vanno ripetuti, ma devono essere classificati come blocker quando cambiano effettivamente il verdetto.

## Formato di output consigliato

Aggiungerei questo contratto:

> For each finding provide: severity (`BLOCKER`, `MAJOR`, `MINOR`), slide or decision number, evidence basis, confidence, criticism, and one concrete action. Do not repeat the same issue across sections. Reserve `BLOCKER` for something that could invalidate production or materially mislead the audience.

E all'inizio dell'output:

> Start with at most three assumptions that materially limit the review. Do not repeat the known holes unless one changes your verdict.

## Cosa funziona già bene

Terrei invariati:

- “critique, not a rewrite”;
- la distinzione fra dati misurati e proxy web;
- l'elenco delle decisioni già bloccate ma contestabili;
- “untested, not failed” per C5;
- la sezione known holes;
- il top 5 finale ordinato per priorità;
- il divieto di ricapitolare il brief.

## Problemi emersi dal deck reale

Questi difetti non erano ricavabili dal solo prompt e dimostrano perché l'ispezione del `.pptx` deve essere obbligatoria.

### QA visivo

- I titoli risultano tagliati sul margine sinistro nelle slide 4, 6, 12, 14, 16, 18 e 20.
- La slide 13 contiene un punto isolato sotto la conclusione, probabilmente un bullet orfano.
- Nella slide 19 il keyword field è spezzato e ammassato verticalmente: formalmente entra, ma non è leggibile durante una presentazione.
- Nella slide 9 C5 appare sotto le due card principali con una gerarchia molto più debole: visivamente comunica “nota a margine”, non quinto concept.
- La slide 22 appare incompleta per via dei tre grandi placeholder rosa e contraddice l'affermazione secondo cui il deck può essere inviato così com'è.

### Contraddizioni e conclusioni troppo forti

- La slide 7 mostra `Etat des lieux facile` come app gratuita, ma conclude “Nobody has a free tier”. Anche se “app free” e “free tier” non sono necessariamente la stessa cosa, la distinzione non viene spiegata e la contraddizione è immediatamente attaccabile.
- Sempre nella slide 7, il valore di circa 100 € deriva implicitamente da 20 × 4,99 €. Usando il pack da cinque crediti, 20 crediti costano invece 79,96 €. Va dichiarata la base del confronto oppure usato il valore pack.
- Nella slide 4, “Free is the single strongest lever we have” è più causale di quanto consentano i dati: la performance della keyword misura soprattutto l'intent dell'utente e non l'effetto creativo dell'offerta, che non è ancora menzionata negli asset.
- Nella slide 14, “We already know what works” contraddice la caveat sui soli 12 giorni di dati e sull'attribuzione combination-served.
- Le affermazioni secondo cui Apple indicizza via OCR il testo degli screenshot e i primi 250 caratteri della descrizione Play avrebbero bisogno di una fonte ufficiale aggiornata o di una formulazione meno assoluta.

## Top 5 interventi sul prompt

1. Allegare il deck e imporre l'ispezione visiva completa, citando ogni finding con il numero di slide.
2. Far classificare ogni critica per tipo di evidenza, livello di confidenza e severità.
3. Trattare i 20 crediti come dependency bloccante finché Product non ne conferma le condizioni.
4. Limitare la copy review alle stringhe proposte per la produzione.
5. Chiedere di distinguere ciò che è sbagliato da ciò che è ragionevole ma sostenuto da evidenze deboli.

---

## Correzione della diagnosi visiva (aggiunta 2026-08-07, dopo verifica sul file)

Due finding della sezione "QA visivo" erano diagnosi sbagliate di sintomi reali:

- **"Titoli tagliati sulle slide 4, 6, 12, 14, 16, 18, 20"** — non è un difetto per-slide.
  Verificato sul `.pptx`: tutte e 23 le slide di contenuto hanno il titolo generato dalla stessa
  primitiva `slide_base()` con geometria identica (`left=24.5`, `width=580`). Un difetto
  selettivo è impossibile. La causa reale è la **portabilità del font**: Nunito Sans non è
  installato, non è incorporato nel file, e la sostituzione (Verdana/Calibri) ha metriche più
  larghe che mandano a capo i titoli lunghi.
- **"Bullet orfano nella slide 13"** — nessun paragrafo orfano nel sorgente: cercati tutti i
  paragrafi contenenti solo il glifo, zero occorrenze in tutto il deck. Era il punto finale
  mandato a capo dallo stesso reflow da sostituzione font.

Mitigazione applicata: tutti i titoli portati sotto i 44 caratteri, così reggono anche con il
font sostituito. Restano valide le opzioni di fondo (incorporare il font, installarlo sulle
macchine Brand, distribuire anche un PDF, o adottare un font garantito).

Gli altri finding della sezione — keyword field illeggibile (slide 19), gerarchia debole di C5
(slide 9), placeholder rosa in contraddizione con "sendable as is" (slide 22), contraddizione sul
free tier e aritmetica dei ~100 € (slide 7), overreach causale (slide 4), tono di slide 14, e
claim OCR / primi 250 caratteri — sono confermati e corretti nel deck.
