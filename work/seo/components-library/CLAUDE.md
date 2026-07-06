# CLAUDE.md — work/seo/components-library

## Setup per colleghi

1. Clona il repo da GitHub
2. Apri in Antigravity
3. La skill è attiva automaticamente — nessun altro step richiesto

Slash command opzionale (solo Alessandro): crea symlink `~/.claude/skills/component-inserter → work/seo/components-library/skills/component-inserter/`.

## Skill: component-inserter (OBBLIGATORIA per inserimenti)

**Ogni volta** che un messaggio contiene una richiesta di inserimento componente → leggi e segui `skills/component-inserter/SKILL.md` PRIMA di rispondere. Non produrre HTML di componenti senza aver letto la skill.

### Trigger keyword

La skill si attiva se il messaggio contiene UNO di questi:

**Frasi generiche:**
- mettimi
- inserisci componente
- aggiungi componente
- inserisci [nome componente]

**display_name esatti (tutti i 21 componenti):**
- Accordion nativo (details/summary)
- Box callout bordo viola
- Box confronto due colonne
- Box opinione esperto
- Box aiuto informativo (ppn)
- Card notizie 3 colonne
- Card illustrate con pulsante (ppn)
- Card illustrate senza pulsante (ppn)
- Card feature con icona quadrata
- Card metodo a step orizzontali
- Card fornitori con pulsante (ppn)
- Grafici doppi andamento prezzi
- Card offerta con dettaglio prezzi
- Lista top 3 offerte (ppn)
- Podio offerte esagonale (ppn)
- Navigazione anchor link
- Lista passaggi con cerchi numerati
- Lista passaggi stilizzata con numeri
- Tabella comparativa stilizzata
- Tabella colorata per fasce orarie
- Tabella contatti e riferimenti

### Cosa fa la skill

Inserisce un componente dalla libreria (`components/<id>/`) in una pagina papernest.it rispettando il contratto di inserimento: markup byte-identico al donor, testo riformulato solo da brief/pagina, link flaggati, numeri assenti → `[DA COMPILARE]`, `carried_styles` sempre embedded.

Vedi `skills/component-inserter/SKILL.md` per dettagli completi.

## Pipeline libreria

La pipeline di build della libreria è separata dalla skill di inserimento:

```
00_split_export.py      → pages/<slug>.html
01_scan_candidates.py   → candidates_report.md
02_extract_components.py → components/<id>/
04_add_mobile_photos.py → components/<id>/photo_mobile.png
build_library.py        → library.html
```

Vedi `scripts/` per i singoli script.
