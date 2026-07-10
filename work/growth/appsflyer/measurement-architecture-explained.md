# L'architettura di misurazione, spiegata semplice

> Deep dive sul diagramma a 4 layer di `measurement-architecture.html`, scritto come se dovessi spiegarlo a qualcuno di 15 anni. Alla fine: il recap onesto su quali canali di acquisizione copriamo e quali no.

---

## Il problema che il disegno risolve, in una frase

Vogliamo sapere **da dove arrivano le persone che scaricano la nostra app** (da quale pubblicità, da quale canale), per capire dove vale la pena spendere i soldi. Il problema: nessun sistema al mondo riesce a dirtelo per *tutte* le persone — Apple e le leggi sulla privacy lo impediscono apposta. Quindi invece di un sistema solo, ne costruiamo **quattro impilati**, dove ognuno tappa i buchi di quello sotto.

Pensala così: vuoi sapere come gli studenti arrivano a scuola. Non puoi mettere un GPS addosso a tutti (vietato). Allora combini: guardi chi arriva col pullman (facile, si vede), chiedi a un po' di gente "tu come sei venuto?", e osservi cose tipo "quando piove, i parcheggi bici sono vuoti" per dedurre quanti vengono in bici. Nessun metodo da solo basta. Insieme, ti danno un quadro affidabile.

---

## Layer 0 — I sensori (raccogli tutto quello che si può raccogliere)

**Cosa c'è nel disegno:** quattro scatole in alto — SDK AppsFlyer, OneLink, Survey, Console dei network.

Questo layer è come mettere telecamere e registri a ogni ingresso possibile. Quattro sensori diversi:

1. **SDK AppsFlyer** (la scatola viola a sinistra). Un pezzetto di codice dentro la nostra app. Ogni volta che qualcuno installa e apre l'app, lui se ne accorge e crea una "targhetta" (`af_id`). Funziona **sempre, per il 100% delle installazioni** — anche quando non sappiamo da dove arriva la persona. E quando l'utente fa login, aggancia la targhetta al suo profilo nel nostro sistema (`ppn_id`). Quindi: *quante* installazioni abbiamo lo sappiamo sempre di preciso. Il problema è solo il *da dove*.

2. **OneLink ovunque** (seconda scatola viola). Sono i link speciali di AppsFlyer che mettiamo sui canali *nostri*: il sito, le email, gli SMS, i QR code sui volantini. Se una persona clicca uno di questi link, AppsFlyer registra il click direttamente — non serve chiedere a Google o a Meta. È come mettere il timbro sul biglietto d'ingresso: chi ce l'ha, sappiamo esattamente da dove è passato. Su Android funziona quasi perfetto; su iPhone un po' meno (Apple non collabora, si va "a stima").

3. **Survey "come ci hai conosciuto?"** (la scatola verde — verde perché è una fonte speciale, indipendente da tutto il resto). Una semplice domanda quando l'utente si registra: "Dove hai sentito parlare di noi?". Sembra una banalità, ma è **l'unico sensore che vede i canali invisibili**: il passaparola dell'amico, il podcast, la TV. Nessuna tecnologia al mondo può tracciare "me l'ha detto mio cugino" — ma la domanda diretta sì. E statisticamente vale oro, perché è un campione abbastanza casuale di verità.

4. **Console dei network** (la scatola bianca a destra). Google, Meta ecc. ci dicono già delle cose: quanto abbiamo speso, quanti click ci sono stati, e i loro conteggi delle installazioni. Attenzione però: **i loro numeri sono gonfiati per costruzione** — ognuno tende a dire "quel download è merito mio!" anche quando l'utente ha visto pure altre pubblicità. Li raccogliamo lo stesso, ma sapendo che sono di parte.

**Perché questo layer si chiama "restringi il bucket ignoto":** ogni sensore in più che aggiungi = meno installazioni finiscono nel mucchio "boh, non si sa da dove arriva". Il gioco è rendere quel mucchio il più piccolo possibile, sapendo che non arriverà mai a zero.

---

## Layer 1 — Il registro centrale (una sola fonte di verità)

**Cosa c'è nel disegno:** la grande barra viola che attraversa tutta la pagina — AppsFlyer come MMP unico + data warehouse.

Tutti i dati dei sensori confluiscono in **un unico registro**. Perché uno solo? Immagina una partita dove ogni squadra ha il proprio arbitro: ognuno fischia a favore suo, e alla fine il risultato è 3-2 per entrambe. Assurdo, no? Ecco: Google e Meta sono così — ognuno rivendica gli stessi download. Serve **un arbitro solo** che ascolti tutti e assegni ogni installazione a un solo canale. Questo fa AppsFlyer.

Questo layer fa quattro lavori:

- **Deduplica**: se Google e Meta rivendicano la stessa installazione, decide lui chi ha ragione (in base a chi ha il click più recente e più certo). Risultato: le somme tornano.
- **Postback**: rimanda ai network i segnali di conversione ("questo utente ha poi firmato un contratto"). Perché è importante? Le campagne di Google e Meta sono **automatiche**: imparano dai segnali che ricevono. Segnali migliori = l'algoritmo impara meglio = ogni download ci costa meno. Questo è il pezzo che fa risparmiare soldi direttamente.
- **Collegamento col nostro CRM**: la targhetta `af_id` viene agganciata al `ppn_id` (il profilo cliente). Così non sappiamo solo "quanti download da Google" ma "quanto *valore* (contratti veri) da Google". Per noi, che vendiamo contratti e non download, è la cosa più importante di tutte.
- **Ingest SKAN**: raccoglie anche i report aggregati di Apple (ne parliamo sotto).

Nel disegno la freccia scende dal Layer 0 al Layer 1: tutti i sensori alimentano il registro.

---

## Layer 2 — Il confronto dei testimoni (la dashboard di triangolazione)

**Cosa c'è nel disegno:** la scatola bianca larga con la scritta arancione "mai un numero solo — sempre range + fonte".

Qui sta l'idea più importante di tutto il documento, quindi vacci piano.

Per ogni canale abbiamo ormai **più versioni dello stesso numero**, da testimoni diversi:

- il conteggio **deterministico** di AppsFlyer (certo, ma copre solo una parte — su iPhone una minoranza)
- il conteggio **aggregato SKAN** di Apple (copre gli iPhone, ma è impreciso: arriva in ritardo di 1-3 giorni, senza dettagli, e a volte censurato)
- il conteggio **self-reported** del network (copre tutto, ma è gonfiato)
- la **survey** (copre tutto, anche l'invisibile, ma è un campione piccolo e la gente ricorda male)

È come quattro testimoni di un incidente: uno l'ha visto benissimo ma solo da un lato, uno ha sentito il botto, uno esagera sempre, uno c'era ma ricorda a spanne. Nessuno da solo è affidabile. **Ma se li confronti, la verità sta dove le versioni convergono.**

La dashboard di triangolazione fa esattamente questo, una volta a settimana: mette in fila le quattro versioni per ogni canale e produce **una stima con una forchetta** — tipo "Google Ads: tra 800 e 950 installazioni questa settimana". Mai un numero secco. La regola arancione nel disegno dice proprio questo: un numero senza forchetta e senza fonte è una bugia travestita da precisione.

Il valore pratico: tutta l'azienda guarda **lo stesso numero condiviso**, invece di tre dashboard in disaccordo dove ognuno sceglie quella che gli conviene.

---

## Layer 3 — L'esperimento e il modello (dove si decide il budget)

**Cosa c'è nel disegno:** due scatole affiancate — GeoLift (verde) e MMM bayesiano (viola) — con una freccia dalla prima alla seconda.

Fin qui abbiamo *contato*. Ma contare non basta per una domanda più profonda: **"se spengo questo canale, quanti download perdo davvero?"**. Sembra la stessa domanda, ma non lo è. Esempio: magari Google Ads si prende il merito di 1000 download, ma 400 di quelle persone ci avrebbero scaricato comunque (ci stavano già cercando). I download *veramente causati* dalla pubblicità sono 600, non 1000. Come si scopre? Non contando — **sperimentando**.

**GeoLift (la scatola verde)** = il metodo scientifico applicato al marketing, identico all'esperimento col gruppo di controllo che si studia a scuola:

1. Scegli alcune province francesi e lì **spegni** (o alzi) la pubblicità di un canale per qualche settimana.
2. Il resto d'Francia continua normale: è il gruppo di controllo.
3. Un algoritmo (synthetic control) costruisce una "Francia finta" che dice cosa *sarebbe successo* in quelle province senza il cambiamento.
4. La differenza tra realtà e "Francia finta" = l'effetto **vero** del canale.

Nessun tracking di nessuno. Zero problemi di privacy. Misuri l'effetto direttamente, come in un esperimento di fisica.

**MMM bayesiano (la scatola viola)** = il modello matematico che mette tutto insieme. Guarda mesi di storia — "quando abbiamo speso X su Google e Y su Meta, sono arrivati Z download" — e impara due cose per ogni canale:

- l'**effetto trascinamento** (adstock): una pubblicità vista oggi produce download anche nei giorni dopo
- la **saturazione**: i primi 1000€ su un canale rendono tanto, i successivi sempre meno (come studiare: le prime 2 ore rendono, la decima ora di fila no)

Con queste curve, il modello risponde alla domanda finale: **"come divido il budget del mese prossimo tra i canali per ottenere il massimo?"**

**La freccia verde da GeoLift a MMM** è il dettaglio più fine del disegno: il modello da solo può prendere abbagli (vede correlazioni, non cause). Gli esperimenti servono a *calibrarlo*: ogni GeoLift produce un punto di verità causale che il modello usa come ancora. Esperimento = bussola; modello = mappa. La mappa senza bussola ti porta fuori strada.

---

## L'extra tratteggiato — il classificatore comportamentale

**Cosa c'è nel disegno:** la scatola arancione tratteggiata in fondo.

L'idea: le persone arrivate da canali diversi si comportano diversamente dentro l'app (orari, velocità, cosa toccano per prima). Quindi potresti allenare un modello ML sugli utenti di cui *conosci* il canale, e fargli indovinare la distribuzione dei canali per quelli ignoti.

Perché è tratteggiata: è un'ipotesi in più, non un fatto. Funziona solo con due correzioni statistiche precise (label shift e covariate shift — dettagli nel doc HTML), e anche fatta bene resta una **stima**, mai una verità. Regola: può essere la quarta opinione sulla dashboard, mai le fondamenta. Se il suo numero è in disaccordo con survey + esperimenti, vincono loro.

---

## Le frecce del disegno, riassunte

- **Layer 0 → Layer 1**: i dati grezzi dei sensori entrano nel registro unico.
- **Layer 1 → Layer 2**: il registro alimenta la dashboard che confronta le versioni.
- **Layer 2 → Layer 3**: le stime settimanali diventano i dati storici su cui girano esperimenti e modello.
- **GeoLift → MMM** (verde): gli esperimenti calibrano il modello.
- **Layer 2 ⇢ classificatore** (tratteggiata): opzionale, solo come vista di confronto.

Nota il senso generale: **i dati salgono di qualità man mano che scendono nel disegno**. In alto sono grezzi e in disaccordo; in basso diventano decisioni di budget.

---

## Recap: copriamo tutti i canali di acquisizione?

Risposta corta: **sì, ogni canale è visto da almeno un layer — ma con qualità molto diverse.** Ecco la tabella onesta, canale per canale:

| Canale | Chi lo vede | Qualità | Note |
|---|---|---|---|
| **Google Ads — Android** | AppsFlyer (referrer + GAID) | 🟢 Deterministico quasi totale | Il caso migliore in assoluto. Campagna, ad group, keyword: si sa tutto |
| **Google Ads — iOS** | AppsFlyer (~25% det.) + SKAN | 🟠 Misto | Solo ~1 su 4 tracciabile per bene (doppio consenso ATT). Il resto: conteggi aggregati SKAN, in ritardo. ⚠️ Il fallback ODM di Google è **spento in Europa** — per noi il buco iOS è più largo che altrove |
| **Play Store Ads** | = Google Ads | 🟢 Come Google Android | Non è un canale a parte: è un placement delle stesse campagne |
| **Meta Ads — Android** | AppsFlyer (referrer Meta) | 🟢 Deterministico (da verificare dettagli) | Stessa struttura di Google. Dettagli tecnici ancora da confermare (gap #1 delle research notes) |
| **Meta Ads — iOS** | AppsFlyer (~25%) + SKAN | 🟠 Misto | Stesso discorso di Google iOS |
| **Apple Search Ads** | AppsFlyer via token AdServices | 🟠 Coperto ma da studiare | Apple gioca in casa con un sistema tutto suo. AppsFlyer lo ingerisce, ma la meccanica esatta è il gap #2 — ricerca da fare da zero |
| **Organico store** (uno cerca "papernest" e scarica) | AppsFlyer (bucket Organic) | 🟢 Contato perfettamente | Per definizione non ha un "canale da attribuire": nessun click è mai avvenuto. Non è un buco, è la categoria residuale |
| **SEO / sito / email / SMS — con OneLink** | AppsFlyer diretto | 🟢 Android / 🟠 iOS | Android deterministico; iOS a stima (modello probabilistico di AppsFlyer). **Richiede la Fase 1**: senza OneLink installati, tutto questo traffico oggi finisce nel mucchio Organic |
| **QR code offline** | AppsFlyer (OneLink nel QR) | 🟢 Android / 🟠 iOS | Identico alla riga sopra, il QR è solo un OneLink stampato |
| **Passaparola, TV, radio, podcast, stampa** | Solo survey (+ MMM se c'è spend variabile) | 🔴 Solo stima | Nessuna tecnologia può tracciarli: non esiste un click. La survey è l'unico sensore; se un giorno spendiamo in TV/radio, il MMM può stimarne l'effetto dalle variazioni |

### Lettura della tabella in tre punti

1. **Android è il mondo facile.** La maggioranza del mercato francese è Android → la maggioranza delle nostre install è tracciabile in modo deterministico. La palla di vetro serve soprattutto per iOS.
2. **iOS è il buco strutturale, e in Europa di più.** ~25% deterministico, il resto aggregato SKAN, e ODM (la rete di sicurezza di Google) da noi è spenta per legge. Per questo la dashboard di triangolazione (Layer 2) non è un lusso: è l'unico modo di dare un numero onesto su iOS.
3. **I due buchi su cui possiamo agire subito** sono in Fase 1 della roadmap: (a) i canali owned senza OneLink — oggi il traffico dal nostro sito è invisibile, si confonde con l'organico, e la soluzione costa quasi zero; (b) i canali senza click — passaparola in primis — che si catturano solo con la survey. Tutto il resto (iOS, SKAN) è un limite di piattaforma: non si ripara, si gestisce con i layer 2-3.

---

## Riassunto in cinque righe

1. Nessun sistema traccia tutti: si costruiscono **4 layer che si tappano i buchi a vicenda**.
2. Layer 0-1 (sensori + AppsFlyer): conta tutto il contabile, deduplica, collega download → cliente → valore.
3. Layer 2 (triangolazione): confronta i testimoni, produce **un numero condiviso con la forchetta**, mai numeri secchi.
4. Layer 3 (esperimenti + modello): scopre l'effetto *causale* dei canali e decide **come dividere il budget**.
5. Copertura canali: tutti visti da almeno un layer — Android quasi perfetto, iOS a stima gestita, owned da strumentare subito (Fase 1), passaparola solo via survey.
