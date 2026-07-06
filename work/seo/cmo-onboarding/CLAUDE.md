# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cos'e questa cartella

Materiali di onboarding per imparare a usare Claude (Cowork e Code) con un approccio strutturato e spec-driven.
Pensata per chi parte da zero o da un uso base di AI e vuole capire come costruire workflow riproducibili.

## Struttura

```
work/seo/cmo-onboarding/
├── CLAUDE.md                              # Questo file
├── materiali/
│   ├── day-2-guida.md                     # Setup interfaccia + walkthrough progetto simulatore
│   ├── day-3-progetto-da-zero.md          # Come creare un progetto nuovo da zero
│   └── framework-comex.md                 # Struttura narrativa per presentazioni executive
└── skills/
    ├── prompt-optimizer/SKILL.md          # Ottimizza prompt vaghi prima di eseguirli
    ├── problem-solver/SKILL.md            # Analisi strutturata di qualsiasi problema
    └── skill-builder/SKILL.md             # Meta-skill per creare nuove skill
```

## Come usare i materiali

1. **Day 2** — Partire da `materiali/day-2-guida.md`: setup interfaccia, primo progetto guidato (simulatore), best practices
2. **Day 3** — Passare a `materiali/day-3-progetto-da-zero.md`: creare un progetto nuovo, impostare CLAUDE.md, definire una skill
3. **Framework COMEX** — Usare `materiali/framework-comex.md` per strutturare presentazioni ai livelli superiori

## Skill incluse

Le 3 skill in `skills/` sono generiche e riutilizzabili in qualsiasi contesto:

- **prompt-optimizer**: da usare PRIMA di ogni richiesta complessa — riduce le iterazioni a zero
- **problem-solver**: per scomporre problemi con rigore, trovare la causa radice, produrre un piano d'azione
- **skill-builder**: per creare nuove skill quando un task diventa ricorrente

## Concetti chiave

### Spec-driven
L'AI non improvvisa — esegue specifiche scritte (SKILL.md). Ogni skill ha: Intent, Gotchas, Runtime Rules, Workflow, QA Gates.

### Contesto persistente
Ogni progetto ha un CLAUDE.md che l'AI legge automaticamente. Non serve rispiegare nulla a ogni sessione.

### Pipeline
Task complessi vengono scomposti in step sequenziali con checkpoint. Se uno step fallisce, si riparte da li, non da zero.

### Quality Gates
L'output viene validato prima della consegna. Se non supera la soglia (es. 90/100), non si consegna.

### Gotchas — feedback loop
Ogni errore viene documentato nella skill. La prossima volta non si ripete. Pattern: `errore → Gotcha → fix → commit`.

## Convenzioni

- Lingua: italiano per comunicazione, inglese per codice e nomi tecnici
- File temporanei in `.tmp/` — non committare
- Commit in inglese, formato: `type: description`
