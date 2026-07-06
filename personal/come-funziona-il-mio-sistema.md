# Come funziona il mio sistema — spiegato semplice

> Questo documento spiega come ho organizzato il mio lavoro con l'intelligenza artificiale.
> Non serve sapere programmare per capirlo. Se sai usare un computer e hai mai scritto un documento Word, sei dentro.

---

## L'idea in 30 secondi

Ho costruito un **sistema in cui l'AI non improvvisa — esegue istruzioni precise che ho scritto io**.

Immagina di avere un assistente molto intelligente ma che non conosce il tuo lavoro. Se ogni mattina gli spieghi tutto da capo, perdi tempo. Se invece gli dai un manuale con tutte le procedure, lui le esegue perfettamente ogni volta.

Il mio sistema è quel manuale. Solo che non è un manuale unico — sono **42 manuali specializzati**, uno per ogni tipo di task che faccio.

---

## I 4 pezzi del sistema

### 1. Le Skill — le ricette

Una **skill** è come una ricetta di cucina. Non una ricetta vaga ("fai una torta buona"), ma una ricetta professionale:

- **Cosa devi ottenere** (Intent)
- **Gli errori tipici da evitare** (Gotchas — tipo "non confondere zucchero e sale")
- **Le regole da seguire mentre lavori** (Runtime Rules — massimo 8, chiare)
- **Come verificare che il risultato sia buono** (QA Gates)
- **Un esempio per provare se la ricetta funziona** (Test Prompt)

Ogni ricetta è un file di testo (Markdown) — niente di complicato. L'AI lo legge e sa esattamente cosa fare.

**Esempio concreto**: ho una skill che genera articoli per l'outreach. Le dico "genera un articolo da questo link" e lei:
- Legge la fonte
- Scrive un articolo di massimo 500 parole
- Inserisce 5 link interni dal nostro pool
- Lo confeziona in un documento Word pronto per l'invio
- Verifica di non aver inventato dati

Non devo rispiegarle nulla ogni volta. La ricetta è già scritta.

**Ne ho 42**, che coprono tutto: analisi SEO, creazione pagine web, confronto prezzi energia, gestione contatti giornalisti, briefing mattutini, e altro.

```
Esempio di struttura di una skill:

📄 SKILL.md
├── Intent: "Genera un report di confronto prezzi ARERA"
├── Gotchas: "Attenzione: prezzo 0 = dato mancante, NON offerta gratuita"
├── Runtime Rules: "Usa solo dati dal file ARERA, mai inventare"
├── Test Prompt: "Prova con questi 8 file e verifica che..."
├── Workflow: Step 1 → Step 2 → Step 3
├── Output: "Un report Markdown con tabelle e classifiche"
└── QA Gates: "Tutte le 8 classifiche presenti? Nessun prezzo inventato?"
```

### 2. I Tool — gli utensili

Se le skill sono le ricette, i **tool** sono gli utensili da cucina: il frullatore, il forno, la bilancia.

Sono piccoli programmi Python che fanno operazioni concrete e ripetibili:
- Estrarre dati da un file XML dell'ARERA (il regolatore dell'energia)
- Unire due fogli Excel di keyword
- Generare un file strutturato per Google (JSON-LD)
- Costruire un report con grafici

Il punto chiave: **i tool non pensano, eseguono**. La "pensata" la fa la skill. Il tool fa il lavoro meccanico.

### 3. Le Pipeline — la catena di montaggio

Quando un lavoro richiede più passaggi, li organizzo in una **pipeline**: una catena di montaggio dove ogni step produce qualcosa che serve allo step successivo.

**Esempio reale — la pipeline "scheda offerta"** (una pagina web per un'offerta energia):

```
Step 0: Prepara i dati grezzi
    ↓
Step 1: Estrai i prezzi ufficiali ARERA
    ↓
Step 2: Analizza cosa fanno i competitor
    ↓
Step 3: Unisci tutte le keyword (Google + Ahrefs)
    ↓
Step 4: Analizza la struttura del contenuto
    ↓
Step 5: Genera i dati strutturati per Google
    ↓
Step 6: Costruisci il foglio Excel con la ricerca keyword
    ↓
Step 7: Scrivi il brief di contenuto (cosa scrivere e dove)
    ↓
Step 8: Genera il report tecnico con previsioni
    ↓
Step 9: CONTROLLO QUALITÀ — punteggio minimo 90/100
```

Se lo step 9 non dà almeno 90 punti su 100, **il lavoro non viene consegnato**. Punto.

Tra uno step e l'altro, i risultati vengono salvati in una cartella temporanea. Se qualcosa si rompe allo step 5, non devo rifare tutto da capo — riparto dallo step 5.

### 4. I Gate — il controllo qualità

Il **gate** è il momento in cui qualcuno (io o l'AI stessa) verifica che il lavoro sia fatto bene prima di andare avanti.

Ci sono 3 tipi di gate:

| Tipo | Chi controlla | Quando |
|------|---------------|--------|
| **Reflection Gate** | L'AI si auto-valuta | Fine della pipeline (punteggio 0-100) |
| **Human Gate** | Io approvo manualmente | Prima di pubblicare o inviare |
| **Contract Check** | Script automatico | Prima di iniziare (verifica che i dati di partenza siano OK) |

**Analogia**: è come un ristorante dove il piatto passa dal cuoco (AI), poi dal capo cuoco (Reflection Gate), e infine dal cameriere che controlla la presentazione prima di portarlo al tavolo (Human Gate).

---

## Come si collegano i pezzi

```
                    ┌─────────────────────────────────┐
                    │         PURSUANCE-HUB            │
                    │    (il mio hub centralizzato)     │
                    └───────┬─────────┬───────────────┘
                            │         │
              ┌─────────────┘         └──────────────┐
              ▼                                      ▼
     ┌─────────────┐                        ┌──────────────┐
     │    work/seo/     │                        │  personal/   │
     │  (lavoro)   │                        │(skill + AI)  │
     └──┬──┬──┬──┬─┘                        └──────┬───────┘
        │  │  │  │                                 │
        │  │  │  │                        ┌────────┼────────┐
        ▼  ▼  ▼  ▼                        ▼        ▼        ▼
    Progetti diversi              morning-coffee secretary skill-builder
    ognuno con le sue             (briefing)   (tracker)  (crea nuove
    skill e tool                                           skill)
```

Ogni progetto di lavoro ha:
- Un **CLAUDE.md** (il manuale del progetto — regole, struttura, cosa non fare)
- Le sue **skill** (le ricette specifiche per quel progetto)
- I suoi **tool** (gli script necessari)
- I suoi **dati** (file input, output, temporanei)

Tutto sta in un unico repository su GitHub, accessibile da entrambi i miei laptop.

---

## Le 3 cose che fanno la differenza

### A. Le Gotchas — imparare dagli errori, una volta sola

Ogni volta che qualcosa va storto, l'errore viene documentato nella skill come **Gotcha** (letteralmente: "ti ho beccato").

**Esempio reale**: una volta l'AI ha messo un'offerta con prezzo 0€ come "la più economica". In realtà, prezzo 0 nel database ARERA significa "dato mancante", non "gratis". Ora nella skill c'è scritto:

> *Gotcha: Valori zero nelle fisse — alcune offerte fisse hanno prezzo 0. È un valore fittizio/placeholder, NON un'offerta gratuita. Flaggare sempre e mettere in fondo alla classifica.*

Quell'errore non succederà mai più. **Su nessuna delle 42 skill**. Ogni errore fa crescere il sistema.

E da poco, ogni Gotcha diventa anche un **test di regressione**: un caso specifico che viene ri-testato per assicurarsi che il bug non torni.

### B. Lo Stress Test — rompere le cose prima che si rompano da sole

Ispirato da **antirez** (il creatore di Redis, uno dei software più usati al mondo), ho aggiunto a ogni skill dei **test con input estremi**:

- Cosa succede se il file di dati è vuoto?
- Cosa succede se l'encoding è sbagliato?
- Cosa succede se il sito competitor restituisce un errore 403?
- Cosa succede se ci sono 500 offerte da confrontare invece di 50?

Non testo solo "funziona quando va tutto bene?". Testo "**funziona quando va tutto storto?**"

### C. I Contract Check — verificare le materie prime

Prima di far partire una pipeline, uno script automatico verifica che i dati di partenza siano integri.

**Esempio**: prima di generare articoli per l'outreach, lo script controlla:
- Il pool di link interni ha almeno 50 link? ✅ (ne ha 633)
- Il database giornalisti ha abbastanza record? ✅ (838 giornalisti)
- Il registro pagine ha duplicati che rischiano cannibalizzazione? ⚠️ (41 heading duplicati — da controllare)

Se un dato di partenza è corrotto, meglio scoprirlo subito che a metà del lavoro.

---

## I miei "assistenti" speciali

### Morning Coffee — il briefing del mattino

Ogni mattina, un'unica skill mi prepara un briefing personalizzato su 7 aree:

1. **Cosa ho fatto ieri** — basato sui commit Git reali
2. **Novità SEO** — aggiornamenti rilevanti per il mercato energia italiano
3. **Novità AI** — scoperte recenti in intelligenza artificiale
4. **AI & Filosofia** — riflessioni su dove sta andando l'AI
5. **AI & Neuroscienze** — connessioni tra cervello umano e AI
6. **Architettura & Workflow** — pattern e idee per migliorare il sistema
7. **Priorità del giorno** — cosa fare oggi, in ordine

Funziona così: 5 sotto-skill cercano informazioni in parallelo su internet, poi si uniscono in un unico report. Ricevo tutto in circa 14 minuti.

### Secretary — il segretario silenzioso

Questa skill osserva cosa faccio senza che io debba fare nulla:

- **A inizio sessione**: mi dice su cosa ho lavorato di recente, cosa ho trascurato, e quali decisioni sono in sospeso
- **A fine sessione**: logga automaticamente cosa ho fatto (leggendo i commit Git) e estrae le decisioni prese
- **Una volta a settimana**: mi mostra come ho distribuito il tempo tra i progetti e se sto trascurando qualcosa

Non devo compilare nessun timesheet o log. Il sistema osserva e mi dice le cose importanti.

### Telegram — il telecomando

Posso interagire con tutto il sistema dal telefono, via Telegram. Mando un messaggio al bot e l'AI risponde operando sul repository. Posso chiedere un briefing, lanciare una skill, o controllare lo stato di un progetto — tutto dal cellulare.

---

## I numeri

| Cosa | Quanti |
|------|--------|
| Skill (ricette) | 42 |
| Progetti attivi | 21 |
| Tool Python | 10 in pipeline + 38 totali |
| Script di controllo qualità | 4 (3 contract check + 1 reflection gate) |
| Giornalisti nel database outreach | 838 (3 mercati: IT, ES, FR) |
| Link interni nel pool | 633 |
| Dashboard interattive | 2 |
| Manuali di progetto (CLAUDE.md) | 17 |

---

## Perché funziona

Il sistema funziona perché segue 3 principi:

**1. L'AI non improvvisa — esegue specifiche.**
Non chiedo "fammi un articolo SEO". Chiedo "esegui la skill off-page-article con questo URL", e la skill ha già scritto dentro tutti i vincoli: massimo 500 parole, 5 link interni, niente dati inventati, formato DOCX esatto.

**2. Ogni errore migliora il sistema.**
Un errore non è un problema — è una Gotcha che viene aggiunta alla skill. La prossima volta non succederà. E ora diventa anche un test automatico.

**3. La qualità è automatica, non opzionale.**
I gate non si possono saltare. Se il punteggio è sotto 90/100, non si consegna. Se i dati di partenza non superano il contract check, non si parte. La qualità è strutturale, non dipende dalla mia attenzione del momento.

---

## L'analogia finale

Immagina una **cucina di ristorante** molto ben organizzata:

- Le **skill** sono il libro di ricette dello chef — dettagliatissime, con tutti gli errori passati annotati
- I **tool** sono gli utensili — il forno, il frullatore, la bilancia
- Le **pipeline** sono la catena di preparazione — dal lavaggio degli ingredienti al piatto finito
- I **gate** sono i controlli qualità — il capo cuoco che assaggia prima di servire
- I **contract check** sono il controllo delle materie prime — verifica che il pesce sia fresco prima di cucinare
- Il **morning coffee** è la riunione del mattino — cosa c'è da fare oggi, cosa è successo ieri
- Il **secretary** è chi prende appunti durante il servizio — senza che nessuno glielo chieda
- **Telegram** è il citofono della cucina — posso dare ordini anche quando non sono fisicamente lì

E la cosa più importante: **il libro di ricette cresce ogni giorno**. Ogni errore diventa un appunto. Ogni piatto riuscito conferma la ricetta. Il ristorante diventa più bravo col tempo, automaticamente.

---

## FAQ — domande che mi fanno spesso

**"Ma quindi l'AI fa tutto da sola?"**
No. L'AI esegue le specifiche che ho scritto io. È come un cuoco bravissimo che segue la mia ricetta. Senza la ricetta, farebbe piatti diversi ogni volta. Con la ricetta, fa sempre il piatto giusto.

**"Quanto tempo ci hai messo a costruire tutto questo?"**
È cresciuto in modo incrementale — circa 6 mesi di lavoro quotidiano. Ma ogni skill che creo mi fa risparmiare tempo su tutte le esecuzioni future. Una skill che richiede 2 ore per essere scritta ma che poi uso 50 volte è un investimento che ripaga 25 volte.

**"Se cambi lavoro, perdi tutto?"**
No. Le skill sono file di testo portabili. Posso copiarle, condividerle, adattarle. Le skill generiche (come il prompt-optimizer o il problem-solver) funzionano in qualsiasi contesto. Quelle specifiche (come la scheda offerta) servono solo per Papernest, ma il pattern è riutilizzabile.

**"Ma non hai paura che l'AI sbagli?"**
Sì, e per questo ho i gate. L'AI sbaglia — ma sbaglia in modi prevedibili. Le Gotchas documentano gli errori tipici, i test stressano i casi limite, e il gate finale verifica il risultato. È un sistema che migliora ogni volta che qualcosa va storto.

**"Serve saper programmare?"**
Per usare le skill, no. Per crearle o modificarle, basta saper scrivere in Markdown (è come scrivere un documento con dei titoli e degli elenchi puntati). Per i tool Python, sì — ma quelli li fa l'AI insieme a me.

**"Come posso iniziare a fare qualcosa di simile?"**
Parti da una cosa sola. Prendi un task che fai spesso, scrivilo come skill (Intent, Regole, Output atteso, Errori comuni), e fallo eseguire all'AI. Quando funziona, aggiungi un'altra skill. In 3 mesi hai un sistema.
