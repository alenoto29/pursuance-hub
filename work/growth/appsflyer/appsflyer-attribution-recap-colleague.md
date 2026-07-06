**Recap: mappatura del tracking AppsFlyer**

**Da condividere con chi prosegue il lavoro**

Questo documento riassume la conversazione avuta per capire come funziona il tracking di AppsFlyer, con l'obiettivo finale di mappare, canale per canale e OS per OS, come un'installazione viene attribuita e come viene poi collegata al nostro Customer User ID (ppn\_id) interno. Chi prosegue questo lavoro può ripartire da qui senza dover rifare le stesse domande.

## **Obiettivo di partenza**

Il punto di partenza era capire il processo di tracking di AppsFlyer descritto in un one-pager interno, in particolare: come l'ID dell'utente che clicca su un ad si aggancia all'AppsFlyer ID, e come questo si mappa sul Customer User ID nel nostro CRM. Da lì l'analisi si è allargata a coprire nel dettaglio Google Ads su Android e iOS, e infine a confrontare tutti gli altri canali di acquisizione (Meta Ads, Apple Ads, organico, SEO/owned, QR code offline).

## **Concetti di base coperti**

* AppsFlyer ID (af\_id): generato dall'SDK a ogni nuova installazione, identifica l'installazione su quel device, esiste indipendentemente dall'esito dell'attribuzione.

* Customer User ID (ppn\_id): il nostro ID interno. Si aggancia all'af\_id tramite la chiamata SDK setCustomerUserId(), fatta tipicamente al login — non all'install, perché a quel punto l'utente è ancora anonimo.

* MMP (Mobile Measurement Partner): società indipendenti (AppsFlyer, Adjust, Branch...) certificate dai grandi network pubblicitari per misurare l'attribuzione in modo neutrale. Questa certificazione è ciò che dà accesso al canale Link ID, riservato e non equivalente a una API pubblica.

* SRN (Self-Reporting Network): i grandi network (Google, Meta, TikTok...) che si auto-attribuiscono le conversioni usando il proprio log dei click, invece di passare per i classici attribution link di AppsFlyer.

## **Google Ads x Android — il modello di riferimento**

Questo è il primo flusso mappato per intero, ed è stato usato come modello di riferimento per tutti gli altri canali. In sintesi, passo per passo:

* 1\) Click: l'utente clicca un ad Google dentro un'app publisher (Google Search, YouTube, o un'app terza nel network Display). L'app publisher legge il GAID in locale (Play Services, nessun consenso richiesto) e lo manda a Google insieme al click. Google genera il gclid e salva insieme, nel proprio log interno, gclid \+ GAID \+ dati di campagna.

* 2\) Redirect: Google Ads reindirizza l'utente al Play Store, aggiungendo all'URL un referrer criptato che contiene il gclid.

* 3\) Il Play Store salva quel referrer in locale, senza elaborarlo.

* 4\) Install e primo avvio: l'SDK AppsFlyer legge in locale sia il GAID (Play Services) sia il referrer (Install Referrer API) — nessuna chiamata di rete richiesta per queste due letture. Genera l'af\_id e manda tutto ai server di AppsFlyer.

* 5\) Attribuzione: è il server di AppsFlyer, non l'SDK, a interrogare Google tramite l'integrazione Link ID, mandando il GAID (segnale primario) o il gclid (fallback, solo se manca il GAID). Google confronta col proprio log e risponde con un claim (campagna, ad group, keyword) o nessun claim.

* 6\) Login: si chiama setCustomerUserId(ppn\_id), che manda ad AppsFlyer la coppia af\_id/ppn\_id — identico su ogni piattaforma.

* 7\) Dal nostro backend possiamo mandare eventi via S2S Events API, con af\_id e qualsiasi altro dato — identico su ogni piattaforma.

* 8\) Postback: AppsFlyer rimanda a Google Ads gli eventi selezionati, sempre via Link ID (non l'API pubblica di Google Ads, che è riservata alle conversioni web/PC/console). Match su GAID, poi gclid, altrimenti l'evento non arriva.

* 9\) Se l'installazione non viene da Google Ads: la valutazione avviene in parallelo su tutte le fonti connesse, non in sequenza. Se nessuno rivendica il click, l'installazione diventa Organic. Tutto ciò che sta a valle (af\_id, mapping ppn\_id, S2S) funziona comunque, indipendentemente dalla fonte di attribuzione.

*Correzioni importanti emerse durante la sessione, da non perdere: il device ID (GAID/IDFA) è sempre il segnale primario, il gclid è solo un fallback (il contrario di quanto si potrebbe pensare); l'SDK non parla mai direttamente con Google, solo con i server di AppsFlyer; il gclid viene generato a ogni click a prescindere da come verrà poi usato.*

## **Google Ads x iOS — le differenze principali**

Su iOS cambia molto rispetto ad Android, e le differenze non sono di dettaglio:

* Non esiste alcun meccanismo di referrer: l'App Store non ha un equivalente dell'Install Referrer API. Nulla viaggia attraverso il flusso di installazione.

* Il device ID (IDFA) richiede il consenso esplicito dell'utente tramite il framework ATT di Apple (App Tracking Transparency), concesso app per app, non a livello di sistema. L'IDFA viene fornito da Apple (framework AdSupport), non da Google — Google è solo un destinatario del dato.

* Serve un doppio consenso ATT per un match deterministico: sia nell'app publisher che mostra l'ad, sia nella nostra app una volta installata. Se manca anche uno dei due, non si può fare il match diretto sul device ID.

* Quando manca l'IDFA, entra in gioco l'ODM/ICM di Google (On-Device / Integrated Conversion Measurement): usando il Firebase SDK o l'SDK standalone Google ODM, un modello statistico gira direttamente sul telefono dell'utente e produce un claim probabilistico (solo campagna e campaign ID, niente ad group), che AppsFlyer valida con un proprio modello indipendente prima di accettarlo.

* In parallelo esiste SKAdNetwork (SKAN): un framework nativo Apple, completamente separato dal canale Link ID. È Apple stessa a decidere l'attribuzione e a mandare il postback direttamente a Google Ads, con 24-72h di ritardo, senza device ID, in forma aggregata. AppsFlyer non è coinvolto in questo scambio.

* Le installazioni da Apple Search Ads non compaiono nella dashboard SKAdNetwork — un'altra particolarità di reporting non ancora approfondita del tutto.

*Da approfondire ulteriormente: la riconciliazione esatta tra il postback SKAdNetwork (Apple → Google Ads diretto) e cosa AppsFlyer riesce a vedere/riportare per la stessa installazione; e la logica interna esatta del modello di validazione probabilistica di AppsFlyer per i claim ODM/ICM.*

## **Il peso pratico del doppio consenso ATT**

Per capire quanto pesa davvero il vincolo del doppio consenso, abbiamo guardato ai tassi di opt-in ATT: la media globale del settore è circa il 35% (dato Adjust, Q2 2025). La Francia è un mercato storicamente con consenso più alto della media dell'Europa occidentale, con tassi riportati tra il 48% e il 55% circa da quando ATT è stato lanciato (fonti di date diverse, non un singolo dato aggiornatissimo).

Usando il tasso francese più alto, e assumendo (semplificando) indipendenza tra le due decisioni di consenso, solo circa un'installazione su quattro (50% x 50% ≈ 25%) avrebbe l'utente che ha accettato il tracciamento in entrambe le app necessarie per un match deterministico. Nella realtà la quota è probabilmente un po' più alta, perché chi accetta una volta tende ad accettare anche altrove — ma resta comunque una minoranza, ed è il motivo per cui Google e AppsFlyer si appoggiano pesantemente a ODM/ICM e SKAdNetwork su iOS.

## **Confronto con gli altri canali**

**Meta Ads — simile a Google Ads, da verificare nei dettagli**

Stessa struttura di fondo: è anch'essa una SRN, con un proprio meccanismo di referrer su Android e SKAdNetwork su iOS, stesso schema device-ID-primario/gclid-fallback. Da verificare: il nome del proprio click ID equivalente al gclid, il framework AEM (Aggregated Event Measurement) come controparte di ODM/ICM, l'uso dell'SDK Facebook invece di Firebase per il deep linking.

**Apple Ads (Apple Search Ads) — strutturalmente diverso**

Qui cambia l'architettura: Apple è sia piattaforma che network, quindi l'attribuzione passa per un framework proprietario di prima parte (AdServices) invece del classico schema referrer/device-ID/Link-ID. Le installazioni non compaiono nella dashboard SKAdNetwork. Richiede una ricerca dedicata, non è riutilizzabile lo schema Google/Meta.

**Play Store Ads — verificato, nessun gap**

Confermato che non è un prodotto separato: è semplicemente uno dei placement/network delle stesse App Campaign di Google Ads già mappate (insieme a Search, YouTube, Display, Discover). Stesso meccanismo end-to-end.

**Organic Play Store / App Store — nessun lavoro aggiuntivo**

Caso limite di quanto già scritto per Google Ads: nessun click avviene fuori dallo store, quindi non c'è nulla da catturare. La piattaforma (iOS/Android) è comunque sempre nota, perché è un metadato base dell'SDK, indipendente dall'attribuzione.

**Organic SEO / canali owned (sito, email, SMS, referral) — da approfondire**

Senza strumentazione (OneLink Smart Banner sul sito), questo traffico è indistinguibile dall'organico puro da store — finiscono nello stesso bucket 'Organic', perché AppsFlyer non ha modo di sapere se l'utente è arrivato da una ricerca web o ha cercato direttamente nello store. Con OneLink Smart Banner installati, è AppsFlyer stesso a loggare il click (nessuna SRN, nessuno scambio Link ID con terzi): referrer deterministico su Android, match probabilistico su iOS fatto dal modello proprio di AppsFlyer (non da ODM/ICM di Google). Da approfondire la meccanica esatta di questo probabilistic matching.

**QR code offline — stessa famiglia della SEO/owned**

Se il QR code incapsula un OneLink, il meccanismo è identico al caso SEO/owned sopra. Probabilmente riusabile in blocco una volta scritta bene quella sezione. Da verificare eventuali differenze tecniche specifiche dello scan via fotocamera.

## **Cosa esiste già come file**

* appsflyer-attribution-by-channel.docx — il documento principale, con Google Ads come sezione di riferimento (step 1-9, con sottosezioni Android/Apple) e tutti gli altri canali come sezioni di confronto, con etichetta \[NEEDS FURTHER RESEARCH\] dove il tema non è ancora verificato a fondo.

* diagram\_android.png / diagram\_ios.png (con i relativi .svg sorgente) — gli schemi a blocchi con la stessa numerazione di fase usata nel documento.

* appsflyer-attribution-research-notes.md — note tecniche dettagliate per continuare la ricerca, con la lista esplicita dei gap aperti e le fonti raccolte finora.

## **Prossimi passi suggeriti**

* Meta Ads: verificare nome del click ID, dettagli AEM, requisiti SDK Facebook per deep linking.

* Apple Search Ads: ricerca da zero sul framework AdServices e sul flusso di attribution token.

* OneLink / canali owned: approfondire la meccanica del matching probabilistico di AppsFlyer per il traffico web-to-app su iOS.

* QR code: verificare se ci sono differenze tecniche reali rispetto a un OneLink cliccato da browser.

* SKAdNetwork ↔ Google Ads: capire la riconciliazione esatta tra il postback diretto di Apple e la visibilità che ne ha AppsFlyer.

* Se serve un dato più solido sul tasso di opt-in ATT in Francia per il 2025/2026, vale la pena cercare una fonte singola più aggiornata di quelle usate finora.