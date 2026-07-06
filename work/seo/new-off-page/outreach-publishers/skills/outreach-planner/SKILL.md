---
name: outreach-planner
description: "Dato un report, applica il workflow decisionale off-page (exclusivity vs newsjacking), seleziona batch giornalisti per tier DR + cooldown + scope publisher + protezione loyal, genera email pitch 2-step personalizzate. 5 modalità: primo/followup/escalation/discovery/loyal-boost. Output passa da QA gate deterministico contro data.json prima del rilascio."
model_tier: opus-xhigh
model_rationale: "Classificazione topic + scelta strategia exclusivity/newsjacking + ragionamento su fit giornalista-topic + personalizzazione pitch richiede giudizio editoriale. Lookup/filtering su data.json (cooldown, scope, loyal), QA gate validate_planner_output.py, rendering email 2-step = deterministici, delegabili a sonnet. Errore di classificazione strategia = contatto sbagliato = credibility cost con publisher."
---

# Outreach Planner

Applica il processo decisionale del team off-page per produrre:
1. Classificazione del topic + scelta strategia (exclusivity / newsjacking)
2. Batch di giornalisti dimensionato per strategia, tier DR, cooldown, scope publisher
3. Email pitch personalizzate (2-step: prima chiede interesse, NON allega il report)
4. QA gate deterministico post-generazione (email non inventate, cooldown rispettato, loyal protetti)

**Reference obbligatorio**: `references/workflow_offpage.md` — decision tree completo + regole operative.
**Config obbligatori**: `references/cooldown_policy.json` (soglie tempo) + `references/publisher_scope_overrides.json` (scope geografico).

## Intent
- Obiettivo: la collega off-page riceve batch pronto (giornalisti + email pitch) dimensionato sulla strategia scelta, SENZA dover rielaborare nulla
- Ottimizza per: precision (20 buoni > 100 mediocri) e actionability (apri → copia email → manda)
- Sacrifica: recall — è OK escludere giornalisti marginalmente rilevanti
- Successo: la collega apre la dashboard, vede batch corretto per strategia + email bozza con hint per personalizzare, e parte subito con minime modifiche
- Fallimento: lista generica, email tutte uguali senza hint, batch non dimensionato per strategia, email che allega il report invece di chiedere interesse

## Gotchas
- **Topic mismatch cross-lingua**: "rinnovabili" (IT), "renovables" (ES), "renewable" (FR) sono lo stesso concetto. Il matching deve essere semantico, non letterale.
- **REDAZIONE ≠ giornalista**: email generiche (REDAZIONE, REDACCIÓN, RÉDACTION) richiedono un tono diverso — più formale, senza riferimenti personali. L'email per una redazione è diversa da quella per un giornalista con nome e cognome.
- **DR=0 ≠ DR basso**: DR=0 significa "dato mancante", non "publisher con zero autorità". Non filtrare via automaticamente.
- **Reports già inviati**: se un giornalista ha già ricevuto report sullo stesso topic → l'email DEVE referenziarlo ("come nel report che vi abbiamo inviato su X..."). È un segnale di relazione, non di spam.
- **Lingua dell'email**: IT → italiano, ES → spagnolo, FR → francese. L'email DEVE essere nella lingua del mercato del giornalista.
- **Email template ≠ email personalizzata**: "Gentile [nome], le scrivo per..." con solo il nome cambiato NON è personalizzazione. L'email deve referenziare: i topic che il giornalista copre, la testata, possibilmente lo storico. La collega deve leggere l'email e pensare "questo sembra scritto apposta per lui".
- **Lunghezza email**: max 150 parole. I giornalisti non leggono email lunghe. Subject + 3-4 frasi + CTA.
- **Email pitch ≠ email con report**: la prima email NON allega il report. Chiede se sono interessati. Il report (PDF) si manda SOLO nella seconda email, dopo che rispondono "sì".
- **Batch size dipende dalla strategia**: exclusivity = 10-15 Top-Tier / newsjacking = 15-30. Non sparare 50 email a caso.
- **1 giornalista per testata** (exclusivity): se El País ha 5 contatti, sceglierne 1 solo — il più rilevante per topic.
- **Exclusivity = esclusiva reale**: se qualcuno accetta, STOP outreach agli altri. Ma l'email NON deve menzionare date di scadenza o "esclusiva" esplicitamente — è la collega che decide se e come comunicarlo.
- **MAI INVENTARE EMAIL** (critico, feedback 2026-04-15): se un giornalista ha email non-standard (es. `temperadaniele@gmail.com`, `stagnaro@ilfoglio.it`, `a.ruggiero@qualenergia.it`, `fachiesa@rcs.it`), l'LLM NON DEVE generare pattern `first.last@domain` per riempire il vuoto. L'email va letta **esattamente** dal campo `email` del record in `data.json`. Se un record non ha email → il giornalista è escluso. Il validator deterministico beccherà qualsiasi hallucination — meglio zero match che un'email inventata.
- **Cooldown ≠ scoring bonus**: `weeks_since_contact` è filtro HARD, non +5 di ranking. Un giornalista contattato 2 settimane fa su Exclusivity (soglia 8w) va escluso a prescindere dal DR o dal topic match. La soglia cambia per modalità: vedi `references/cooldown_policy.json`.
- **Override cooldown per topic diverso**: se il nuovo topic NON è in `reports_sent` del giornalista, la soglia si allenta (es. exclusivity: 8w → 4w). Serve a non sprecare contatti caldi quando cambiamo angolo.
- **Euronews ≠ testata italiana**: il campo `market` dice dove è classificato il giornalista, ma il `publisher_scope` dice a chi parla. Euronews è `european` → escluso da topic locali italiani. Topic scope: `national` (default) / `european` / `global`. Il validator blocca incompatibilità.
- **LOYAL è protetto, non da bruciare**: `response_status="Loyal"` marca giornalisti con rapporto consolidato (rispondono/ripubblicano quasi sempre). In modalità `primo`/`followup`/`escalation`/`discovery` → **escludi**. In modalità `loyal-boost` → batch chirurgico (max 3) solo per mantenere caldo il rapporto. Non saturarli.
- **DISCOVERY serve a mappare le redazioni**: la collega ha bisogno di capire chi risponde in testate che non abbiamo mai contattato. Modalità `discovery` privilegia `last_contacted=null` OR `weeks_since_contact>26`, max 1 per publisher, con campo `discovery_reason` che spiega perché è stato scelto.

## Runtime Rules
1. Leggere SEMPRE `references/workflow_offpage.md` + `references/cooldown_policy.json` + `references/publisher_scope_overrides.json` prima di qualsiasi decisione
2. Leggere `work/seo/outreach-publishers/dashboard/data.json` come **unica** fonte per email (mai inventarle) e `publisher_scope` per ogni giornalista
3. Classificare il topic (hot/trendy/correlabile) + scegliere strategia (exclusivity/newsjacking) + determinare `topic_scope` (national/european/global) PRIMA di selezionare i giornalisti
4. Dimensionare il batch secondo la strategia: exclusivity 10-15 Top-Tier (1 per testata) / newsjacking 15-30 / discovery ≤15 (1 per publisher) / loyal-boost ≤3
5. Applicare filtri hard IN ORDINE: email presente → cooldown → scope → loyal → mercato → DR tier → uniqueness. Ogni filtro prima del successivo, niente scoring per aggirarli
6. Email = pitch 2-step (chiede interesse, NON allega report). NON menzionare date di scadenza o "esclusiva" nelle email
7. Ogni email nella lingua del mercato del giornalista (IT/ES/FR)
8. **Eseguire il QA gate** `tools/validate_planner_output.py` come ultimo step obbligatorio. Se exit ≠ 0 → batch bloccato, rigenerare o scartare

## Test Prompt

### Happy path
1. **Exclusivity + topic diretto**: "Abbiamo uno studio originale sui prezzi PUN/PSV durante le crisi geopolitiche, mercato IT" → classifica come exclusivity (dati unici), seleziona 10-15 Top-Tier IT (DR 70-100, 1 per testata), email pitch con anteprima esclusiva + data scadenza.
2. **Newsjacking**: "Il governo ha appena annunciato il nuovo bonus bollette, mercato IT" → classifica come newsjacking (timely), seleziona 15-30 Top-Tier IT, email con 2-3 insight + link blog, senza offerta esclusiva.
3. **Cross-mercato**: "Analisi prezzi bollette Q2 2026, tutti i mercati" → lista per IT/ES/FR. Email in 3 lingue. Batch size per strategia scelta. Topic espansi cross-lingua.
4. **Graph discovery**: "Report sulle rinnovabili, mercato ES" → il grafo trova giornalisti con COVERS_INFERRED su topic "renovables" anche se nel CSV non hanno quel tag. Il campo `reason` spiega che il match viene dal grafo.
5. **Topic vago**: "Qualcosa sull'AI nell'energia" → chiede chiarimento prima di procedere.

### Stress test
6. "Report su 'regolamentazione nucleare in Giappone' — topic che matcha 0 giornalisti nel database e nel grafo. L'output dichiara 'nessun match' con suggerimento topic alternativi."
7. "Exclusivity IT, ma nel Top-Tier (DR 70-100) ci sono solo 5 giornalisti con email. Il batch è 5, non 10-15 — non forzare giornalisti Mid-Tier per riempire."
8. "Genera outreach per 'bollette gas' IT — il database ha 3 giornalisti a cui è già stato inviato lo stesso topic. Le email referenziano il report precedente?"

### Regressione (da Gotchas)
9. "Matching cross-lingua: 'rinnovabili' trova anche ES 'renovables' e FR 'renewable'? (semantico, non letterale)"
10. "REDAZIONE riceve email con tono formale, non 'Gentile Marco' con tono personale?"
11. "DR=0: incluso con nota 'DR mancante', non filtrato via?"
12. "Email pitch: NESSUNA email allega o linka il report. Tutte chiedono 'risulta di suo interesse?'"
13. "Exclusivity: max 1 giornalista per testata. Se El País ha 5 contatti, ne esce 1 solo?"
14. "Batch size: exclusivity ≤ 15, newsjacking ≤ 30. Mai più del cap per strategia?"
15. "Email hallucination: se genero un batch con Antonio Ruggiero @ Qual Energia, l'email è `a.ruggiero@qualenergia.it` (reale) e NON `antonio.ruggiero@qualenergia.it` (inventata)? Il validator blocca se inventata?"
16. "Cooldown: Roberta Amoruso contattata 2w fa, strategia exclusivity (soglia 8w), topic uguale a reports_sent → esclusa? Il validator la flagga?"
17. "Scope: topic locale italiano (topic_scope=national) → Euronews/Euractiv esclusi dal batch?"
18. "Loyal protection: Fausta Chiesa response_status=Loyal → esclusa da `primo`, presente SOLO in `loyal-boost`?"
19. "Discovery mode: batch privilegia giornalisti `last_contacted=null` o dormienti >26w? Max 1 per publisher?"

## Input
- **Obbligatorio**: descrizione del report/argomento (testo libero)
- **Obbligatorio**: modalità batch → `primo` (default), `followup`, `escalation`, `discovery`, `loyal-boost`
- **Opzionale**: strategia forzata (`exclusivity` / `newsjacking`) — se non specificata, l'agente la sceglie applicando il decision tree
- **Opzionale**: `topic_scope` → `national` (default) / `european` / `global`. Determina quali publisher per `publisher_scope` sono ammessi
- **Opzionale**: mercato target (IT/ES/FR o tutti), DR minimo, numero max risultati
- **Opzionale**: il report/articolo stesso (se disponibile, l'email può citarne i punti chiave)
- **Dati**: `work/seo/outreach-publishers/dashboard/data.json` (unica fonte email + `publisher_scope`)
- **Grafo**: `work/seo/outreach-publishers/dashboard/graph.json`
- **Reference**: `references/workflow_offpage.md` + `references/cooldown_policy.json` + `references/publisher_scope_overrides.json` (SEMPRE letti)

## Workflow

### Step 0 — Strategy & Batch Context
Leggere `references/workflow_offpage.md`.

**A) Classificare il topic** applicando il decision tree (§1 del reference):
- È hot now? C'è spazio? Abbiamo tempo? → procedi
- Non è trendy? → correlabile? POV rilevante? → procedi o STOP
- Comunicare la classificazione nel transcript: "Topic classificato come: [hot/trendy soon/correlabile]. Strategia scelta: [exclusivity/newsjacking]. Motivo: [...]"

**B) Scegliere strategia** (§2 del reference):
- Dati unici, no fretta, studi originali → **Exclusivity**
- Timely, velocità, newsjacking/regulatory → **Newsjacking**
- Se l'utente forza una strategia, usare quella

**C) Determinare modalità batch** (5 modalità):
- `primo` (default): primo contatto, Top-Tier, batch size da strategia. Cooldown `exclusivity`/`newsjacking`
- `followup`: genera email FU per batch precedente (legge `outreach_history.js`). Cooldown `followup`
- `escalation`: passa a Mid-Tier (DR 40-70) perché Top-Tier non ha risposto. Cooldown `escalation`
- `discovery`: mappa redazioni — privilegia `last_contacted=null` OR `weeks_since_contact>26`, max 1 per publisher, Top-Tier. Cooldown `discovery` (26w). Output include `discovery_reason`. Scopo: capire chi risponde in testate mai/poco contattate per costruire la mappa redazioni.
- `loyal-boost`: batch chirurgico per giornalisti `response_status="Loyal"`. Max 3. Usare SOLO quando la collega lo chiede esplicitamente per mantenere caldo un rapporto consolidato. Cooldown `loyal-boost` (6w). NON usare in primo giro.

**D) Determinare topic scope** (nuovo):
- `national` (default): topic locale → solo publisher `national`
- `european`: topic rilevante a livello UE → publisher `national | european`
- `global`: topic mondiale → tutti i publisher
- Scegliere in base al perimetro del report. Se incerto → `national` (safe default).

### Step 1 — Parse input
Estrarre dalla richiesta:
- Topic/argomento principale
- Mercato target (default: tutti)
- Vincoli (DR, esclusioni)
- Modalità batch (primo/followup/escalation)
- Se è stato fornito il testo del report → usarlo per le email

Se l'input è vago, fare 1-2 domande PRIMA di procedere.

### Step 2 — Load data
Leggere `work/seo/outreach-publishers/dashboard/data.json`.
Leggere `work/seo/outreach-publishers/dashboard/graph.json`.
Se modalità `followup` o `escalation` → leggere anche `dashboard/outreach_history.js` per sapere chi è già stato contattato.

### Step 3 — Graph exploration
Prima di filtrare, esplorare il knowledge graph per arricchire il quadro:

**A) Topic cluster**: partire dal topic del report → trovare tutti i nodi topic collegati (COVERS, COVERS_INFERRED) → scoprire giornalisti che coprono topic adiacenti anche se non taggati direttamente nel CSV.

**B) Publisher network**: per ogni publisher rilevante → esplorare SHARED_TOPICS e SHARED_CAMPAIGN → trovare testate affini che coprono lo stesso ambito.

**C) Colleghi nascosti**: per giornalisti già noti come buoni match → esplorare edge COLLEAGUE (stessa testata) e CO_CAMPAIGN (stessa campagna passata) → scoprire altri contatti nella stessa testata o con storico simile.

**D) Segnali di affinità**: i topic COVERS_INFERRED (da articoli scrapati) pesano più dei topic CSV perché dimostrano copertura recente e attiva.

**Output dello step**: lista arricchita di candidati con nota su COME sono stati trovati (match diretto, grafo-colleghi, grafo-topic, grafo-campagna). Questa nota finisce nel campo `reason` dell'output.

### Step 4 — Topic expansion
Espandere l'argomento a topic rilevanti nel database:
- Sinonimi cross-lingua (rinnovabili ↔ renovables ↔ renewable)
- Topic correlati (rinnovabili → energia, ambiente, sostenibilità)
- Topic tangenziali (rinnovabili → politica energetica, incentivi)

Peso: core > correlato > tangenziale.

### Step 5 — Score e rank

**Filtri hard** (applicare IN ORDINE, niente scoring per aggirarli):
1. **Email presente e letta da data.json**: se `email` è vuoto o assente nel record → escludi. **NON costruire email da pattern `first.last@domain`**. Mai.
2. **Email status `non existent` / bounce** → escludi
3. **Cooldown** (`references/cooldown_policy.json`): `weeks_since_contact < min_weeks_since_contact[strategy]` → escludi. Override: se `topic_scope` del report produce topic che NON sono in `reports_sent` del giornalista → usare `override_if_different_topic`. Modalità `primo` usa la strategia scelta (`exclusivity` o `newsjacking`).
4. **Publisher scope**: `publisher_scope` del giornalista deve essere compatibile con `topic_scope` del report (national ⊂ european ⊂ global). Euronews `european` → escluso da topic `national`.
5. **Loyal protection**: `response_status == "Loyal"` → escludi da `primo`/`followup`/`escalation`/`discovery`. Ammesso SOLO in `loyal-boost`.
6. **Mercato non target** → escludi
7. **DR tier**: `primo` → Top-Tier (70-100); `escalation` → Mid-Tier (40-70); `discovery` → Top-Tier + Mid alto-range (50+)
8. **Followup mode**: solo giornalisti del batch precedente che non hanno risposto
9. **Già contattati in questo ciclo** (da `outreach_history.js`) → escludi (salvo FU)
10. **Uniqueness**: `exclusivity`/`discovery` → max 1 giornalista per `publisher`

**Scoring (0-100)**:
- Topic match diretto (CSV COVERS): +30/topic
- Topic match inferito (grafo COVERS_INFERRED): +20/topic
- Topic correlato (espansione semantica): +15/topic
- Topic tangenziale: +5/topic
- DR weight: +(DR / 2)
- Storico positivo (report inviati prima): +20
- Contatto personale (non REDAZIONE): +10
- Contattato di recente (< 3 mesi): +5
- Collegamento grafo (COLLEAGUE di giornalista già selezionato): +10
- Stessa campagna passata su topic affine (CO_CAMPAIGN): +10
- Publisher con SHARED_TOPICS su topic del report: +5

**Tier di rilevanza** (interno alla lista, non confondere con tier DR):
- Score >= 60 → Alta Rilevanza
- Score 30-59 → Media Rilevanza
- Score 10-29 → Da Valutare

**Batch size**:
- Exclusivity primo: 10-15 (1 per testata, i più rilevanti per topic)
- Newsjacking primo: 15-30
- Escalation: 15-20
- Followup: tutti quelli del batch precedente con status `not answered`
- Discovery: ≤15 (1 per publisher, giornalisti mai contattati o dormienti >26w)
- Loyal-boost: ≤3 (chirurgico — il valore è nel non saturarli)

### Step 6 — Generate personalized emails

**Modalità `primo` — Email pitch (2-step)**:
```
Subject: [max 60 char, specifico sul report, NON generico]

[Saluto — nome se disponibile, "Gentile redazione" se REDAZIONE]

Sono Teresa Monaco, redattrice di Papernest [Italia/España/France].

[1-2 frasi: perché scrivo + cosa è il report. Se hanno già ricevuto nostri report, referenziare.]

[1 frase: perché è rilevante PER LORO — collegare ai topic che coprono o alla loro testata]

Il materiale può essere usato come base per la scrittura di un articolo:
risulta di suo interesse?
Se sì, mi può rispondere direttamente a questa email e le condividerò il materiale.

Grazie e rimango a disposizione,
Teresa
```

**Modalità `followup` — Email FU**:
```
Subject: Re: [subject originale]

[Saluto breve]

Le riscrivo in merito all'analisi su [topic] che le avevo proposto [N giorni fa].
[1 frase: il dato più forte del report, come hook]

Sarebbe interessata a ricevere il materiale completo?

Grazie,
Teresa
```

**Nota: le email sono BOZZE** — la collega off-page le rivede e umanizza prima di inviarle. L'obiettivo è darle una base solida da cui partire, non un testo da copiare alla cieca.

**Hint per la collega** (aggiungere sotto ogni email):
Per ogni giornalista, includere un blocco `💡 Hint per personalizzazione:` con:
- Ultimo articolo scritto dal giornalista (se disponibile da enrichment) + come collegarlo al report
- Tono suggerito per la testata (es. "testata generalista → tono divulgativo" / "testata specializzata energia → puoi usare tecnicismi")
- Se il giornalista ha storico con noi → cosa ha pubblicato prima e come referenziarlo
- Se trovato via grafo (discovery_source ≠ direct) → spiegare il collegamento ("copre topic affini via [testata X]" / "collega di [nome] che ci ha già pubblicato")
- Eventuali red flag ("email generica REDAZIONE", "DR=0 dato mancante", "non contattato da 6+ mesi")

**Regole email (tutte le modalità)**:
- Lingua: IT → italiano, ES → spagnolo, FR → francese
- Max 150 parole
- Tono: professionale ma non freddo, diretto, zero marketing-speak
- Se il giornalista ha ricevuto report prima → "Come per il report su [X] che le abbiamo inviato..."
- Se è la prima volta → non fingere familiarità, essere diretti
- Se REDAZIONE → tono più istituzionale, nessun "Le scrivo perché lei si occupa di..."
- Subject diverso per ogni email (non tutti uguali)
- NON allegare / linkare il report nella prima email

### Step 7 — Produce output
**A) File corrente**: `work/seo/outreach-publishers/dashboard/planner_results.js` (sovrascrive — è l'ultimo run)

**B) Storico**: APPENDERE a `work/seo/outreach-publishers/dashboard/outreach_history.js` — NON sovrascrivere.
Leggere il file, parsare l'array `window.OUTREACH_HISTORY`, aggiungere il nuovo run con un `id` univoco (`run_YYYY-MM-DD_topic_market`), riscrivere il file. Questo file è persistente e la dashboard lo mostra nella pagina "Storico".

**Formato planner_results.js**:
```js
window.PLANNER_RESULTS = {
  query: "descrizione originale",
  generated: "YYYY-MM-DD HH:MM",
  market: "IT",
  strategy: "exclusivity",          // exclusivity | newsjacking
  batch_mode: "primo",              // primo | followup | escalation | discovery | loyal-boost
  topic_classification: "hot_now",  // hot_now | trendy_soon | correlatable
  topic_scope: "national",          // national | european | global
  dr_tier: "top",                   // top (70-100) | mid (40-70) | low (0-40)
  total: 12,
  results: [
    {
      tier: "high",                 // tier di rilevanza (high/medium/evaluate)
      score: 85,
      reason: "Copre Rinnovabili + Energia, DR 78, 3 report pubblicati, 14w since last contact",
      market: "IT",
      publisher: "...",
      publisher_scope: "national",  // national | european | global (da data.json, mai inferire)
      domain: "...",
      dr: 78,
      first_name: "Marco",
      last_name: "Rossi",
      email: "m.rossi@...",         // LETTA ESATTAMENTE da data.json, mai costruita
      weeks_since_contact: 14,
      response_status: "",          // Loyal / Answered / Report Sent / Converted / ""
      email_subject: "Report rinnovabili Q2 2026: crescita record in Italia",
      email_body: "Gentile Marco,\n\nSono Teresa Monaco, redattrice di Papernest Italia...",
      is_generic_contact: false,
      reports_previously_sent: ["Superbonus", "PUN"],
      topics_matched: ["Renewable Energy", "Energia"],
      discovery_source: "direct",   // direct | graph_topic | graph_colleague | graph_campaign
      discovery_reason: null,       // popolato SOLO in modalità discovery: "never_contacted" | "dormant_30w"
      hint: "Ultimo articolo: 'Rinnovabili in crescita' (02/04). Testata generalista → tono divulgativo. Già pubblicato nostro report Superbonus."
    }
  ]
};
```

**B) Riepilogo nel transcript**:
```
## Outreach List: [argomento]
Strategia: [exclusivity/newsjacking] | Topic: [hot_now/trendy_soon/correlabile]
Mercato: [X] | Tier DR: [top/mid] | Batch: [primo/followup/escalation]
Giornalisti: [N] | Generato: [data]

### Alta Rilevanza (N)
| # | Publisher | Giornalista | DR | Email | Perché | Fonte |
|---|-----------|-------------|-----|-------|--------|-------|

[Per ogni giornalista: email bozza + hint per personalizzazione]

### Media Rilevanza (N)
[tabella compatta]

### Da Valutare (N)
[lista compatta]

### Next step suggerito
[Se primo batch: "FU tra 2-3 giorni se nessuna risposta"]
[Se FU senza risposte: "Escalation a Mid-Tier (DR 40-70)"]
[Se escalation senza risposte: "Pubblicare sul proprio dominio"]
```

### Step 8 — QA gate deterministico (obbligatorio)

Dopo aver scritto `dashboard/planner_results.js`, eseguire:

```bash
python3 work/seo/outreach-publishers/tools/validate_planner_output.py \
  --strategy <exclusivity|newsjacking|discovery|loyal-boost|escalation|followup> \
  --topic-scope <national|european|global>
```

Il validator esegue 6 check:
1. **Email validation**: ogni email esiste esattamente in `data.json` (zero hallucination)
2. **Identity match**: email ↔ nome devono coincidere (no name-swap)
3. **Cooldown**: rispetto di `cooldown_policy.json` per la strategia
4. **Publisher scope**: compatibile con `topic_scope`
5. **Loyal protection**: nessun `response_status="Loyal"` fuori da `loyal-boost`
6. **Uniqueness**: max 1 per publisher in `exclusivity`/`discovery`

**Exit code 0** → batch pronto per il rilascio. Segnalare alla collega.
**Exit code 1** → batch bloccato. Leggere il report, correggere (in genere: rimuovere i record flaggati o sostituirli con candidati validi dal pool), rieseguire il validator. Non rilasciare finché il gate non è verde.
**Exit code 2** → batch vuoto. Rivalutare input o allargare filtri.

## Output
- `dashboard/planner_results.js` — file JS con lista + email personalizzate
- Riepilogo inline con tabelle tier + anteprima email top 5
- Report del QA gate (stdout del validator) incollato nel transcript prima del riepilogo finale

## Output Contract
La skill ricevente (dashboard) valida:
- `window.PLANNER_RESULTS` è definito
- Campi root: `strategy`, `batch_mode`, `topic_classification`, `dr_tier`, `market`, `total`, `generated`
- `results` è array con almeno 1 elemento
- Ogni risultato ha: `tier`, `score`, `reason`, `email`, `publisher`, `market`, `dr`, `email_subject`, `email_body`
- Se `strategy === "exclusivity"` → `total` ≤ 15 e max 1 risultato per publisher
- Se `batch_mode === "followup"` → ogni risultato corrisponde a un giornalista del batch precedente

## QA Gates
- [ ] Step 0 eseguito: topic classificato + strategia scelta + topic_scope determinato + motivazione nel transcript
- [ ] Batch size coerente con strategia (exclusivity 10-15 / newsjacking 15-30 / escalation 15-20 / discovery ≤15 / loyal-boost ≤3)
- [ ] Tier DR rispettato (primo = Top 70-100, escalation = Mid 40-70, discovery = Top o Mid 50+)
- [ ] Exclusivity/discovery: max 1 giornalista per testata
- [ ] SOLO giornalisti con email valida (no `non existent`)
- [ ] **Ogni email letta ESATTAMENTE dal campo `email` in data.json** (zero pattern guessing)
- [ ] Cooldown rispettato: nessun giornalista sotto la soglia di `cooldown_policy.json` per la strategia (salvo override per topic diverso)
- [ ] Publisher scope compatibile con topic_scope del report
- [ ] Nessun `response_status="Loyal"` in modalità ≠ `loyal-boost`
- [ ] Topic espansi semanticamente (non keyword match)
- [ ] Ogni giornalista ha "Perché" specifico + email personalizzata
- [ ] Email = pitch 2-step (chiede interesse, NON allega/linka il report)
- [ ] Se exclusivity: email NON menziona date di scadenza o esclusiva esplicita
- [ ] Le email sono nella lingua corretta del mercato
- [ ] Le email per REDAZIONE hanno tono diverso da quelle personali
- [ ] Le email referenziano i topic del giornalista e/o lo storico
- [ ] Nessuna email è copia di un'altra (subject e body unici)
- [ ] Max 150 parole per email
- [ ] Il file planner_results.js è valido JS con campi strategy, batch_mode, topic_classification, topic_scope
- [ ] **Step 8 eseguito**: `validate_planner_output.py` exit code 0 — report del gate nel transcript
- [ ] Next step suggerito nel transcript
