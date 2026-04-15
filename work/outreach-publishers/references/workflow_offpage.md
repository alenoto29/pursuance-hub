# Workflow Off-Page — Decision Tree & Regole Operative

Reference doc per l'agente. Replica il processo decisionale del team off-page Papernest.
Fonti: mind map del manager PR (Canva, aprile 2026) + risposte Eleonora (marzo 2026).

---

## 1. Decision Tree — Valutazione Topic

```
TOPIC SCELTO
  └─ Cerca su Google
       ├─ HOT NOW (se ne parla adesso)
       │    ├─ C'è spazio per parlarne (non tutto coperto da media/competitor)
       │    │    ├─ Abbiamo tempo per scrivere e inviare dentro i giorni "caldi"
       │    │    │    └─ → STRATEGY DECISION (vedi §2)
       │    │    └─ Siamo in ritardo (se scriviamo, arriviamo tardi)
       │    │         └─ → ANNOTA per la prossima volta
       │    └─ Tutto il rilevante è già coperto da media e competitor
       │         └─ → ANNOTA per la prossima volta
       │
       └─ NON È TRENDY ORA
            ├─ Può diventare / diventerà trendy presto
            │    ├─ Sappiamo QUANDO (es. giorno specifico, evento)
            │    │    └─ 1. Pensa un POV unico
            │    │       2. Prepara template con i dati che abbiamo
            │    │       3. Reminder in Google Calendar del giorno
            │    │       4. Prepara il contenuto la settimana prima
            │    └─ NON sappiamo quando
            │         └─ 1. Pensa un POV unico
            │            2. Prepara template con i dati che abbiamo
            │            3. Imposta Google Alerts + aspetta che diventi trendy
            │            4. Quando è trendy, riempi il template
            │
            └─ NON è previsto che diventi trendy presto
                 ├─ Possiamo correlarlo a qualcosa di trendy
                 │    ├─ Abbiamo un POV / idea molto rilevante → STRATEGY DECISION
                 │    └─ Non abbiamo nulla di rilevante da aggiungere → STOP IDEA
                 └─ Non possiamo correlarlo a nulla di trendy → STOP IDEA
```

---

## 2. Strategy Decision — Exclusivity vs Newsjacking

### Quando scegliere quale

| Segnale | Strategia |
|---------|-----------|
| Abbiamo dati unici / numeri originali | **Exclusivity** |
| Non c'è fretta di essere i primi | **Exclusivity** |
| Studi originali, ranking, insight non ovvi | **Exclusivity** |
| È timely, servono tempi rapidi | **Newsjacking** |
| Dobbiamo essere i primi a parlarne | **Newsjacking** |
| Newsjacking, market updates, regulatory changes | **Newsjacking** |

### Exclusivity — Esecuzione

1. Creare uno studio di 3-4 pagine con grafici/tabelle
2. Preparare batch di **10-15 giornalisti** (1 per testata), solo **Top-Tier (DR 70-100)**
3. Email pitch: propone l'analisi **in anteprima/esclusiva**
4. Se qualcuno è interessato → **fermare l'outreach**, aspettare che pubblichi
5. Se accettano e pubblicano:
   - Verificare che ci sia un link a papernest
   - Se c'è il link → stop, monitorare organic
   - Se NON c'è il link → email per chiedere il link, poi stop e monitorare
6. Se nessuno risponde → escalation (vedi §4)

### Newsjacking — Esecuzione

1. Calcolare tutti i dati / POV unici necessari
2. Creare draft in WordPress con info + grafici interattivi
3. Pubblicare appena esce la notizia + contattare subito i giornalisti
4. Batch di **15-30 contatti**, tutti contemporaneamente, con:
   - Perché li contattiamo
   - 2-3 insight chiave dello studio
   - Link al blog per l'analisi completa
5. Follow-up 1 giorno dopo
6. Monitorare risultati organici (menzioni + backlink)

---

## 3. Tier Publisher — Classificazione per DR

| Tier | DR Range | Batch size (exclusivity) | Batch size (newsjacking) |
|------|----------|--------------------------|--------------------------|
| Top-Tier | 70–100 | 10-15 (1 per testata) | 15-30 |
| Mid-Tier | 40–70 | 15-20 | 15-20 |
| Low-Tier | 0–40 | Non usato nel primo giro | Non usato nel primo giro |

**DR = 0 significa dato mancante**, non autorità zero. Non escludere automaticamente.

---

## 4. Escalation — Batching Progressivo

```
Batch 1: Top-Tier (10-15 o 15-30 a seconda della strategia)
    │
    ├─ Qualcuno interessato? → STOP outreach (exclusivity) o continua (newsjacking)
    │
    └─ Nessuna risposta dopo 2-3 giorni
         │
         ├─ Follow-up al Batch 1
         │
         └─ Nessuna risposta al FU
              │
              ├─ Batch 2: nuovo Top-Tier (10-15, stesse testate o diverse)
              │
              └─ Nessuna risposta
                   │
                   ├─ Batch 3: Mid-Tier (DR 50-70), 15-20 giornalisti
                   │
                   └─ Nessuno pubblica → pubblicare sul proprio dominio
```

---

## 5. Email — Regole Operative

### 2-Step Process
1. **Prima email (pitch)**: propone il topic, chiede se sono interessati. NON allegare il report.
2. **Seconda email (delivery)**: solo se rispondono "sì" → inviare il report in **PDF allegato**.

### Email Statuses (usati dal team nel Google Sheet)
| Status | Significato |
|--------|-------------|
| `not answered` | Contattati, nessuna risposta |
| `answered` | Hanno risposto ma non vogliono il report |
| `report sent` | Interessati, report inviato |
| `converted` | Report pubblicato dalla testata |
| `non existent` | Bounce — email non esiste |

### Struttura email pitch (dal template reale del team)
```
Gentile [Nome],

Sono Teresa Monaco, redattrice di Papernest Italia.

La contatto per condividere un'analisi appena realizzata da Papernest che penso
possa interessarle, visti i suoi recenti articoli inerenti all'argomento nel
giornale [Testata].

[2-3 frasi: insight chiave del report — dati concreti, numeri, pattern]

Il materiale può essere usato come base per la scrittura di un articolo:
risulta di suo interesse?
Se sì, mi può rispondere direttamente a questa email e le condividerò
il materiale.

Grazie e rimango a disposizione,
Teresa
```

### Regole
- Lingua: IT → italiano, ES → español, FR → français (sempre match mercato)
- Max 150 parole
- REDAZIONE → tono formale, nessun riferimento personale
- Se già inviati report prima → referenziare lo storico
- Subject unico per ogni email
- Firma: sempre Teresa Monaco (per IT), adattare per ES/FR

### Follow-up
- Timing: **2-3 giorni** dopo la prima email
- Se exclusivity e nessuna risposta dopo FU → nuovo batch
- Se newsjacking → FU dopo 1 giorno, poi monitorare

---

## 6. Metriche CMO

Il CMO vuole questi numeri per ogni batch/campagna:

| Metrica | Formula |
|---------|---------|
| Answer rate | answered / total email sent |
| Report sent rate | report sent / answered |
| Conversion rate | converted / report sent |
| Contattati totali | count per batch |
| Not answered | count |

---

## 7. Monitoraggio Notizie

Il team monitora **Google News ogni giorno** su:
- Energia, rinnovabili
- Prezzo del PUN e PSV
- Bollette e bonus
- Qualsiasi notizia energia = potenziale base per un report

---

## 8. Pain Point (da risolvere con il sistema)

1. **Creare il batch giusto** — giornalisti effettivamente interessati al tema del report (il sistema risolve con topic matching + enrichment)
2. **Storico articoli giornalisti** — per personalizzare le email (risolto con enrichment in `entities/`)
3. **Trovare email** — step più lento del workflow manuale (risolto: DB normalizzato in `data.json`)
4. **Trovare ultimo articolo del giornalista** — per personalizzare (risolto con enrichment)

---

## 9. Frequenza e Volume

- **Attuale**: ~1 report ogni 2 settimane
- **Target CMO**: notizia fresca → report pronto in 2h → distribuito al max numero di publisher
- **Report writing**: da mezza giornata a una settimana (dipende da complessità dei calcoli e validazione dati)
- **Stesso report** inviato a tutti i publisher selezionati (no personalizzazione contenuto per testata)

---

## 10. Cooldown Policy (feedback 2026-04-15)

Soglie HARD su `weeks_since_contact` — il planner esclude chi è sotto soglia.
Fonte autorevole: `references/cooldown_policy.json` (editabile senza toccare codice).

| Modalità | Min settimane | Override topic diverso |
|---|---|---|
| exclusivity | 8 | 4 |
| newsjacking | 4 | 2 |
| discovery | 26 | — |
| followup | 0 | — |
| escalation | 12 | 6 |
| loyal-boost | 6 | 3 |

**Override**: se il nuovo topic NON è in `reports_sent` del giornalista, si può usare la soglia ridotta. Serve a non sprecare contatti caldi cambiando angolo.

**Contesto**: con il report PUN/PSV di aprile 2026 Roberta Amoruso e Carlo Stagnaro sono stati proposti dal planner nonostante fossero stati contattati pochissime settimane prima. Il cooldown chiude quel buco.

---

## 11. Publisher Scope (geographic)

Campo `publisher_scope` sul record giornalista, inferito automaticamente da `references/publisher_scope_overrides.json`:

- **national** (default) — testata di un solo Paese. Esempio: Repubblica, El País, Le Monde
- **european** — testata paneuropea. Esempio: Euronews, Politico Europe, Euractiv
- **global** — testata mondiale. Esempio: BBC, Reuters, Bloomberg, FT

Il report ha un `topic_scope` scelto in fase di classificazione. Compatibilità:

| Topic scope | Publisher ammessi |
|---|---|
| national | solo national |
| european | national + european |
| global | tutti |

**Contesto**: il report PUN/PSV era un topic italiano locale (`national`). Alessio Dell'Anna di Euronews non andava proposto perché il suo publisher è `european`. Ora il filtro lo esclude.

**Come editare**: aprire `references/publisher_scope_overrides.json`, aggiungere il dominio sotto `european` o `global`. Al prossimo `normalize_csv.py` il campo `publisher_scope` di tutti i giornalisti di quel publisher si aggiorna.

---

## 12. Loyal Strategy (feedback 2026-04-15)

Il tag `response_status="Loyal"` nel General DB identifica giornalisti con rapporto consolidato — quelli che se riscriviamo, "moooolto probabilmente ci rispondono/ripubblicano".

**Regola di default**: i Loyal sono **esclusi** da tutte le modalità (`primo`/`followup`/`escalation`/`discovery`). Proteggerli dal sovra-contatto è più valore che includerli nel batch di massa.

**Modalità `loyal-boost`**: batch chirurgico di max 3 loyal, da usare **solo** quando la collega vuole mantenere caldo il rapporto (es. dopo 6 settimane di silenzio su un loyal high-value). Il planner deve chiedere esplicitamente prima di attivare questa modalità.

**Come marcare un giornalista Loyal**: nel CSV General DB, colonna `response_status` (IT = col 11, ES = col 10). Al prossimo `normalize_csv.py` il tag entra in `data.json` e la dashboard lo mostra nel detail panel con badge ⭐.

**Contesto**: Fausta Chiesa, Erminia Voccia, Federico Formica sono nomi "caldi" del feedback. Nel batch PUN/PSV erano stati inclusi ma avevano già pubblicato di recente → la collega li avrebbe bruciati se avesse mandato l'email.

---

## 13. Email Integrity Rule (critica)

**L'LLM non costruisce email. Mai.**

Ogni email nel planner output deve essere letta **esattamente** dal campo `email` del record corrispondente in `data.json`. Se il campo è vuoto → il giornalista è escluso. Non provare a comporre `first.last@domain`, `first_initial.last@domain` o qualsiasi altro pattern — le email reali sono spesso non-standard:
- Antonio Ruggiero @ Qual Energia → `a.ruggiero@qualenergia.it` (non `antonio.ruggiero@`)
- Daniele Tempera @ Today → `temperadaniele@gmail.com` (non `daniele.tempera@citynews.it`)
- Carlo Stagnaro @ Il Foglio → `stagnaro@ilfoglio.it` (non `carlo.stagnaro@`)
- Fausta Chiesa @ Corriere → `fachiesa@rcs.it` (non `fausta.chiesa@`)

**QA gate automatico**: `python3 tools/validate_planner_output.py --strategy X --topic-scope Y` deve restituire exit 0 prima che il batch venga rilasciato alla collega. Il validator controlla ogni email contro `data.json` e beccherà qualsiasi hallucination.

**Debug fail**: se il validator segnala un'email inventata, recuperare l'email reale dal record della dashboard (detail panel giornalista) o via `jq '.journalists[] | select(.first_name=="X" and .last_name=="Y")' dashboard/data.json` e sostituirla nel planner_results prima di ritentare il gate.
