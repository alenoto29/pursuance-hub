# CLAUDE.md — Universal Page Checker

Istruzioni operative per agenti AI (Claude Code, Antigravity, Codex) per l'audit delle pagine papernest.it.

## Core Workflow

Questa skill implementa l'audit universale definito in `Altro/controllo pagine generico.md`. L'audit si basa su **6 pilastri fondamentali**:

1. **Fact Checking (Pillar 1)**: Validazione chirurgica di ogni dato tecnico, prezzo, orario e numero di telefono. Priorità assoluta a fonti 2026/2025.
2. **Italiano & Sintassi (Pillar 2)**: Analisi profonda basata su `references/italian-exemplars.md` e `references/italian-patterns.md`. Evitare costrutti tradotti e frasi involute.
3. **Controllo AI (Pillar 3)**: Detection di "AI slop" tramite `references/spam-ai-detection.md`. Penalizzare Title Case eccessivo negli H2 e strutture a due punti (Topic: Spiegazione).
4. **Analisi SEO (Pillar 4)**: Audit link interni. Anchor text devono essere descrittive. 
   - *Eccezione:* "Leggi l'articolo" è ammesso SOLO nella sezione articoli correlati.
5. **Leggibilità (Pillar 5)**: Calcolo indice Gulpease tramite `Script pyton/compute_gulpease.py`. Target: 55-70.
6. **UX Mobile (Pillar 6)**: Verifica tabelle (devono avere wrapper `table-container__wrapper`) e prevenzione "wall of text".
   - *Nota:* L'assenza di `ppn-cta-block-double` NON è considerata errore.

## Struttura del Repository

```
page-checker/
|-- Altro/
|   |-- controllo pagine generico.md  <- Skill principale (Protocollo 6 Pilastri)
|   |-- CLAUDE (1).md                 <- Questo file
|-- Script pyton/
|   |-- compute_gulpease.py           <- Calcolo leggibilità
|   |-- score_headings.py             <- Scoring AI/Spam per H1/H2
|   |-- preprocess_link_pool.py       <- Gestione link_pool.json
|-- references/
|   |-- spam-ai-detection.md          <- Whitelist/Blacklist pattern AI
|   |-- italian-exemplars.md          <- Benchmark testi gold standard
|   |-- italian-patterns.md           <- Regole grammaticali/sintattiche
|   |-- internal-linking-rules.md     <- Regole per anchor text e link
|   |-- link_pool.json                <- Database pagine interne
|-- scratch/
|   |-- parse_html.js                 <- Utility core per estrazione dati e check tecnici
|-- URL da check/                     <- Contiene i file HTML/TXT da analizzare
```

## Guida Operativa

1. **Inizio Audit**: Fetcha l'HTML o leggi il file da `URL da check/`.
2. **Parsing Tecnico**: Esegui `node scratch/parse_html.js [FILE]` per estrarre meta info, headings, link e componenti.
3. **Scoring Headings**: Estrai gli H2 e passali a `Script pyton/score_headings.py` per validare il Pillar 3.
4. **Fact Checking**: Usa `search_web` per validare i dati di contatto e le procedure descritte.
5. **Gulpease**: Estrai il testo pulito e usa `Script pyton/compute_gulpease.py` per il Pillar 5.
6. **Report Finale**: Genera un walkthrough artifact asciutto e tecnico. Elenca i bug (Critico/Medio/Basso) e le soluzioni concrete.

## Regole d'Oro
- **No Complacency**: Se una sezione sembra perfetta, esegui un secondo check più approfondito.
- **No Marketing Talk**: Il tono del report deve essere tecnico e diretto ("Trovato errore X, correggere in Y").
- **H2 Capitalization**: La maiuscola all'inizio dell'H2 è corretta. Il "Title Case" (maiuscola su ogni parola) è errore.
- **Fact-Checking Timeline**: Dare priorità ai dati validi per il **2026**. Se un'offerta è scaduta nel 2024, segnalare come Critico.
