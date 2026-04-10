---
name: outreach-planner
description: "Dato un report, applica il workflow decisionale off-page (exclusivity vs newsjacking), seleziona batch giornalisti per tier DR, genera email pitch 2-step personalizzate. Supporta primo batch, follow-up, escalation mid-tier."
---

# Outreach Planner

Applica il processo decisionale del team off-page per produrre:
1. Classificazione del topic + scelta strategia (exclusivity / newsjacking)
2. Batch di giornalisti dimensionato per strategia e tier
3. Email pitch personalizzate (2-step: prima chiede interesse, NON allega il report)

**Reference obbligatorio**: `references/workflow_offpage.md` — decision tree completo + regole operative.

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

## Runtime Rules
1. Leggere SEMPRE `references/workflow_offpage.md` prima di qualsiasi decisione
2. Leggere `work/outreach-publishers/dashboard/data.json` come fonte dati
3. Classificare il topic (hot/trendy/correlabile) e scegliere strategia (exclusivity/newsjacking) PRIMA di selezionare i giornalisti
4. Dimensionare il batch secondo la strategia: exclusivity 10-15 Top-Tier (1 per testata) / newsjacking 15-30
5. Tier DR reali: Top 70-100, Mid 40-70, Low 0-40. Primo batch = sempre Top-Tier salvo escalation
6. Email = pitch 2-step (chiede interesse, NON allega report). NON menzionare date di scadenza o "esclusiva" nelle email
7. Ogni email nella lingua del mercato del giornalista (IT/ES/FR)
8. NON includere giornalisti senza email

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

## Input
- **Obbligatorio**: descrizione del report/argomento (testo libero)
- **Obbligatorio**: modalità batch → `primo` (default), `followup`, `escalation`
- **Opzionale**: strategia forzata (`exclusivity` / `newsjacking`) — se non specificata, l'agente la sceglie applicando il decision tree
- **Opzionale**: mercato target (IT/ES/FR o tutti), DR minimo, numero max risultati
- **Opzionale**: il report/articolo stesso (se disponibile, l'email può citarne i punti chiave)
- **Dati**: `work/outreach-publishers/dashboard/data.json`
- **Grafo**: `work/outreach-publishers/dashboard/graph.json`
- **Reference**: `references/workflow_offpage.md` (SEMPRE letto)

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

**C) Determinare modalità batch**:
- `primo` (default): primo contatto, Top-Tier, batch size da strategia
- `followup`: genera email FU per batch precedente (legge `outreach_history.js`)
- `escalation`: passa a Mid-Tier (DR 40-70) perché Top-Tier non ha risposto

### Step 1 — Parse input
Estrarre dalla richiesta:
- Topic/argomento principale
- Mercato target (default: tutti)
- Vincoli (DR, esclusioni)
- Modalità batch (primo/followup/escalation)
- Se è stato fornito il testo del report → usarlo per le email

Se l'input è vago, fare 1-2 domande PRIMA di procedere.

### Step 2 — Load data
Leggere `work/outreach-publishers/dashboard/data.json`.
Leggere `work/outreach-publishers/dashboard/graph.json`.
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

**Filtri hard**:
- No email → escludi
- Email status `non existent` (bounce) → escludi
- Mercato non target → escludi
- Se modalità `primo`: solo Top-Tier (DR 70-100)
- Se modalità `escalation`: solo Mid-Tier (DR 40-70)
- Se modalità `followup`: solo giornalisti del batch precedente che non hanno risposto
- Già contattati in questo ciclo (da `outreach_history.js`) → escludi (salvo FU)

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
**A) File corrente**: `work/outreach-publishers/dashboard/planner_results.js` (sovrascrive — è l'ultimo run)

**B) Storico**: APPENDERE a `work/outreach-publishers/dashboard/outreach_history.js` — NON sovrascrivere.
Leggere il file, parsare l'array `window.OUTREACH_HISTORY`, aggiungere il nuovo run con un `id` univoco (`run_YYYY-MM-DD_topic_market`), riscrivere il file. Questo file è persistente e la dashboard lo mostra nella pagina "Storico".

**Formato planner_results.js**:
```js
window.PLANNER_RESULTS = {
  query: "descrizione originale",
  generated: "YYYY-MM-DD HH:MM",
  market: "IT",
  strategy: "exclusivity",          // exclusivity | newsjacking
  batch_mode: "primo",              // primo | followup | escalation
  topic_classification: "hot_now",  // hot_now | trendy_soon | correlatable
  dr_tier: "top",                   // top (70-100) | mid (40-70) | low (0-40)
  total: 12,
  results: [
    {
      tier: "high",                 // tier di rilevanza (high/medium/evaluate)
      score: 85,
      reason: "Copre Rinnovabili + Energia, DR 78, 3 report pubblicati",
      market: "IT",
      publisher: "...",
      domain: "...",
      dr: 78,
      first_name: "Marco",
      last_name: "Rossi",
      email: "m.rossi@...",
      email_subject: "Report rinnovabili Q2 2026: crescita record in Italia",
      email_body: "Gentile Marco,\n\nSono Teresa Monaco, redattrice di Papernest Italia...",
      is_generic_contact: false,
      reports_previously_sent: ["Superbonus", "PUN"],
      topics_matched: ["Renewable Energy", "Energia"],
      discovery_source: "direct",  // direct | graph_topic | graph_colleague | graph_campaign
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

## Output
- `dashboard/planner_results.js` — file JS con lista + email personalizzate
- Riepilogo inline con tabelle tier + anteprima email top 5

## Output Contract
La skill ricevente (dashboard) valida:
- `window.PLANNER_RESULTS` è definito
- Campi root: `strategy`, `batch_mode`, `topic_classification`, `dr_tier`, `market`, `total`, `generated`
- `results` è array con almeno 1 elemento
- Ogni risultato ha: `tier`, `score`, `reason`, `email`, `publisher`, `market`, `dr`, `email_subject`, `email_body`
- Se `strategy === "exclusivity"` → `total` ≤ 15 e max 1 risultato per publisher
- Se `batch_mode === "followup"` → ogni risultato corrisponde a un giornalista del batch precedente

## QA Gates
- [ ] Step 0 eseguito: topic classificato + strategia scelta + motivazione nel transcript
- [ ] Batch size coerente con strategia (exclusivity 10-15 / newsjacking 15-30 / escalation 15-20)
- [ ] Tier DR rispettato (primo = Top 70-100, escalation = Mid 40-70)
- [ ] Exclusivity: max 1 giornalista per testata
- [ ] SOLO giornalisti con email valida (no `non existent`)
- [ ] Topic espansi semanticamente (non keyword match)
- [ ] Ogni giornalista ha "Perché" specifico + email personalizzata
- [ ] Email = pitch 2-step (chiede interesse, NON allega/linka il report)
- [ ] Se exclusivity: email NON menziona date di scadenza o esclusiva esplicita
- [ ] Le email sono nella lingua corretta del mercato
- [ ] Le email per REDAZIONE hanno tono diverso da quelle personali
- [ ] Le email referenziano i topic del giornalista e/o lo storico
- [ ] Nessuna email è copia di un'altra (subject e body unici)
- [ ] Max 150 parole per email
- [ ] Il file planner_results.js è valido JS con campi strategy, batch_mode, topic_classification
- [ ] Next step suggerito nel transcript
