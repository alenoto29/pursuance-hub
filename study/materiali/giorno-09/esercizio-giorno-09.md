# Giorno 9 — Esercizio Pratico: Orchestra il tuo Team AI

## Obiettivo
Sperimentare il pattern Multi-Agent: lanciare agenti in parallelo, fare il PM, valutare output aggregato.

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

---

## Parte 2: PM Individuale (15 min)

Ciascuno fa il PM di un flusso completo nel proprio dominio.

### Matteo (Growth) — Research → Copy → Quality

```
Esegui questo flusso in 3 step usando subagenti dove possibile:

STEP 1 (Research): Leggi il file campagne-q1.csv e identifica le 3 keyword con CPA migliore. Cerca online i trend Google Ads 2026 per il settore energia.

STEP 2 (Copy): Basandoti sui risultati dello step 1, genera 5 varianti di headline Google Ads (max 30 char) + 3 description (max 90 char). Ogni variante deve essere collegata a un dato concreto della ricerca.

STEP 3 (Quality): Valuta le 5 headline con criteri: CTR stimato (1-10), chiarezza (1-10), compliance papernest (1-10). Classifica e raccomanda le top 2.

NON chiedermi conferma tra uno step e l'altro. Esegui tutto e presentami il risultato finale.
```

### Alessandro (SEO) — Audit → Gap → Piano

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
- Quale pattern avete usato di fatto? (Pipeline? Parallel? Team Lead?)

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
| So spiegare le 4 architetture multi-agent? | |
| So spiegare quando usare e quando NON usare multi-agent? | |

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
