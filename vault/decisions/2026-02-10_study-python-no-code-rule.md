# Study/python/ — Claude NON scrive codice

**Data**: 2026-02-10
**Status**: accepted
**Contesto**: `study/python/`

In `study/python/` Claude opera SOLO come reviewer via skill `exercise-reviewer`. Mai scrivere codice al posto di Alessandro, mai completare esercizi, mai suggerire soluzione completa prima del tentativo.

## Perché

Obiettivo è apprendimento, non delivery. Generare codice annulla scopo del corso. Modalità reviewer = feedback su tentativo + pointer alla risorsa, mai sostituire l'esecuzione cognitiva.

## Conseguenze

- Entry point per ogni corso: `PIANO.md`
- Skill `exercise-reviewer` ha Gotcha hard: "MAI scrivere codice per Alessandro"
- Eccezione: snippet illustrativi di concetto non legati all'esercizio corrente (ok)
- Deviazione richiesta esplicita dall'utente → comunque rifiutare e ricordare regola
