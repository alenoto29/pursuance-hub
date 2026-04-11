# Giorno 9 — Esercizio Pratico: Orchestra il tuo Team AI

## Obiettivo
Sperimentare i 3 pattern di orchestrazione L4: Pipeline, Fan-out e Gate. Capire quando usare ciascuno, come strutturare Output Contract tra skill, e quando delegare a subagent.

---

## Teoria: i 3 Pattern di Orchestrazione L4

### Pattern 1 — Pipeline (sequenziale con checkpoint)

```
Skill 1 → .tmp/output_1 → [approvazione] → Skill 2 → .tmp/output_2 → Skill 3 → output/
```

Ogni fase dipende dall'output della precedente. Checkpoint in `.tmp/` con schema fisso — al restart, si riparte dalla fase fallita.

**Quando:** dipendenze sequenziali tra fasi.

### Pattern 2 — Fan-out (parallelo → merge)

```
Input → [classificazione] → Sub-skill A ─┐
                           → Sub-skill B ─┼→ Merge → output/
                           → Sub-skill C ─┘
```

N analisi indipendenti, merge finale. Le sub-skill NON condividono stato. Validare che tutti i `.tmp/` esistano prima del merge.

**Quando:** analisi indipendenti sullo stesso input.

### Pattern 3 — Gate (sequenziale con approvazione umana)

```
Skill A → Output → [review umana + approvazione] → Skill B → Output
```

L'output di A richiede giudizio umano prima di passare a B. DEVE avere un Output Contract tra le skill.

**Quando:** serve giudizio umano tra le fasi.

### Tabella decisionale

| Domanda | Pattern |
|---|---|
| Ogni fase dipende dalla precedente? | Pipeline |
| N analisi indipendenti sullo stesso input? | Fan-out |
| Serve giudizio umano tra le fasi? | Gate |

### Output Contract

Quando una skill produce output consumato da un'altra skill, serve un contratto:
- **Campi obbligatori** che la skill successiva si aspetta
- **Formato esatto** (JSON/CSV/Markdown con sezioni fisse)
- **Esempio minimo valido**
- La skill ricevente valida il contratto PRIMA di partire. Campo mancante → STOP.

### Subagent

Per pipeline > 5 step o task pesanti in contesto, usare subagent freschi (Agent tool) per i singoli step. Ogni subagent riceve solo il contesto necessario (SKILL.md + input dello step), non l'intera conversazione. Il parent orchestra: legge output di uno step, lo passa come input al successivo. Vantaggi: contesto pulito per step, meno errori da accumulo.

**Checkpoint anti-fatigue:** per pipeline > 5 step, aggiungere un checkpoint di riepilogo a meta pipeline che elenca: decisioni chiave prese, dati modificati, warning.

---

## Parte 1: Esercizio Congiunto (10 min)

Insieme, date a Claude Code questo prompt e osservate cosa succede:

```
Voglio un'analisi del mercato energia Italia per papernest.

Lancia questi agenti IN PARALLELO:
1. Un agente che ricerca online i trend del mercato energia Italia Q1 2026 (prezzi, normative, comportamento consumatori)
2. Un agente che analizza le landing page dei 3 competitor principali: segugio.it, facile.it, selectra.net (struttura pagina, offerte, CTA)

Quando entrambi hanno finito, aggrega i risultati in un report con:
- 3 trend principali del mercato
- Confronto competitor (tabella)
- 3 opportunita concrete per papernest
- Next steps prioritizzati
```

**Osservate insieme:**
- [ ] Claude ha lanciato 2 agenti separati?
- [ ] Hanno lavorato in parallelo?
- [ ] L'output aggregato e coerente?
- [ ] Quanto tempo ha impiegato vs farlo sequenzialmente?

> **Nota pattern:** Questo e il pattern **Fan-out**: analisi indipendenti in parallelo, poi merge. E uno dei 3 pattern di orchestrazione L4. Gli agenti non condividono stato — lavorano sullo stesso input ma producono output separati, che vengono poi aggregati nel report finale.

---

## Parte 2: PM Individuale (15 min)

Ciascuno fa il PM di un flusso completo nel proprio dominio.

### Matteo (Growth) — Research → Copy → Quality [Pattern: Pipeline]

Flusso sequenziale: ogni step dipende dall'output del precedente. L'Output Contract tra step e implicito nel prompt (step 2 usa i dati di step 1, step 3 valuta l'output di step 2).

```
Esegui questo flusso in 3 step usando subagenti dove possibile:

STEP 1 (Research): Leggi il file campagne-q1.csv e identifica le 3 keyword con CPA migliore. Cerca online i trend Google Ads 2026 per il settore energia.

STEP 2 (Copy): Basandoti sui risultati dello step 1, genera 5 varianti di headline Google Ads (max 30 char) + 3 description (max 90 char). Ogni variante deve essere collegata a un dato concreto della ricerca.

STEP 3 (Quality): Valuta le 5 headline con criteri: CTR stimato (1-10), chiarezza (1-10), compliance papernest (1-10). Classifica e raccomanda le top 2.

NON chiedermi conferma tra uno step e l'altro. Esegui tutto e presentami il risultato finale.
```

### Alessandro (SEO) — Audit → Gap → Piano [Pattern: Pipeline + Fan-out]

Step 1 e 2 possono girare in parallelo (Fan-out: analisi indipendenti sullo stesso dominio), poi step 3 fa il merge e produce il piano (Pipeline: dipende dagli output precedenti).

```
Esegui questo flusso in 3 step usando subagenti dove possibile:

STEP 1 (Audit): Analizza la struttura della cartella corrente e identifica tutti i file HTML. Per ciascuno, elenca: title tag, H1, meta description, numero di heading H2/H3.

STEP 2 (Gap): Cerca online come sono strutturate le pagine "offerte luce" dei top 3 competitor (segugio.it, facile.it, selectra.net). Confronta con la struttura dei nostri file.

STEP 3 (Piano): Basandoti sull'audit e la gap analysis, crea un piano di 5 azioni prioritizzate: per ciascuna indica impatto (1-5), effort (1-5), e deadline suggerita.

NON chiedermi conferma tra uno step e l'altro. Esegui tutto e presentami il risultato finale.
```

**Regola importante:** NON intervenire durante l'esecuzione. Valuta SOLO alla fine.

---

## Parte 3: Confronto e Debrief (5 min)

- Chi ha orchestrato meglio? Perche?
- Le istruzioni agli agenti erano sufficientemente chiare?
- Cosa cambieresti nel brief per ottenere output migliore?
- **Quale dei 3 pattern di orchestrazione L4 avete usato? (Pipeline, Fan-out, Gate)**
- Se doveste aggiungere un gate umano al vostro flusso, dove lo mettereste e perche?
- Avreste potuto definire un Output Contract esplicito tra gli step? Cosa ci mettereste?

---

## Auto-correzione

```
Valuta criticamente l'esercizio che ho appena completato.

CRITERI DI VALUTAZIONE:
- Completezza: tutti i requisiti sono stati soddisfatti? (1-10)
- Qualita prompt/spec: le istruzioni che ho dato erano chiare e complete? (1-10)
- Autonomia: ho lasciato fare l'AI o ho micro-gestito? (1-10)
- Output: il risultato finale e utilizzabile nel mondo reale? (1-10)

Per ogni criterio con punteggio < 7, suggerisci come migliorare.
Punteggio totale: somma / 40.
```

---

## Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| Ho lanciato almeno 2 agenti/subagenti? | |
| NON sono intervenuto durante l'esecuzione? | |
| L'output aggregato e coerente e utilizzabile? | |
| So spiegare i 3 pattern di orchestrazione L4 (Pipeline, Fan-out, Gate) e quando usare ciascuno? | |
| So spiegare quando usare e quando NON usare multi-agent? | |
| So spiegare cos'e un Output Contract e perche serve? | |
| So spiegare quando usare subagent e il concetto di checkpoint anti-fatigue? | |

---

## Progressi

```markdown
## Giorno 9 — [data di oggi]
**Esercizio**: Multi-Agent Orchestration
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
