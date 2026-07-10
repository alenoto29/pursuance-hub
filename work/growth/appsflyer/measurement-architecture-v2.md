# Architettura di misurazione v2 — la combinazione che tiene tutto insieme

> Revisione completa dopo l'analisi problem-solver (2026-07-07). Integra e supera
> `measurement-architecture-explained.md`: i 4 layer restano validi, ma qui cambiano
> il principio organizzatore e il bersaglio. Scritto semplice, come al solito.
> In fondo: piano d'azione per fasi e la lista onesta di cosa resta irrisolvibile.

---

## 0. Il punto in una frase

Finora abbiamo cercato di rispondere a **"da quale canale arriva ogni install?"**.
La domanda giusta è **"quanto margine incrementale da contratti produce ogni euro
speso per canale?"** — e per rispondere a questa non serve tracciare ogni install:
servono tre sistemi separati, ognuno col suo strumento, tenuti insieme da **una
combinazione di tre pezzi** che finora nessun documento aveva messo a fuoco insieme.

---

## 1. I tre lavori della misurazione (non confonderli mai più)

All'attribuzione stavamo chiedendo tre lavori diversi. iOS li rompe solo se li
tieni impacchettati insieme. Separati, ognuno ha uno strumento che iOS non rompe:

| # | Lavoro | Domanda | Strumento giusto | iOS lo rompe? |
|---|---|---|---|---|
| 1 | **Contare & valorizzare** | quante install? quanto valore vero? | SDK (conta il 100%) + join `af_id`↔`ppn_id` + S2S dal backend | **No** — funziona sempre, anche per install "Organic" |
| 2 | **Ottimizzare le campagne** | come faccio imparare gli algoritmi di Google/Meta? | postback + conversion value SKAN + consent signal + advanced matching | **No** — il segnale serve al network, non a noi: funziona anche se non vediamo nulla |
| 3 | **Allocare il budget** | se spengo X, quanti contratti perdo? | GeoLift + MMM + triangolazione | **No** — aggregato per costruzione, ATT irrilevante |

L'unico lavoro che iOS rompe davvero è "attribuzione user-level per canale" — che,
con i tre lavori coperti, serve quasi solo come vista operativa, non come fondamenta.

**Spiegato a un bambino:** non serve sapere il nome di ogni studente che arriva col
pullman. Serve: (a) contare quanti studenti entrano (facile), (b) dire all'autista
dove conviene fermarsi (gli mandi un segnale), (c) decidere quanti pullman comprare
l'anno prossimo (esperimento: togli un pullman una settimana e guardi cosa succede).
Tre lavori, tre strumenti. Il registro con nome e cognome serviva solo perché
facevamo tutti e tre i lavori con un unico quaderno.

---

## 2. LA COSA CHE MANCAVA — stavamo misurando la cosa sbagliata nel momento sbagliato

Questo è il pezzo che né i documenti esistenti né l'analisi precedente avevano
messo al centro. Ed è il pezzo senza il quale tutto il resto — layer, sensori,
dashboard — misura benissimo **il bersaglio sbagliato**.

### 2a. Il problema del tempo

Tutti i doc trattano implicitamente "conversione = install". Ma il nostro business è:

```
install → registrazione → facture/simulazione → lead → (telefonata Ops) → CONTRATTO
   ↑                                                                          ↑
   qui misura tutto il mondo adtech                    qui stanno i soldi veri
   (secondi)                                           (giorni o settimane dopo,
                                                        spesso al telefono)
```

Le campagne di Google e Meta sono **cannoni che imparano da soli**: sparano, guardano
dove è caduto il colpo, correggono la mira. Ma "dove è caduto il colpo" glielo
diciamo noi, coi postback, **entro finestre corte** (ore o pochi giorni; su iOS le
finestre SKAN per il valore fine sono i primi ~2 giorni). Il contratto firmato
arriva troppo tardi: quando arriva, il cannone ha già sparato altri mille colpi
alla cieca.

**Conseguenza brutale:** se il segnale che rimandiamo è "install" (l'unico che oggi
esisterebbe di default), i cannoni imparano a trovare gente brava a *installare
app* — non gente che *firma contratti électricité e gaz*. Sono popolazioni diverse.
Otterremmo CAC bassissimo e valore zero, e nessuna dashboard ce lo direbbe.

### 2b. La soluzione: l'evento proxy

Serve **UN evento precoce che predice il contratto** e che avviene entro 24-48h
dall'install. Candidati (da validare coi dati funnel esistenti, es. conversion-harness):

- "facture chargée" / "simulazione completata"
- "lead creato" / "richiesta di richiamata"
- "registrazione + primo step switch"

Il criterio di scelta è statistico, non di gusto: l'evento col miglior compromesso
tra *frequenza* (abbastanza volume da far imparare gli algoritmi) e *correlazione
col contratto* (chi lo fa, poi firma). Si calcola dal funnel storico, non si decide
a tavolino.

Questo evento diventa **la palla che tutti i cannoni sparano**, ovunque:

| Dove va | A cosa serve |
|---|---|
| Postback AppsFlyer → Google (Link ID) e Meta | i cannoni Android imparano sul bersaglio giusto |
| Conversion value SKAN (schema da configurare in AppsFlyer) | anche l'aggregato iOS trasporta valore, non solo "install sì/no" |
| KPI della dashboard di triangolazione (Layer 2) | confrontiamo i testimoni su un numero che conta |
| Target del MMM e metrica dei GeoLift (Layer 3) | il budget si alloca sul predittore del margine, non sulle install |

Un solo evento, definito una volta, consumato da tutto. Questo è il tubo in cui
scorre la corrente di tutta l'architettura.

### 2c. Il problema del cliente esistente (il buco invisibile)

Secondo pezzo che nessun sensore di attribuzione può vedere: **una parte delle
install viene da clienti che papernest ce l'hanno già** — scaricano l'app per
gestire il contratto esistente. Se facciamo paid UA, i cannoni impareranno anche a
"riconquistare" la nostra stessa base clienti (facilissima da convertire → CAC
splendido → valore incrementale **zero**).

L'unico che lo vede è il join identità: al login, il backend sa la data di
creazione dell'account. Quindi:

- flag **`is_new_customer`** su ogni evento S2S — le metriche di acquisizione
  contano solo i nuovi;
- l'evento proxy va postbackato come conversione **solo per i nuovi** (o come
  evento separato per gli esistenti);
- sync delle **audience CRM** verso Google/Meta per *escludere* i clienti esistenti
  dalle campagne UA (la feature Audiences citata nelle research notes, step 8 —
  finora l'avevamo letta come strumento di targeting, è prima di tutto uno
  strumento di *esclusione*).

**Spiegato a un bambino:** se conti "quanti studenti nuovi porta il pullman" ma nel
conteggio metti anche quelli che erano già iscritti a scuola e hanno solo preso il
pullman quel giorno, il pullman sembra bravissimo. Non ha portato nessuno di nuovo.

---

## 3. Le due spine dorsali (l'architettura riorganizzata)

I 4 layer del disegno esistente restano. Ma il principio organizzatore cambia: da
"impila sensori" a **"due spine + un principio"**.

### Spina A — Identità e valore (funziona sempre, 100%)

```
af_id (SDK, ogni install)
  └─ setCustomerUserId al login → ppn_id
       └─ S2S dal backend: eventi funnel + is_new_customer + contratto firmato + margine
```

Questa spina non dipende dall'attribuzione: funziona per install attribuite,
organiche, iOS, Android, tutto. È il registro contabile. Senza di lei, nient'altro
ha senso. **Priorità assoluta, prima di qualsiasi campagna.**

### Spina B — Stima del canale, con tier di confidenza dichiarato

Ogni install riceve un canale + un'etichetta di quanto ci fidiamo:

| Tier | Cosa | Esempi |
|---|---|---|
| **T1 — deterministico** | click osservato direttamente | Google/Meta Android (referrer+GAID), OneLink Android, **Apple Search Ads (token AdServices — non richiede ATT!)**, iOS col doppio consenso ATT |
| **T2 — modellato dal network** | il network dichiara, con modello proprio | SKAN/AdAttributionKit aggregato, claim Google via identità first-party (utenti loggati, con consent DMA), Meta AEM, OneLink iOS probabilistico |
| **T3 — inferito da noi** | stima statistica nostra | survey reweighting, quote MMM, correzioni GeoLift |

Regola d'oro (già nel disegno v1, qui rafforzata): **mai un numero senza tier e
senza forchetta**. La dashboard di triangolazione mostra sempre il mix
T1/T2/T3 dietro ogni numero.

### Il principio — sposta la misurazione via dall'install

L'install è il *peggior* punto per misurare su iOS: è l'unico momento che Apple
controlla interamente. Tre spostamenti:

- **Prima** dell'install: cattura identità e attribuzione **sul web** (UTM, gclid,
  login/email), dove ATT non esiste. L'install poi *eredita* il canale dal CRM via
  `ppn_id`. Ogni CTA owned dovrebbe tendere a "continua con la tua email" prima
  dell'handoff allo store.
- **Dopo** l'install: il login aggancia tutto alla Spina A. Il valore si misura lì.
- **Sopra** l'install: aggregato. Le install iOS totali le conosciamo *esattamente*
  (l'SDK conta il 100%); ci manca solo la fonte — e GeoLift non ne ha bisogno:
  KPI = install iOS per provincia, l'esperimento dà l'effetto causale del canale
  senza attribuire nessuno.

---

## 4. Rilettura canale per canale (con gli angoli nuovi)

| Canale | Tier | Angolo nuovo |
|---|---|---|
| Google Ads Android | T1 | modello di riferimento, già mappato. Unica aggiunta: postback = evento proxy, non install |
| Google Ads iOS | T2 (+T1 ~25%) | ODM è spento in EEA → **smettere di studiarlo**. La leva vera: consent plumbing DMA (`ad_user_data`/`ad_personalization` via AppsFlyer) che sblocca i claim first-party di Google (utenti Search/YouTube sono loggati) + conversion value SKAN ben schemati |
| Meta Ads (iOS e Android) | T1 Android / T2 iOS | il click ID conta poco: Meta è people-based (tutti loggati su FB/IG). Leva = advanced matching con email/telefono hashati che già possediamo via `ppn_id` + esclusione audience clienti esistenti |
| **Apple Search Ads** | **T1** | **reframe totale: da "caso strano" a canale privilegiato.** Token AdServices first-party, niente ATT richiesto per l'attribuzione standard. Se serve scala iOS *misurabile*, è qui. (Per questo non appare nella dashboard SKAN: Apple non fa SKAN a se stessa) |
| Owned (sito, email, SMS) + QR | T1 Android / T2 iOS | OneLink ovunque = il determinismo più economico sul mercato. In più: il web non è solo un canale, è la **superficie di cattura identità** — ogni conversione "anonimo → email nota" toglie install dal bucket ignoto per sempre |
| Organico store | n/a | resta la categoria residuale. Ma attenzione: su iOS è **gonfiata** dagli under-count paid — la survey serve soprattutto a stimare P(canale \| apparso-come-Organic) |
| Passaparola, TV, podcast | T3 | solo survey (+ MMM se ci sarà spend variabile). Irrisolvibile per costruzione, va bene così |

---

## 5. Piano d'azione — fasi ordinate per CHI deve agire

Vincolo reale mai scritto finora: **l'app non la costruiamo noi**. Ogni fase è
etichettata: `[APP-ENG]` richiede il team app, `[NOI]` si fa da marketing/growth
senza toccare codice dell'app.

### Fase 0 — Audit fondamenta `[APP-ENG + NOI]` — *prima di spendere 1€*

Checklist da verificare sull'app reale (oggi non sappiamo lo stato di nessuna voce):

- [ ] SDK AppsFlyer installato e attivo? Su entrambi gli OS?
- [ ] `setCustomerUserId(ppn_id)` chiamato al login? Con che copertura %?
- [ ] Il prompt ATT viene mostrato? (se non viene mostrato, IDFA = 0%, non 25% —
      e il "25%" dei doc è pura teoria)
- [ ] CMP nell'app che passa i consent flag DMA/TCF ad AppsFlyer?
- [ ] S2S Events API attiva dal backend? Quali eventi manda oggi?
- [ ] Il backend può calcolare `is_new_customer` al login? (data creazione account)
- [ ] Quali mercati serve l'app? (i doc citano stat francesi, noi lavoriamo IT —
      chiarire prima di calibrare qualsiasi numero)

**Verifica di completamento:** documento di 1 pagina con lo stato reale di ogni voce.

### Fase 0.5 — I 4 numeri `[NOI]` — *in parallelo alla Fase 0*

Dai dati AppsFlyer/CRM esistenti, calcolare:

1. split install iOS/Android (quanto è grande il "problema iOS" in unità reali)
2. % install iOS con IDFA presente (= il nostro vero joint ATT rate — non serve
   cercare benchmark francesi del 2021, lo abbiamo in casa)
3. split spesa per canale/OS (se paid iOS è attivo)
4. % install da clienti esistenti + % utenti con touch web pre-install

**Verifica:** questi 4 numeri decidono quanto investire in ogni fase successiva.
Se iOS è il 20% delle install e il 5% della spesa, il "buco iOS" vale poco in euro.

### Fase 1 — Determinismo owned `[NOI + poco APP-ENG]`

- OneLink su sito, email, SMS, QR (Smart Banner sul sito)
- CTA web identity-first dove ha senso ("continua con email" prima dello store)
- Survey "come ci hai conosciuto?" alla registrazione — tassonomia canali identica
  a quella della dashboard, posizione fissa, sempre attiva

**Verifica:** il traffico owned esce dal bucket Organic; la survey accumula campione.

### Fase 2 — L'evento proxy `[NOI per l'analisi, APP-ENG per il wiring]`

1. Analisi funnel storico → scegliere l'evento proxy (frequenza × correlazione
   col contratto, entro 24-48h)
2. Wiring: postback Google/Meta sull'evento proxy (solo `is_new_customer=true`),
   schema conversion value SKAN sull'evento proxy, advanced matching attivo
3. Audience CRM di esclusione (clienti esistenti fuori dalle campagne UA)

**Verifica:** i network ricevono l'evento proxy; le campagne ottimizzano su quello.

### Fase 3 — Dashboard di triangolazione `[NOI]`

Settimanale, per canale: conteggio T1 + aggregato T2 + self-reported network +
survey → **forchetta + mix di tier**, mai numero secco. KPI = evento proxy e
contratti (Spina A), non install.

**Verifica:** l'azienda guarda un numero solo, con la forchetta dichiarata.

### Fase 4 — Allocazione causale `[NOI]`

- GeoLift quando la spesa lo giustifica (KPI: install/proxy per provincia — su iOS
  funziona perché contiamo tutto, anche senza attribuire)
- MMM bayesiano quando c'è abbastanza storia di spesa variabile
- GeoLift calibra MMM (bussola → mappa, come nel disegno v1)

**Verifica:** decisioni di budget prese su stime causali, non su claim dei network.

---

## 6. Cosa NON fare (importante quanto il resto)

- **Non** continuare la ricerca sul modello di validazione ODM/ICM (gap #2 delle
  research notes): ODM è spento in EEA. Tempo a zero valore per noi.
- **Non** cercare benchmark ATT esterni aggiornati (gap #7): il numero vero è nei
  nostri dati (Fase 0.5, punto 2).
- **Non** fare reverse-engineering della riconciliazione SKAN↔Google (gap #1):
  verificare invece la modalità **SSOT di AppsFlyer** che deduplica per noi, e
  trattare SKAN come testimone separato nella dashboard. Serve non contare doppio,
  non capire il meccanismo esatto.
- **Non** perfezionare oltre la mappatura per-canale: è già al livello di dettaglio
  utile. Ogni ora in più lì è un'ora tolta alla Fase 0.
- **Non** lanciare paid iOS UA a scala prima che evento proxy + flag new/existing
  esistano: compreremmo installatori seriali e riconquisteremmo clienti nostri,
  con dashboard che dicono "tutto benissimo".
- **Non** partire col MMM prima di avere mesi di storia con spesa variabile:
  modello senza dati = numeri a caso con l'aria seria.

---

## 7. Cose da verificare (dichiarate, non nascoste)

- Stato/nome attuale della modalità **SSOT** di AppsFlyer per dedup SKAN vs
  attribuzione tradizionale.
- **AdAttributionKit** (successore di SKAN, iOS 17.4+): se disegnamo lo schema
  conversion value ora, disegnarlo per AAK, non per SKAN legacy.
- Meccanica esatta del probabilistic matching OneLink su iOS e sua conformità
  policy Apple (zona grigia nota del settore) — rilevante ma non bloccante, perché
  con CTA identity-first diventa fallback, non meccanismo portante.
- Tool AppsFlyer per la gestione dello schema conversion value (Conversion Studio
  o equivalente attuale).

---

## 8. La combinazione, in una frase

> **Spina identità** (af_id↔ppn_id↔contratto, con flag new/existing)
> × **evento proxy precoce** (la palla che tutti i cannoni sparano)
> × **consent plumbing** (ATT prompt + flag DMA che sbloccano l'identità
> first-party di Google e Meta)
> = ogni altro pezzo (SKAN, OneLink, survey, triangolazione, GeoLift, MMM)
> smette di essere un cerotto e diventa un consumatore affidabile.

I tre pezzi sono moltiplicati, non sommati: se uno è zero, il prodotto è zero.
Un'architettura di sensori perfetta che ottimizza sul bersaglio sbagliato
(install, o clienti già nostri) misura benissimo la cosa sbagliata.

### Riassunto per un bambino di 5 anni

1. Non serve sapere il nome di chi entra: serve **contare** (facile, lo facciamo
   già al 100%), **dire ai cannoni dove mirare**, e **decidere quanti cannoni
   comprare**.
2. I cannoni di Google e Meta imparano da soli, ma imparano **da quello che gli
   diciamo noi**. Se gli diciamo "bravo, un download!", imparano a trovare gente
   che scarica. Se gli diciamo "bravo, uno che ha caricato la facture!", imparano
   a trovare gente che poi firma. **La palla giusta vale più del cannone.**
3. Alcuni che entrano **erano già nostri clienti**: contarli come nuovi è barare
   (con noi stessi). Solo il registro degli account li riconosce.
4. Su iPhone non si può vedere da dove arriva la gente **nel momento in cui entra**
   — e allora misuriamo prima (sul web), dopo (al login), o dall'alto
   (esperimenti per provincia). La porta è cieca, il resto della casa no.
5. Ogni numero che mostriamo dice sempre **quanto ci fidiamo** (T1/T2/T3) e ha
   sempre **una forchetta**. Un numero secco senza fonte è una bugia vestita bene.
