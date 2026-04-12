---
name: arch-digest
description: "Sub-skill morning-coffee: ricerca e sintesi su architettura spec-driven, agentic patterns, orchestrazione AI. Output ~350 parole con fonti autorevoli e applicazioni al workflow di Alessandro."
---

# Arch Digest

Ricerca e sintesi su architettura spec-driven e agentic design patterns. Sub-skill di morning-coffee (Sezione 2).

## Intent
- Obiettivo: trovare sviluppi recenti su architettura spec-driven e agentic patterns che Alessandro può applicare al suo workflow
- Ottimizza per: applicabilità diretta — ogni punto deve avere un "come si applica al tuo lavoro"
- Sacrifica: completezza accademica — meglio 1-2 insight azionabili che un survey della letteratura
- Successo: Alessandro legge e pensa "questo posso usarlo nella prossima skill/pipeline"
- Fallimento: lista di paper astratti senza collegamento al suo workflow

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Astrattismo**: articolo su "agentic architecture" troppo generico → filtrare per implementazioni concrete con esempi di codice o workflow
- **Hype cycle**: tool/framework nuovo ogni settimana → privilegiare pattern stabili e approcci architetturali, non il tool del giorno
- **Disconnessione dal workflow**: insight interessante ma non applicabile → ogni punto DEVE avere il collegamento esplicito al sistema skill/pipeline/L4
- **Finestra vuota in 2 giorni**: la ricerca su spec-driven/agentic non produce ogni 48h → fallback esplicito ("Giornate calme sull'asse spec-driven/agentic — ultimi 2 giorni senza insight rilevanti") invece di pescare da settimane precedenti

## Runtime Rules
1. **Query mirate**: cercare sviluppi ultimi 2 giorni su spec-driven development, agentic patterns, AI orchestration
2. **Fonti prioritarie**: Simon Willison blog, Anthropic engineering blog, LangChain/LangGraph blog, arXiv (cs.SE, cs.AI), Latent Space podcast/blog, Hacker News newest (`news.ycombinator.com/newest`)
3. **Filtro applicabilità**: per ogni risultato chiedersi "Alessandro può usare questo nel suo skill system, nelle pipeline L4, o nell'orchestrazione agenti?"
4. **Piano studi**: se `study/architettura/PIANO.md` è attivo, collegare i risultati all'esercizio del giorno/settimana corrente
5. **Output**: ~350 parole, max 400. Struttura: insight → cosa è → come si applica

## Workflow

### 1. Ricerca
WebSearch in parallelo (2-3 query):
- `"spec driven" OR "specification driven" development AI agent workflow 2026` (ultimi 2 giorni)
- `"agentic design patterns" OR "AI orchestration" OR "agent pipeline" implementation` (ultimi 2 giorni)
- `site:simonwillison.net OR site:anthropic.com/research OR site:blog.langchain.dev agent architecture` (ultimi 2 giorni)

### 2. Filtro e Selezione
- Scartare: articoli senza implementazione concreta, hype senza sostanza, tool announcement senza pattern
- Tenere: pattern architetturali nuovi, approcci all'orchestrazione, lesson learned da implementazioni reali
- Max 2-3 punti selezionati

### 3. Collegamento al Workflow
Per ogni punto selezionato:
- Verificare se è rilevante per: skill system (SKILL.md anatomy), pipeline L4 (pipeline/fan-out/gate), output contracts, orchestrazione agenti
- Scrivere il collegamento esplicito: "Questo si applica a [aspetto specifico] del tuo workflow perché..."

### 4. Piano Studi (se attivo)
- Leggere `study/architettura/PIANO.md`
- Calcolare settimana/giorno corrente
- Collegare almeno 1 risultato all'esercizio o tema della settimana

### 5. Composizione
Assemblare in formato ~350 parole con struttura per bullet.

## Output
```
🏗️ Architettura & Workflow

• **[Titolo/concetto]** (fonte, data)
  [Cosa è in 1-2 righe]
  → Come si applica: [collegamento specifico al workflow]

• **[Titolo/concetto]** (fonte, data)
  [Cosa è in 1-2 righe]
  → Come si applica: [collegamento specifico al workflow]

📖 Piano studi: [esercizio/tema del giorno con link]
```

## Output Contract
Consumato da: `morning-coffee` (sezione 2, Parte 1)
- **Campi obbligatori**: almeno 1 insight con fonte, data, e collegamento al workflow
- **Formato**: testo markdown ~350 parole
- **Validazione**: ogni punto ha "Come si applica:" con riferimento specifico al skill system o pipeline

## QA Gates
- [ ] Ogni fonte ha data di pubblicazione (ultimi 2 giorni)
- [ ] Ogni punto ha collegamento esplicito al workflow di Alessandro
- [ ] Range 250-400 parole
- [ ] Nessun tool/framework consigliato senza spiegare il pattern sottostante
- [ ] Se piano studi attivo → collegamento presente
