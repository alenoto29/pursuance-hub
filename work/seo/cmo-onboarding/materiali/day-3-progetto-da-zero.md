# Day 3 — Creare un progetto da zero

Sessione hands-on: 60 minuti. Obiettivo: alla fine della sessione, hai creato un progetto funzionante con CLAUDE.md, contesto, e la prima skill.

---

## Il processo in 4 fasi

```
1. Definisci il problema         →  Cosa devo risolvere?
2. Imposta il progetto           →  CLAUDE.md + struttura cartella
3. Crea la prima skill           →  Una "ricetta" per il task principale
4. Esegui e migliora             →  Test → errore → Gotcha → fix
```

---

## Fase 1 — Definisci il problema (10 min)

Prima di toccare qualsiasi tool, rispondi a queste domande:

1. **Quale problema di business sto risolvendo?**
   - Non "voglio usare l'AI" — ma "questo task mi costa X ore/settimana e l'output e inconsistente"

2. **Cosa produce questo progetto?**
   - Report? HTML? Excel? Presentazione? Email?
   - Formato esatto dell'output finale

3. **Quali dati servono?**
   - File interni (CSV, Excel, documenti)
   - Fonti esterne (API, siti web, database)
   - Conoscenza di dominio (regole di business, vincoli legali)

4. **Chi consuma l'output?**
   - Io stesso? Il team? Il management? I clienti?
   - Questo determina il livello di finitura richiesto

5. **Quanto spesso lo faccio?**
   - Una tantum → non serve una skill, basta un prompt
   - Settimanale/mensile → serve una skill
   - Quotidiano → serve una pipeline

---

## Fase 2 — Imposta il progetto (15 min)

### Struttura cartella

```
work/seo/nome-progetto/
├── CLAUDE.md              ← Obbligatorio: il manuale del progetto
├── input/                 ← Dati di partenza
├── output/                ← Risultati finali
├── skills/                ← Ricette per task ricorrenti (opzionale all'inizio)
└── .tmp/                  ← File temporanei tra step (opzionale)
```

### CLAUDE.md — il template

Creare il file `CLAUDE.md` nella root del progetto:

```markdown
# CLAUDE.md

## Cos'e questo progetto
[1-2 frasi: quale problema risolve e per chi]

## Obiettivo
[Output finale atteso — formato e destinatario]

## Input disponibili
[Lista dei file/dati di partenza con breve descrizione]
- `input/file1.csv` — [cosa contiene]
- `input/file2.xlsx` — [cosa contiene]

## Vincoli
[Regole non negoziabili — cose che l'AI NON deve fare]
- [es. "Non inventare dati — usare solo le fonti elencate"]
- [es. "Output in italiano, tono formale"]
- [es. "Massimo 500 parole per sezione"]

## Workflow
[Come si lavora su questo progetto — step principali]
1. [Step 1]
2. [Step 2]
3. [Step 3]

## Stato attuale
[A che punto siamo — aggiornare a ogni sessione]
```

### Consiglio: parti scarno, arricchisci dopo

Il CLAUDE.md non deve essere perfetto al primo tentativo. Parti con le informazioni essenziali. Dopo 2-3 sessioni di lavoro, avrai scoperto quali vincoli mancano e quali regole aggiungere.

---

## Fase 3 — Crea la prima skill (20 min)

### Quando serve una skill

Una skill serve quando:
- Il task si ripete (piu di 2 volte)
- L'output deve essere consistente ogni volta
- Ci sono regole specifiche da rispettare
- Vuoi che qualcun altro (o il te stesso futuro) possa eseguirlo

### Template SKILL.md minimo

Creare `skills/nome-skill/SKILL.md`:

```markdown
---
name: nome-skill
description: "Cosa fa questa skill e quando attivarla. Max 300 caratteri."
---

# Nome Skill

Frase singola: cosa fa questa skill.

## Intent
- Obiettivo: [cosa deve produrre — misurabile]
- Successo: [come sai che ha funzionato]
- Fallimento: [come sai che non ha funzionato]

## Gotchas
Da popolare dopo 3-5 usi reali.

## Runtime Rules
1. [Regola non negoziabile 1]
2. [Regola non negoziabile 2]
3. [Max 8 regole — specifiche, non generiche]

## Input
- [Cosa serve per partire — file, dati, contesto]

## Workflow
1. [Step 1 — cosa fare]
2. [Step 2 — cosa fare]
3. [Step di validazione — controllare l'output prima di consegnare]

## Output
- [Cosa produce — formato esatto]

## QA Gates
- [ ] [Controllo 1 — misurabile]
- [ ] [Controllo 2 — misurabile]
```

### Le regole d'oro per le skill

1. **Intent prima di tutto** — se non sai misurare il successo, non puoi scrivere la skill
2. **Regole specifiche** — "Dati solo dal file ARERA" batte "Usa fonti affidabili"
3. **Gotchas vuote all'inizio** — si riempiono con l'uso, non con le ipotesi
4. **Max 150 righe** — se superi, splitta in skill + file companion
5. **Test dall'output** — verifica il risultato, non se ha seguito gli step

---

## Fase 4 — Esegui e migliora (15 min)

### Primo test

1. Apri il progetto (in Cowork carica il CLAUDE.md, in Code naviga nella cartella)
2. Chiedi a Claude di eseguire la skill
3. Valuta l'output: soddisfa l'intent? Rispetta i vincoli?

### Il ciclo di miglioramento

```
Esecuzione → Output → Valutazione
    ↑                      ↓
    ←── Gotcha + fix ←── Errore trovato
```

Quando trovi un errore:
1. **Documenta** — aggiungi una Gotcha nella skill con: cosa e successo, perche, come evitarlo
2. **Fix** — modifica la skill per prevenire quell'errore
3. **Testa** — riesegui e verifica che non si ripeta
4. **Committa insieme** — Gotcha update + fix nello stesso commit

### Dopo 3-5 usi

La skill si stabilizza. Le Gotchas coprono i casi piu comuni. Le Runtime Rules sono calibrate. L'output e consistente.

A quel punto, chiunque puo eseguirla e ottenere lo stesso risultato.

---

## Esempio pratico: progetto con n8n + Claude

### Scenario
Creare workflow automatizzati per creative/funnel con n8n, usando Claude per generare e ottimizzare i contenuti.

### Setup

```
work/seo/nome-progetto/
├── CLAUDE.md
├── input/
│   └── brief.md              ← Brief del progetto/campagna
├── output/
│   └── (contenuti generati)
├── skills/
│   └── content-generator/
│       └── SKILL.md           ← Skill per generare contenuti dal brief
└── n8n/
    └── workflow.json          ← Export del workflow n8n
```

### CLAUDE.md per questo tipo di progetto

```markdown
# CLAUDE.md

## Cos'e questo progetto
Generazione automatizzata di contenuti per [campagna/funnel] tramite n8n + Claude.

## Obiettivo
Produrre [tipo contenuto] a partire da un brief, con workflow n8n per automazione.

## Input
- `input/brief.md` — Brief con obiettivi, target, vincoli, tono
- Dati dal CRM/database (via n8n webhook)

## Vincoli
- Tono: [definire]
- Lunghezza: [definire]
- Non inventare dati — solo quelli dal brief
- Output pronto per [destinazione: email, landing, social]

## Workflow
1. Preparare il brief in `input/brief.md`
2. Claude genera il contenuto seguendo la skill
3. n8n orchestra: trigger → Claude API → output → distribuzione

## Integrazione n8n
- Webhook trigger: [URL]
- Claude node: usa il CLAUDE.md come system prompt
- Output node: [dove va il risultato]
```

---

## Checklist di fine sessione

- [ ] Cartella progetto creata con struttura corretta
- [ ] CLAUDE.md scritto con: obiettivo, input, vincoli, workflow
- [ ] Almeno una skill creata (anche minima)
- [ ] Primo test eseguito
- [ ] Primo errore documentato come Gotcha (se ce n'e stato uno)
- [ ] Capito il ciclo: esecuzione → errore → Gotcha → fix
