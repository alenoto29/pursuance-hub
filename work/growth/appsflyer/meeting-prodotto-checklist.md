# Meeting Prodotto — Setup AppsFlyer: cosa chiudere

**Contesto:** stiamo finalizzando il setup di AppsFlyer per l'app (mercato Francia).
Le integrazioni Meta Ads, Google Ads e Apple Ads sono già collegate lato dashboard.
Prima di andare live faremo campagne di test. Obiettivo di questo meeting: assicurarci
che **non perdiamo nulla nel tracking** — tutto ciò che riguarda l'analisi dati viene dopo
e non è compito nostro.

Nella slide del flusso MMP ci sono 3 pallini arancioni = 3 punti dove serve
coordinamento con Prodotto/Dev. Questo documento li spiega uno per uno.

---

## Come funziona il giro completo (ripasso in 30 secondi)

1. L'utente clicca un annuncio → il network (Google/Meta) si segna il click.
2. L'utente installa l'app → al primo avvio l'SDK di AppsFlyer crea un ID
   dell'installazione (**af_id**).
3. AppsFlyer chiede ai network "questo install è vostro?" → uno lo rivendica,
   oppure l'install è organico.
4. Al login, l'app dice ad AppsFlyer "questo af_id corrisponde al nostro utente
   **ppn_id**" → da qui in poi possiamo collegare install e utente CRM.
5. Gli eventi (registrazione, conversione...) arrivano ad AppsFlyer, che li
   rimanda ai network → i network li usano per ottimizzare le campagne.

Se uno di questi anelli è rotto, tutto quello a valle perde pezzi.
Il meeting serve a verificare gli anelli che stanno **dentro l'app e nel backend**,
cioè quelli che controlla Prodotto.

---

## Pallino 1 — L'SDK dentro l'app

L'SDK di AppsFlyer è il pezzo di codice dentro l'app che fa partire tutto.
Se è configurato male, il tracking nasce già rotto.

### 1a. Basi
Quale versione dell'SDK c'è? È integrato in modo nativo o tramite un wrapper
(es. Flutter, React Native)? La dev key e l'app ID corrispondono all'app giusta?

*Perché conta:* wrapper diversi si configurano in modo diverso (es. ATT, deep
linking). Serve saperlo per leggere la documentazione giusta.

### 1b. ATT su iOS (il popup "consenti tracciamento")
Su iOS, per leggere l'ID pubblicitario del telefono (IDFA) serve il consenso
esplicito dell'utente tramite il popup ATT di Apple.

Due cose da verificare:
- Il popup ATT è implementato? In che punto del flusso appare?
- L'SDK è configurato per **aspettare la risposta dell'utente** prima di partire
  (opzione `waitForATTUserAuthorization`)? Senza questa opzione, l'SDK parte
  subito e l'IDFA va perso **anche se l'utente poi accetta**.

*Perché conta:* senza IDFA, l'attribuzione su iOS diventa molto più debole.

### 1c. Consenso EEA / DMA — il punto più critico
Dal 2024, per gli utenti europei (e la Francia lo è), Google e Meta **richiedono**
di ricevere i segnali di consenso dell'utente insieme ai dati. Se AppsFlyer non
inoltra questi segnali, l'attribuzione e i postback verso Google/Meta vengono
degradati o bloccati.

Da verificare:
- C'è un CMP (banner di gestione consensi) nell'app?
- Il consenso raccolto viene passato all'SDK di AppsFlyer? In quale modalità
  (standard TCF, oppure manuale con `setConsentData`)?

*Perché conta:* è il punto che può azzerare il valore di tutto il resto del
setup. Le integrazioni che abbiamo collegato in dashboard girano a vuoto se
i consent signals non arrivano.

### 1d. SKAdNetwork (attribuzione "alternativa" di Apple)
Su iOS esiste un secondo binario di attribuzione, gestito direttamente da Apple
(SKAdNetwork), che funziona anche senza consenso. Apple manda i suoi report
("postback") e AppsFlyer può riceverne una copia — ma solo se nell'app c'è una
riga di configurazione:

```
NSAdvertisingAttributionReportEndpoint = https://appsflyer-skadnetwork.com
```

(nel file Info.plist dell'app iOS)

*Perché conta:* è una riga sola. Senza, AppsFlyer è cieco su tutta la parte
SKAdNetwork e su iOS vedremmo molti meno install attribuiti di quelli reali.

### 1e. Doppi binari di eventi
Nell'app ci sono anche Firebase Analytics o il Facebook SDK? Mandano già eventi
**direttamente** a Google/Meta?

*Perché conta:* se un evento arriva ai network sia da AppsFlyer sia da un SDK
nativo, viene contato due volte. Va scelta una fonte unica per network.

---

## Pallino 2 — Il match degli ID (af_id ↔ ppn_id)

Questo è l'anello che collega l'installazione anonima al nostro utente CRM.

**Stato:** il dev ha già confermato che `setCustomerUserId(userId)` viene
chiamato al login e alla creazione account. Ottimo — restano due conferme:

### 2a. A ogni login, non solo il primo
Se un utente disinstalla e reinstalla l'app, viene generato un **nuovo af_id**.
Il collegamento con il ppn_id va rifatto. Quindi la chiamata deve scattare a
ogni login (anche quando la sessione viene ripristinata automaticamente), non
solo alla prima registrazione.

### 2b. Verifica con i numeri, non con le parole
Il modo per chiudere davvero questo punto: esportare i raw data da AppsFlyer
(Installs + In-App Events) e guardare **che percentuale di righe ha il campo
`customer_user_id` popolato**. Se la percentuale è bassa, c'è un problema di
timing o di piattaforma.

Nota: è normale che l'install stesso non abbia il ppn_id (al primo avvio l'utente
è ancora anonimo) — il collegamento arriva dopo, al login. Non è un bug.
È anche normale avere una quota di install che non fanno mai login: quelli
restano anonimi per sempre. Va solo misurata, perché è funnel perso tra install
e signup.

---

## Pallino 3 — Eventi e conversioni

I network non vedono nulla di quello che succede nell'app da soli. Gli eventi
arrivano a Google/Meta **solo** se passano da AppsFlyer (che poi li rimanda).
Due strade per farli entrare in AppsFlyer:

- **Via SDK** (`logEvent` dentro l'app) → per gli eventi che succedono
  nell'interfaccia: registrazione, simulazione completata, inizio funnel...
- **Via S2S** (il nostro backend chiama l'API di AppsFlyer) → per le conversioni
  "vere" che vivono nel CRM: lead qualificato, contratto firmato. Funziona anche
  se l'app è chiusa o disinstallata, e arriva anche giorni dopo.

Regola ferrea: **ogni evento viaggia su UN solo canale** (SDK oppure S2S, mai
entrambi), altrimenti doppio conteggio.

### 3a. Lista eventi condivisa
Serve una lista definitiva: quali eventi vengono tracciati, con che nome, su
che canale (SDK o S2S). Senza questa lista non posso configurare i postback
verso i network (vedi "lavoro mio" sotto).

### 3b. Il backend salva l'af_id?
Per mandare eventi S2S, ogni chiamata deve includere l'af_id dell'utente.
Quindi il backend deve **ricevere e salvare l'af_id** (tipicamente al login,
insieme al ppn_id). Se oggi non lo salva, l'S2S è impossibile: è un prerequisito.

### 3c. Chi implementa l'S2S e quando
Le conversioni CRM → API AppsFlyer: chi lo sviluppa lato backend? Dettaglio
tecnico da passare: ogni evento deve avere il timestamp reale dell'evento
(`eventTime`), non l'ora di invio.

---

## Cosa invece è lavoro mio (non di Prodotto)

- **Mappatura postback** in dashboard AppsFlyer: per ognuna delle 3 integrazioni
  (Meta, Google Ads, Apple Ads), scegliere quali eventi rimandare al network e
  con quale nome (es. `af_complete_registration` → `CompleteRegistration` di
  Meta). Dipende dalla lista eventi del punto 3a.
- **Campagne di test pre-live**: il giro completo da verificare è
  click → install attribuito al canale giusto → evento SDK visibile in AppsFlyer
  → evento S2S visibile in AppsFlyer → evento arrivato in piattaforma
  (Events Manager di Meta / conversioni di Google Ads).
  A Prodotto chiedo solo: una build di test e un test device registrato in
  AppsFlyer.

---

## Ordine consigliato nel meeting

1. **Consenso EEA/DMA** (1c) — bloccante strutturale, può invalidare tutto.
2. **Backend salva af_id** (3b) — prerequisito per l'S2S.
3. **Lista eventi** (3a) — sblocca il mio lavoro sui postback.
4. Tutto il resto (ATT, SKAN, doppi SDK, verifiche match ID) — config e conferme.

---

## Domande da cui prendere spunto

### SDK e configurazione (Pallino 1)
1. Che versione dell'SDK AppsFlyer usiamo, ed è integrata nativa o tramite
   wrapper (Flutter/React Native)?
2. Su iOS: il popup ATT è implementato? In che punto del flusso utente appare?
3. L'init dell'SDK usa `waitForATTUserAuthorization` per aspettare la risposta
   dell'utente al popup?
4. Abbiamo un CMP nell'app? Il consenso raccolto viene inoltrato all'SDK di
   AppsFlyer (TCF o `setConsentData`)?
5. Nel file Info.plist c'è `NSAdvertisingAttributionReportEndpoint` puntato a
   `appsflyer-skadnetwork.com`?
6. Nell'app ci sono Firebase Analytics o Facebook SDK che mandano già eventi
   direttamente a Google/Meta? Se sì, quali eventi?

### Match ID (Pallino 2)
7. `setCustomerUserId` scatta a ogni login, incluso il ripristino automatico
   di sessione dopo un reinstall?
8. Possiamo fare insieme un export dei raw data per verificare la % di eventi
   con `customer_user_id` popolato?

### Eventi (Pallino 3)
9. Quali eventi sono già instrumentati nell'app oggi, e con che nomi?
10. Il backend riceve e salva l'af_id dell'utente al login? Se no, quanto costa
    aggiungerlo?
11. Chi può sviluppare la chiamata S2S per le conversioni CRM, e in che tempi?
12. Possiamo concordare la regola "un evento = un canale" (SDK o S2S, mai
    entrambi) e scriverla nella lista eventi?

### Test pre-live
13. Potete darmi una build di test e un device da registrare come test device
    in AppsFlyer per fare il giro completo click → install → evento → postback?
