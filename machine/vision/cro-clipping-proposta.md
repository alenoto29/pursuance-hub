# CRO + Clipping · proposta finale

Data: 2026-10-16 · Autore: Claude (Claude Code), su richiesta di Alessandro
Stato: **CHIUSA · versione finale per Astra.** Nessun file del repo modificato, nessun servizio toccato, nessuna inferenza eseguita. Non è una change OpenSpec e non sostituisce il piano esistente.

Integra la revisione critica di un'altra chat (2026-10-16), marcata **[R]**, e le decisioni di Alessandro, marcate **[A]**.

Legenda: **[L]** letto nel repo da Claude · **[D]** dedotto · **[P]** proposto · **[A]** decisione di Alessandro · **[R]** correzione dalla revisione

CRO = **Chief Research Officer** (non Chief Revenue Officer).

## Decisioni in sintesi

1. **Prima il motore, poi la campagna.** La macchina degli appunti (IO → Studio ↔ harness con modello locale ↔ DB → tool editing, più la direzione) si costruisce prima. Una campagna di clipping reale è il collaudo finale (§14).
2. **Obiettivo della prima fase:** ciclo chiuso + monetizzazione; ricavo effettivo separato da quello stimato (§12).
3. **Primo caso reale:** una campagna di clipping attiva, perché include il permesso del creator. Le regole su copyright, piattaforme e account vanno lette per ogni campagna (§13).
4. **Ruoli:** Studio si riorganizza sotto la direzione (CMO, CPO, CTO, CCO, CRO). Tutti lavorano a tutto; ogni contributo dichiara il ruolo. **IO** = Alessandro, unico punto d'ingresso, sopra la direzione (§13–§14).
5. **CRO `research-brief`:** modulo a file, può partire in parallelo, non tocca Studio (§5–§10).
6. **Sorgenti video per i canali propri:** ancora da decidere.

---

## 0. Criterio di successo

Il brief del CRO deve rendere più chiaro:
1. **cosa produrre adesso;**
2. **perché provarlo;**
3. **quale risultato cambierebbe la decisione successiva.**

Se aggiunge documentazione senza aiutare queste tre cose, va semplificato. **[R]**

## 1. Visione in breve

Alessandro vuole una "macchina" che porti avanti progetti al posto suo, per liberare tempo per la vita e le persone. Lui dà la direzione e prende le decisioni importanti. Una direzione AI con ruoli riconoscibili trasforma quella direzione in proposte verificabili. Squadre specialistiche eseguono con strumenti delimitati. Tutto lascia traccia.

Ciclo: obiettivo → ricerca → proposta → decisione (entro delega o di Alessandro) → esecuzione → verifica → memoria.

Clipping è il primo progetto concreto. Fonte originale: appunti a mano (`~/Downloads/IMG_4746.HEIC`).

## 2. Stato attuale (letto il 2026-10-16)

| Strato | Esiste | Manca |
|---|---|---|
| **Studio** | **[L]** `personal/tools/agent-workspace/`: Flask + SQLite, accesso iPhone privato. Change `plan-personal-agent-workspace` 50/57, prossimo 8.1. DM, gruppi, consiglio a 3 round, segretaria, memoria, Inbox, un incarico reale (export Markdown). Runtime Codex CLI senza tool. | Uso operativo regolare (fase 8). |
| **Direzione AI** | **[L]** Nessun CMO/CPO/CTO/CCO/CRO. Gli 8 colleghi sono un team prodotto (Product/Ponytail, UX, Tech, Frontend, Backend, QA, Delivery, Segretaria). | Ruoli di direzione. |
| **Clipping** | **[L]** `personal/tools/clipping-harness/`: harness 18/18, ops desk 13/15, CRM board 0/10. Worker e dashboard attivi come LaunchAgent. Selector Ollama `qwen3:8b`. | **[L]** 1 review, 0 metriche, 0 pubblicazioni. |
| **Ponte Studio ↔ Clipping** | Nessuno. | Tutto. |

## 3. Risposte di Alessandro e loro effetto

1. **[A]** Love & Justice non verrà pubblicata; pubblicherà su **Instagram e YouTube**.
2. **[A]** Il CRO deve essere idealmente un **collega di Studio che gestisce anche la pipeline clipping**.
3. **[A]** Sì alle fonti esterne in futuro, gratuite e utili; quali, da decidere.

Effetti:
- **[R]** Il collo di bottiglia oggi è **prima** della ricerca: manca il ciclo contenuto → pubblicazione → raccolta esiti → decisione. Il CRO non deve aggiungere un passaggio che blocca la pubblicazione. Il brief è opzionale per pubblicare.
- **[R]** Pubblicare sui propri canali **non fissa l'obiettivo**. Pubblico, contatti, monetizzazione o "verificare che la macchina funzioni" portano a metriche diverse. Finché Alessandro non sceglie, l'obiettivo della prima fase è **completare e misurare il ciclo operativo**.
- **[R]** Love & Justice resta materiale di verifica interna, non il caso che dimostra il ciclo completo.
- **[D] Blocco da chiarire prima di tutto:** con quali **diritti** si pubblica su canali propri? Love & Justice era una campagna di clipping autorizzata; ripubblicare contenuti di terzi su account propri richiede un'autorizzazione specifica per quell'uso. Serve sapere quali sorgenti video verranno usate.

## 4. Ruoli: un referente visibile, confini interni **[R]**

Non costruire subito cinque dirigenti AI. Alessandro parla con **un collega visibile che coordina il clipping**; sotto, competenze e permessi restano separati. Alessandro non deve smistare richieste tra CRO, CCO, CMO e CPO per ottenere una clip.

| Competenza interna | Possiede |
|---|---|
| Ricerca (CRO) | Cosa sappiamo, con quale certezza, come verificarlo; lettura degli esiti |
| Creatività (CCO) | Apertura, montaggio, formato, sottotitoli |
| Marketing (CMO) | Pubblico, piattaforma, copy, timing |
| Prodotto (CPO) | Priorità degli esperimenti, budget di lavoro |
| Selector (harness) | Scelta dei segmenti nella trascrizione: **non** duplicato dal CRO |

**Delega iniziale [R]:**
- **Autonomo:** leggere i materiali condivisi, preparare brief, proporre esperimenti.
- **Con approvazione:** applicare modifiche operative (es. brief del selector), avviare produzione.
- **Fuori perimetro:** pubblicazione.

## 5. Contratto dati

Lo schema condiviso **è** l'interfaccia tra moduli, anche senza accoppiamento di codice. **[R]**

**Su ogni artefatto:** `schema_version`, `packet_id` / `brief_id`, `generated_at`.

**Fonti**
- `origin` (piattaforma, owner, file, sintetico), `acquisition` (API, export, inserimento manuale), `collected_at`, `locator` (segmento, timestamp, riga o campo).
- `synthetic: true|false` come attributo esplicito. Dati sintetici non possono diventare evidenza operativa. **[R]**
- `allowed_uses: [analysis, editing, publishing]` + `authorization_ref`, invece di `authorized: true`. **[R]**

**Evidenze:** `kind: observation | owner_preference | constraint | synthetic`.
Esempio: la review "schermo diviso + sottotitoli più piacevoli" è `owner_preference`. È utile per la produzione, ma non è evidenza che quel formato migliori le performance. **[R]**

**Metriche:** `platform`, `definition`, `unit`, `window`, `measured_at`. La presenza del valore (`value: null` se assente) è separata dalla provenienza. **[R]**

**Numeri:** `observed` (dalla fonte) · `derived` (formula + input riproducibili) · `proposed` (scelta progettuale). **[R]**

**Claim:** `{id, statement, type: fact|interpretation|hypothesis, evidence: [{source_id, locator}], limits}`. Ogni `fact` richiede un riferimento puntuale.

**Tracciabilità:** registro `source → clip → variante → pubblicazione` con `brief_id` ed `experiment_id` associati alla clip, anche nella fase manuale. **[R]**

**Obiettivo nel pacchetto:** un obiettivo prioritario; una metrica principale per esperimento; metriche secondarie; vincoli di qualità, tempo e costo. **[R]**

## 6. Validazione: tre livelli **[R]**

| Livello | Verifica | Come |
|---|---|---|
| Strutturale | Campi validi, riferimenti esistenti, collegamenti coerenti | Deterministico |
| Numerico | Valori `observed` uguali alla fonte puntuale; `derived` ricalcolabili | Deterministico |
| Semantico | La fonte sostiene davvero la frase, limiti rispettati | Revisione umana (fallibile) |

Un riferimento esistente **non** prova che la fonte sostenga la frase: il validatore lo dichiara. La blacklist di termini (virale garantito, previsioni di ricavo, aree cerebrali) è solo un controllo accessorio.

## 7. Esperimenti **[R]**

Nella prima fase sono **confronti esplorativi**, non A/B test: due clip pubblicate differiscono in contenuto, orario, pubblico e distribuzione.

Ogni esperimento **selezionato per l'esecuzione** dichiara:
- l'unica differenza studiata;
- cosa si prova a tenere stabile;
- quando si raccolgono le metriche;
- i fattori confondenti noti;
- la decisione che seguirà ogni esito, incluso **"inconcludente"**.

Nessun `min_sample` inventato dal modello. Le ipotesi in backlog possono restare senza test.

## 8. Chi produce il brief **[R]**

Il validatore non è il CRO. Percorso iniziale:
1. pacchetto strutturato;
2. istruzioni per generare il brief in una **sessione AI esistente** (Claude Code o Studio);
3. validatore locale;
4. revisione umana.

Nessun runtime nuovo. La separazione istruzioni/contenuti si progetta ora; la resistenza a istruzioni nascoste si valuta solo quando esiste il percorso reale di generazione.

## 9. Percorso verso Studio

| Gradino | Cosa | Prerequisito minimo **[R]** |
|---|---|---|
| **v0** | Schema + validatore + procedura di generazione/revisione | Nessuno. Separato dal lavoro Codex. |
| **v1** | Primo caso reale: materiale destinato alla pubblicazione, **un solo esperimento**, criterio di lettura | Account e diritti di pubblicazione chiari |
| **v2** | Referente in Studio con competenza `research-brief` | La sessione Codex ha concluso le modifiche a `workers/registry.json` e la versione aggiornata è stata verificata. **Non** dipende dal completamento dell'intera fase 8. |
| **v3** | Lettura automatica dei report clipping/analytics come incarico approvato | Lettura report, identità dei job, approvazioni, tracciamento. Non serve per forza tutta la fase 8 o tutta la CRM board. |

Rimandati: API, ricerca trend, nuovi servizi, gerarchia completa dei dirigenti.

## 10. Prima change proposta (`add-clipping-research-brief`, da creare solo dopo il via)

1. Schema versionato di pacchetto e brief, con provenienza e collegamenti tra artefatti.
2. Validatore strutturale e numerico, con limiti semantici dichiarati.
3. Fixture valide e invalide: riferimento a segmento sbagliato, numero attribuito al video sbagliato, contaminazione da dati sintetici, `owner_preference` presentata come `observation`, `derived` non ricalcolabile.
4. Un esempio completo e la procedura per generare e revisionare il brief.
5. Primo caso su materiale destinato realmente alla pubblicazione, appena disponibile: un esperimento e il criterio di lettura dell'esito.

Collocazione: cartella nuova, per esempio `personal/tools/clipping-research/`. Nessun servizio, nessuna scrittura nel DB del clipping né in `agent-workspace`.

**Vincolo da scrivere esplicitamente nella change [R]:** i punti 1–4 si implementano in isolamento, subito. L'inserimento del collega in Studio (profilo, registry, routing) aspetta che la sessione Codex abbia concluso le modifiche a `workers/registry.json` e che la versione aggiornata sia stata verificata. Questo è un vincolo di lavoro concorrente sullo stesso file, **non** una dipendenza dall'intera fase 8.

## 11. Fonti esterne gratuite candidate (non verificate)

Da controllare sulla documentazione ufficiale solo quando servono. Priorità ai dati dei propri canali.

| Fonte | Cosa dà |
|---|---|
| YouTube Analytics API (canale proprio) | Retention, views, durata media |
| YouTube Data API v3 | Statistiche pubbliche, ricerca, video popolari |
| Instagram Insights / Graph API (account Business/Creator) | Reach, plays, salvataggi, condivisioni dei propri Reels |
| Export manuale da YouTube Studio / Instagram | Gli stessi dati, a costo zero, con `acquisition: manual` |
| Google Trends | Interesse relativo; verificare l'accesso ufficiale, niente scraping |

## 12. Risposte di Alessandro (seconda tornata, 2026-10-16)

1. **Obiettivo:** **[A]** completare il ciclo + monetizzazione.
2. **Sorgenti video:** **[A]** non ancora decise.
3. **Ruoli in Studio:** **[A]** riorganizzare tutto sotto la direzione (CPO, CTO, CMO, CCO, CRO).

### Effetti [D]

- **Monetizzazione e diritti sono legati.** Ripubblicare contenuti di altri su canali propri spesso non è monetizzabile (regole sui contenuti riutilizzati delle piattaforme, da verificare). Le **campagne di clipping** pagano proprio per clip pubblicate su account propri, con il permesso del creator già incluso. Probabilmente sono il percorso che unisce ciclo, diritti e ricavi. Va riconsiderato se usare Love & Justice o un'altra campagna attiva come primo caso reale.
- **Sorgenti non decise:** v0 (schema, validatore, procedura) può partire; v1 (primo esperimento reale) aspetta questa scelta.
- **Metrica della prima fase:** ciclo chiuso (clip prodotta → pubblicata → misurata → decisione) + ricavo effettivo ricevuto, separato dal ricavo stimato.
- **Riorganizzazione di Studio:** cambia i profili, il consiglio a 7 votanti e il routing dei gruppi. È una change OpenSpec **di Studio**, separata da `add-clipping-research-brief`, da coordinare con la sessione Codex (fase 8 in corso, `workers/registry.json` in modifica). Non va fatta dentro il modulo CRO.
- **Compatibilità con §4:** la direzione a cinque ruoli diventa visibile in Studio. Per il clipping resta comunque utile un punto d'ingresso unico, così Alessandro non smista le richieste a mano. Da decidere nella change di Studio: chi è quel punto d'ingresso (CPO o CRO).

## 13. Decisioni (terza tornata, 2026-10-16)

1. **Primo caso reale:** **[A]** sì, una campagna di clipping attiva, come test per verificare che il ciclo funzioni. Poi si cambia.
   - **[D]** La scelta dei video resta il punto da chiarire, soprattutto per il **copyright**: nella campagna il permesso arriva dal creator, ma vanno lette le regole specifiche (piattaforme ammesse, account propri, formato, uso dell'AI).
   - **[P]** Il pacchetto del CRO registra queste regole come `constraint`, con `allowed_uses` e `authorization_ref` che puntano al brief della campagna.
   - **[P]** Scegliere la campagna è il primo compito utile per la ricerca, con criteri dichiarati: regole chiare sui diritti, piattaforme Instagram/YouTube ammesse, budget residuo, payout per 1000 views, materiale sorgente disponibile. È un confronto esplorativo, non una previsione di ricavo.
2. **Ruoli e ingresso:** **[A]** tutti lavorano a tutto; il punto d'ingresso è sempre Alessandro.
   - **[D]** Supera §4 ("un referente visibile") e la domanda CPO/CRO. I cinque ruoli di direzione sono **prospettive** con personalità e responsabilità proprie, non reparti con code separate.
   - **[D]** Resta valido che ogni contributo dichiari il ruolo che lo produce. Così il CRO resta responsabile delle evidenze e il CCO delle idee creative, anche quando lavorano sullo stesso compito.
   - **[P]** Nel modello attuale di Studio questo corrisponde ai **gruppi** ("Chiedi a tutti" / coordinatore) e al **consiglio**, già esistenti. La riorganizzazione cambia soprattutto profili e composizione, non la meccanica.

## 14. Ordine corretto: prima il motore, poi la campagna (2026-10-16)

**[A]** Prima della campagna va costruito tutto il motore. Dagli appunti: "l'idea è costruire la macchina, e poi andare a esplorare cosa si vuole. Per ora è il clipping, potrebbe aggiungersi qualsiasi cosa."

La campagna non è il primo passo: è il **test di accettazione** del motore finito. Il modulo CRO è uno dei pezzi del motore, non il progetto.

### Il motore secondo gli appunti, confrontato con lo stato attuale

| Pezzo (appunti) | Oggi [L] | Da costruire [P] |
|---|---|---|
| **IO → Studio** | Studio con accesso privato da Mac/iPhone. | Già presente; resta l'unico punto d'ingresso. |
| **Harness: modello locale + chat**, collegato in due direzioni a Studio | Studio usa solo Codex CLI. Il modello locale (Ollama) esiste solo dentro il clipping. | Motore locale come secondo runtime di Studio, accanto a Codex, con scelta per compito. **Vincolo:** 16 GB e un solo modello alla volta, condiviso con il worker clipping, quindi serve una coda unica per l'inferenza locale. |
| **DB** collegato a Studio e harness | Due SQLite separati (Studio, clipping). | Studio legge lo stato del clipping (job, clip, review, metriche) attraverso un contratto in sola lettura, senza fondere i DB. |
| **Harness → Tool editing** | Il clipping harness funziona da solo (dashboard + worker); Studio non ha tool. | Il clipping harness diventa uno **strumento di Studio**: incarico esplicito → job harness → stato e risultato visibili in Studio. Stesso modello task/approval già fatto in P6. |
| **Direzione: CMO, CPO, CTO, CCO, CRO** | 8 profili team prodotto. | Nuovi profili con personalità, responsabilità e criteri di valutazione. "Tutti lavorano a tutto", tramite gruppi e consiglio già esistenti. |
| **CRO: ricerca vera** | Nulla. | Contratto `research-brief` (§5–§8) come competenza del CRO. |
| **"IO" negli appunti** (letto prima per errore come "10") | Alessandro → Studio; nella tabella, IO sta sopra la direzione. | Nessun pezzo da costruire: conferma che Alessandro è l'unico punto d'ingresso e sta sopra i cinque ruoli. |

### Ordine proposto [P]

1. **Chiudere la fase 8 di Studio** (avvio/stop, backup, costi), già in corso nella sessione Codex. Il motore si appoggia su questa base.
2. **Direzione:** cinque profili nuovi e riorganizzazione del registry. È una change OpenSpec di Studio.
3. **Ponte Studio → clipping harness:** lettura dello stato + incarico approvato che avvia un job.
4. **Motore locale in Studio** con coda unica dell'inferenza condivisa con il clipping.
5. **CRO `research-brief`:** può procedere **in parallelo** da subito perché è a file e non tocca Studio (§10).
6. **Test di accettazione:** campagna di clipping reale, eseguita interamente dal motore, con Alessandro come unico punto d'ingresso.

### Rischio da tenere presente [D]

Costruire tutto il motore senza un caso reale rischia di produrre pezzi che non servono o che non si incastrano. La revisione critica lo segnalava già. Mitigazione: ogni pezzo ha un'accettazione su materiale sintetico o già autorizzato (es. l'episodio Love & Justice in uso interno, senza pubblicazione), e la campagna resta il collaudo finale.

## Vincoli per chi lavora su questo

- Il repo `pursuance-hub` contiene WIP non committato: niente reset, clean, commit, push, installazioni o modifiche alle credenziali.
- Un'altra sessione Codex lavora su runtime/council di Studio: non toccare i suoi file, il DB attivo o i servizi.
- Non fermare i processi Python, Ollama, worker clipping o `caffeinate`.
- OpenSpec resta la fonte del piano.
- Mai promettere viralità o ricavi; mai presentare preferenze del modello o dell'owner come ricerca verificata.
