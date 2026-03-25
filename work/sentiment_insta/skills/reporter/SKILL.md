---
name: reporter
description: "Genera pain points summary, verbatim selection e creative briefs dai dati sentiment analizzati. Input: analyzed_comments.csv. Output: 3 file in insights/. Attivare dopo l'analisi sentiment o quando l'utente dice 'genera report', 'brief creativo', 'dammi gli insight', 'verbatim'."
---

# Insight Reporter — Creative Briefs per Ads Mutuelle

Aggrega i dati sentiment e produce tre deliverable azionabili: pain point summary, selezione verbatim, e creative briefs per il team ads.

## Intent

- **Obiettivo:** produrre 3 file in `insights/` che un team creativo possa usare direttamente per creare ads Meta, senza bisogno di tornare ai dati grezzi
- **Ottimizza per:** azionabilità — ogni insight deve suggerire un'azione creativa concreta
- **Sacrifica:** completezza accademica — meglio 5 insight forti che 15 osservazioni generiche
- **Successo:** il team creativo legge i brief e produce ads in <1 ora senza domande aggiuntive
- **Fallimento:** gli insight sono generici ("il sentiment è prevalentemente negativo"), i verbatim non sono rappresentativi, i brief richiedono rielaborazione

## Gotchas
- **Verbatim cherry-picking**: selezionare solo i commenti piu estremi distorce il quadro. I verbatim devono essere rappresentativi del cluster, non gli outlier.
- **Brief troppo astratti**: "fai leva sulla frustrazione" non e un brief creativo. Servono: headline proposta, angolo specifico, emotion target, CTA suggerita.
- **Lingua mista nel report**: report in italiano, verbatim in francese, headline ads in francese. Non mischiarli — sezioni separate e chiare.

## Runtime Rules

1. `analyzed_comments.csv` è l'unica fonte dati — mai inventare o interpolare
2. Report e briefs in **italiano** — verbatim restano in **francese**
3. Ogni affermazione deve avere un dato a supporto (volume, %, intensità)
4. I commenti nei report sono **anonimizzati** — nessun username
5. Le headline proposte nei brief sono in **francese** (lingua target ads)
6. Se un tema ha < 5 commenti, non includerlo nei top pain point
7. Ordinare sempre per frequenza × intensità media (non solo frequenza)
8. Max 5 brief creativi — forzare la prioritizzazione

## Test Prompt

### Test 1 — Output completo
"Genera tutti i report e brief."
Verifica: esistono `pain_points_summary.md`, `verbatim_selection.csv`, `creative_briefs.md` in `insights/`. Ogni file è completo e coerente con i dati.

### Test 2 — Rigenera singolo brief
"Aggiorna il brief per REMBOURSEMENT."
Verifica: solo la sezione REMBOURSEMENT in `creative_briefs.md` viene aggiornata, il resto resta invariato.

### Test 3 — Pochi dati
"Genera report con solo 50 commenti analizzati."
Verifica: report generato con warning "campione ridotto", top pain point adattati al volume disponibile.

## Input

- **File:** `processed_data/analyzed_comments.csv`
- **Colonne richieste:** `comment_id`, `text_original`, `text_clean`, `post_url`, `source_account`, `sentiment`, `tema`, `sottotema`, `pain_point`, `intensita_emotiva`, `verbatim_notevole`, `usabile_in_ads`
- Se il file non esiste: errore "Eseguire prima l'analisi sentiment."
- Se colonne mancanti: errore specifico per colonna

## Workflow

### Step 1 — Caricamento e calcolo metriche

1. Caricare `analyzed_comments.csv`
2. Calcolare metriche aggregate:
   - Distribuzione sentiment globale (% e conteggi)
   - Distribuzione per tema (% e conteggi)
   - Intensità media per tema
   - Score composito per tema: `frequenza_normalizzata * 0.6 + intensita_media_normalizzata * 0.4`
   - Distribuzione per account
3. Identificare top 10 pain point per score composito (solo temi con >= 5 commenti)
4. Estrarre verbatim con `verbatim_notevole: true`
5. Estrarre commenti con `usabile_in_ads: true`

### Step 2 — Pain Points Summary (`insights/pain_points_summary.md`)

Struttura:

```markdown
# Pain Points — Mutuelle France | Sentiment Analysis

## Executive Summary
[Max 5 righe: il quadro generale. Quanti commenti, quanti negativi, i 3 pain point dominanti, il trend più significativo]

## Metodologia
- Commenti analizzati: N
- Post Instagram analizzati: N
- Account monitorati: [lista]
- Distribuzione sentiment: positivo X%, negativo Y%, neutro Z%, misto W%

## Top 10 Pain Point

### 1. [TEMA] — [Titolo descrittivo]
- **Volume:** X commenti (Y% del totale negativo/misto)
- **Intensità media:** Z/5
- **Score:** W
- **Sottotemi ricorrenti:** [lista]
- **Verbatim rappresentativi:**
  > "[citazione in francese]"
  > "[citazione in francese]"
- **Insight:** [cosa significa questo per il business]

[... ripetere per top 10]

## Trend per Account
[Tabella: account | tema dominante | sentiment prevalente | commenti analizzati]

## Segnali Deboli
[Temi emergenti con volume basso ma intensità alta — potenziali trend futuri]
```

### Step 3 — Verbatim Selection (`insights/verbatim_selection.csv`)

1. Filtrare commenti con `verbatim_notevole: true`
2. Se > 100: prendere i top 100 per intensità
3. Se < 50: abbassare la soglia e includere anche commenti con intensità >= 3

Schema CSV:

| Colonna | Descrizione |
|---------|-------------|
| `text_original` | Testo originale in francese |
| `tema` | Tema codificato |
| `sottotema` | Descrizione specifica |
| `sentiment` | Classificazione sentiment |
| `intensita_emotiva` | 1-5 |
| `pain_point` | Descrizione in italiano |
| `post_url` | URL del post originale |
| `platform` | Instagram |
| `source_account` | Account del post |
| `usabile_in_ads` | true/false |

Ordinati per `intensita_emotiva` decrescente, poi per `tema`.

### Step 4 — Creative Briefs (`insights/creative_briefs.md`)

Per i top 5 pain point (per score composito), generare un brief creativo:

```markdown
# Creative Briefs — Ads Meta Mutuelle

> Generato da sentiment analysis su N commenti da X post Meta.
> Ogni brief è basato su dati reali dei consumatori francesi.

---

## Pain Point 1: [TEMA — titolo]

**Volume:** X commenti (Y% del totale negativo)
**Intensità media:** Z/5
**Piattaforma:** Instagram

**Insight chiave:** [Cosa vogliono davvero gli utenti — la frustrazione sotto la frustrazione]

**Angolo creativo suggerito:** [Come fare leva su questo pain point in modo empatico, non aggressivo]

**Esempio copy headline (FR):**
1. "[Headline 1]"
2. "[Headline 2]"
3. "[Headline 3]"

**Verbatim di riferimento:**
> "[Citazione 1 in francese]"
> "[Citazione 2 in francese]"
> "[Citazione 3 in francese]"

**Formato ad consigliato:** [es. Video testimonial, Carosello prima/dopo, Statico con verbatim, Story interattiva]

**Targeting suggerito:** [es. 25-45 anni, urbani, ricerca attiva mutuelle]

---

[... ripetere per top 5]
```

### Step 5 — Validazione finale

- [ ] `pain_points_summary.md`: ogni pain point ha dati a supporto, no frasi generiche
- [ ] `verbatim_selection.csv`: 50-100 righe, tutti i campi compilati, encoding UTF-8
- [ ] `creative_briefs.md`: 5 brief completi, headline in francese, insight specifici
- [ ] Nessun username esposto in nessun file
- [ ] Coerenza numeri tra i 3 file (stessi conteggi, stesse %)

## Output

| File | Formato | Descrizione |
|------|---------|-------------|
| `insights/pain_points_summary.md` | Markdown | Executive summary + top 10 pain point con dati |
| `insights/verbatim_selection.csv` | CSV UTF-8 | 50-100 verbatim selezionati, ordinati per intensità |
| `insights/creative_briefs.md` | Markdown | 5 brief creativi per ads Meta con headline FR |

## Failure Modes

| Scenario | Comportamento |
|----------|--------------|
| `analyzed_comments.csv` non trovato | Errore: "Eseguire prima l'analisi sentiment" — stop |
| < 50 commenti analizzati | Warning "campione ridotto", generare comunque con nota |
| Nessun commento negativo/misto | Warning: "Nessun pain point identificato", generare report con soli dati positivi/neutri |
| Colonne mancanti | Errore specifico, stop |
| Tema con < 5 commenti | Escluso dai top pain point, menzionato in "Segnali Deboli" |
| `insights/` non esiste | Creare automaticamente |

## QA Gates

- Ogni pain point ha: volume, intensità, almeno 1 verbatim
- Le % sommano a ~100% (tolleranza ±1% arrotondamento)
- I verbatim nel CSV corrispondono a commenti reali in `analyzed_comments.csv`
- Le headline nei brief sono in francese grammaticalmente corretto
- Nessun username in nessun output
