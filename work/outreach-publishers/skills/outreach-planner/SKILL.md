---
name: outreach-planner
description: "Dato un argomento di report, ragiona sui dati del database giornalisti (838 entries, 3 mercati), produce una lista rankata E un'email personalizzata per ciascun giornalista. Applica lo schema decisionale del manager off-page quando disponibile."
---

# Outreach Planner

Prende la descrizione di un report/articolo e produce:
1. Una lista rankata di giornalisti a cui inviarlo
2. Un'email personalizzata per ciascuno, calibrata sui dati dell'entità (topic, storico, testata)

## Intent
- Obiettivo: la collega off-page riceve una lista pronta all'uso + email pronte da mandare, SENZA dover rielaborare nulla
- Ottimizza per: precision (20 buoni > 100 mediocri) e actionability (apri → copia email → manda)
- Sacrifica: recall — è OK escludere giornalisti marginalmente rilevanti
- Successo: la collega apre la dashboard, vede lista + email, e parte subito
- Fallimento: lista generica, email tutte uguali, o email che non considerano chi è il giornalista

## Gotchas
- **Topic mismatch cross-lingua**: "rinnovabili" (IT), "renovables" (ES), "renewable" (FR) sono lo stesso concetto. Il matching deve essere semantico, non letterale.
- **REDAZIONE ≠ giornalista**: email generiche (REDAZIONE, REDACCIÓN, RÉDACTION) richiedono un tono diverso — più formale, senza riferimenti personali. L'email per una redazione è diversa da quella per un giornalista con nome e cognome.
- **DR=0 ≠ DR basso**: DR=0 significa "dato mancante", non "publisher con zero autorità". Non filtrare via automaticamente.
- **Reports già inviati**: se un giornalista ha già ricevuto report sullo stesso topic → l'email DEVE referenziarlo ("come nel report che vi abbiamo inviato su X..."). È un segnale di relazione, non di spam.
- **Lingua dell'email**: IT → italiano, ES → spagnolo, FR → francese. L'email DEVE essere nella lingua del mercato del giornalista.
- **Email template ≠ email personalizzata**: "Gentile [nome], le scrivo per..." con solo il nome cambiato NON è personalizzazione. L'email deve referenziare: i topic che il giornalista copre, la testata, possibilmente lo storico. La collega deve leggere l'email e pensare "questo sembra scritto apposta per lui".
- **Lunghezza email**: max 150 parole. I giornalisti non leggono email lunghe. Subject + 3-4 frasi + CTA.

## Runtime Rules
1. Leggere SEMPRE `work/outreach-publishers/dashboard/data.json` come fonte dati
2. Ragionare SEMANTICAMENTE sui topic, non per keyword match
3. Per ogni giornalista: 1 riga "Perché" (matching reason) + 1 email personalizzata
4. Separare la lista in 3 tier: Alta Rilevanza, Media Rilevanza, Da Valutare
5. Segnalare le email generiche (REDAZIONE) vs contatti personali
6. Se lo schema decisionale esiste in `references/decision_tree_{market}.md`, applicarlo PRIMA della logica di default
7. Ogni email nella lingua del mercato del giornalista (IT/ES/FR)
8. NON includere giornalisti senza email

## Test Prompt

### Happy path
1. **Topic diretto**: "Report sulle rinnovabili in Italia" → trova giornalisti IT con topic Energy, Renewable, Rinnovabili, Ambiente. Per ognuno genera email in italiano che referenzia i loro topic. Se hanno ricevuto report prima, l'email lo menziona. Email per REDAZIONE è più generica e formale di quella per "Marco Rossi".
2. **Cross-mercato**: "Analisi prezzi bollette Q2 2026, tutti i mercati" → lista per IT/ES/FR. Email in 3 lingue diverse. IT parla di "bollette", ES di "factura de luz", FR di "facture d'énergie". Ciascuna email personalizzata sul giornalista specifico.
3. **Topic vago**: "Qualcosa sull'AI nell'energia" → chiede chiarimento prima di procedere.

### Stress test
4. "Report su 'regolamentazione nucleare in Giappone' — topic che matcha 0 giornalisti nel database. L'output dichiara 'nessun match' o forza match con score bassissimo?"
5. "Tutti i mercati, ma l'80% dei risultati sono REDAZIONE e tutti hanno DR=0 — le email hanno tono appropriato e nessun giornalista viene escluso per DR?"
6. "Genera outreach per 'bollette gas' IT — il database ha 3 giornalisti a cui è già stato inviato lo stesso topic. Le email referenziano il report precedente?"

### Regressione (da Gotchas)
7. "Il report è sulle 'rinnovabili' — il matching trova anche giornalisti ES taggati 'renovables' e FR taggati 'renewable'? (matching semantico, non letterale)"
8. "Un giornalista con nome 'REDAZIONE' riceve un'email che inizia con 'Gentile REDAZIONE' e tono formale, non 'Gentile Marco' con tono personale?"
9. "Un giornalista ha DR=0 nel database — viene incluso con nota 'DR mancante', non filtrato via come se avesse zero autorità?"

## Input
- **Obbligatorio**: descrizione del report/argomento (testo libero)
- **Opzionale**: mercato target (IT/ES/FR o tutti), DR minimo, numero max risultati
- **Opzionale**: il report/articolo stesso (se disponibile, l'email può citarne i punti chiave)
- **Dati**: `work/outreach-publishers/dashboard/data.json`
- **Schema decisionale**: `references/decision_tree_{market}.md` (quando disponibile)

## Workflow

### Step 1 — Parse input
Estrarre dalla richiesta:
- Topic/argomento principale
- Mercato target (default: tutti)
- Vincoli (DR, esclusioni)
- Se è stato fornito il testo del report → usarlo per le email

Se l'input è vago, fare 1-2 domande PRIMA di procedere.

### Step 2 — Load data
Leggere `work/outreach-publishers/dashboard/data.json`.

### Step 3 — Topic expansion
Espandere l'argomento a topic rilevanti nel database:
- Sinonimi cross-lingua (rinnovabili ↔ renovables ↔ renewable)
- Topic correlati (rinnovabili → energia, ambiente, sostenibilità)
- Topic tangenziali (rinnovabili → politica energetica, incentivi)

Peso: core > correlato > tangenziale.

### Step 4 — Apply decision schema (se disponibile)
Se esiste `references/decision_tree_{market}.md`:
1. Leggere lo schema
2. Applicare i criteri del manager
3. I criteri dello schema SOVRASCRIVONO la logica di default

### Step 5 — Score e rank
**Filtri hard**:
- No email → escludi
- Email status non "Able to Send" (se richiesto) → escludi
- DR sotto minimo → escludi
- Mercato non target → escludi

**Scoring (0-100)**:
- Topic match diretto: +30/topic
- Topic correlato: +15/topic
- Topic tangenziale: +5/topic
- DR weight: +(DR / 2)
- Storico positivo (report inviati prima): +20
- Contatto personale (non REDAZIONE): +10
- Contattato di recente (< 3 mesi): +5

**Tier**:
- Score >= 60 → Alta Rilevanza
- Score 30-59 → Media Rilevanza
- Score 10-29 → Da Valutare

### Step 6 — Generate personalized emails
Per OGNI giornalista nella lista, generare un'email personalizzata.

**Struttura email**:
```
Subject: [max 60 char, specifico sul report, NON generico]

[Saluto personalizzato — nome se disponibile, "Gentile redazione" se REDAZIONE]

[1-2 frasi: perché scrivo + cosa è il report. Se hanno già ricevuto nostri report, referenziare.]

[1 frase: perché è rilevante PER LORO — collegare ai topic che coprono o alla loro testata]

[CTA: cosa vuoi che facciano — "Le invio il report completo?" / "Sarebbe interessata a ricevere i dati?"]

[Firma standard Papernest]
```

**Regole email**:
- Lingua: IT → italiano, ES → spagnolo, FR → francese
- Max 150 parole
- Tono: professionale ma non freddo, diretto, zero marketing-speak
- Se il giornalista ha ricevuto report prima → "Come per il report su [X] che le abbiamo inviato..."
- Se è la prima volta → non fingere familiarità, essere diretti
- Se REDAZIONE → tono più istituzionale, nessun "Le scrivo perché lei si occupa di..."
- Subject diverso per ogni email (non tutti uguali)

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
  total: 42,
  results: [
    {
      tier: "high",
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
      email_body: "Gentile Marco,\n\nle scrivo per condividere...",
      is_generic_contact: false,
      reports_previously_sent: ["Superbonus", "PUN"],
      topics_matched: ["Renewable Energy", "Energia"]
    }
  ]
};
```

**B) Riepilogo nel transcript**:
```
## Outreach List: [argomento]
Mercato: [X] | Giornalisti: [N] | Generato: [data]

### Alta Rilevanza (N)
| # | Publisher | Giornalista | DR | Email | Perché |
|---|-----------|-------------|-----|-------|--------|

[Per i top 5, mostrare anche l'email generata nel transcript]

### Media Rilevanza (N)
[tabella compatta]

### Da Valutare (N)
[lista compatta]
```

## Output
- `dashboard/planner_results.js` — file JS con lista + email personalizzate
- Riepilogo inline con tabelle tier + anteprima email top 5

## Output Contract
La skill ricevente (dashboard) valida:
- `window.PLANNER_RESULTS` è definito
- `results` è array con almeno 1 elemento
- Ogni risultato ha: `tier`, `score`, `reason`, `email`, `publisher`, `market`, `email_subject`, `email_body`

## QA Gates
- [ ] SOLO giornalisti con email valida
- [ ] Topic espansi semanticamente (non keyword match)
- [ ] Ogni giornalista ha "Perché" specifico + email personalizzata
- [ ] I tier sono differenziati
- [ ] Le email sono nella lingua corretta del mercato
- [ ] Le email per REDAZIONE hanno tono diverso da quelle personali
- [ ] Le email referenziano i topic del giornalista e/o lo storico
- [ ] Nessuna email è copia di un'altra (subject e body unici)
- [ ] Max 150 parole per email
- [ ] Il file planner_results.js è valido JS
- [ ] Se schema decisionale esiste, è stato applicato
