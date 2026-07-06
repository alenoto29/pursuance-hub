# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cosa è questo repo

Hub centralizzato per progetti di lavoro e automazione con Claude.
Ogni progetto ha la sua cartella con un CLAUDE.md locale — leggerlo SEMPRE prima di operare.

## Struttura

```
work/seo/           → progetti lavorativi
skills/         → skill riutilizzabili (ricette per task ricorrenti)
```

## Architettura: spec-driven

L'AI non improvvisa — esegue specifiche scritte (SKILL.md).

- **Skill = SPEC**: file markdown con struttura fissa → `Intent → Gotchas → Runtime Rules → Workflow → Output → QA Gates`
- **Gotchas**: errori documentati. Pattern: `errore → Gotcha update → fix`. Ogni errore migliora il sistema.
- **Quality Gates**: l'output viene validato prima della consegna. Se non supera la soglia, non si consegna.

### Dove vivono le skill

- Di progetto → `{progetto}/skills/`
- Riutilizzabili → `skills/`

### Skill disponibili

| Skill | Cosa fa | Path |
|---|---|---|
| prompt-optimizer | Ottimizza prompt vaghi prima di eseguirli | `skills/prompt-optimizer/SKILL.md` |
| problem-solver | Analisi strutturata di problemi, causa radice, piano d'azione | `skills/problem-solver/SKILL.md` |
| skill-builder | Crea e migliora nuove skill | `skills/skill-builder/SKILL.md` |

### Orchestrazione L4

Quando un task richiede piu step coordinati, scegliere uno di questi pattern:

**Pipeline** — sequenziale con checkpoint
```
Step 1 → .tmp/output_1 → Step 2 → .tmp/output_2 → Step 3 → output/
```
Quando: ogni fase dipende dall'output della precedente. Se fase N fallisce, si riparte da N.

**Fan-out** — parallelo con merge
```
Input → Analisi A ─┐
      → Analisi B ─┼→ Merge → output/
      → Analisi C ─┘
```
Quando: N analisi indipendenti sullo stesso input, merge finale.

**Gate** — sequenziale con approvazione umana
```
Skill A → Output → [review umana] → Skill B → Output
```
Quando: l'output richiede giudizio umano prima di passare allo step successivo.

## Convenzioni

- Lingua: italiano per comunicazione, inglese per codice e commit
- Commit formato: `type: description`
- File temporanei in `.tmp/` — non committare
- Per ogni progetto: leggere il CLAUDE.md locale prima di operare
