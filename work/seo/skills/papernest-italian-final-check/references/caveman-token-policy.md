# Caveman Token Policy

Adattamento Papernest dei principi Caveman per risparmiare token senza ridurre la qualità della revisione italiana.

Non usare lo stile caveman nel testo revisionato, nel report o nelle CTA. La compressione riguarda solo processo, note interne, caricamento reference e risposta chat finale.

## Regola Base

Comprimi il contesto, non la qualità.

- Il testo Papernest finale deve restare naturale, completo e professionale.
- Il report deve restare leggibile e dettagliato quanto serve.
- Le note di lavoro possono essere telegrafiche, con etichette, abbreviazioni e liste compatte.
- Se una compressione rende ambiguo un dato, una modifica o una decisione editoriale, scrivi in modo esteso.

## Flusso Token-Saving

1. Estrai prima il contesto compatto:

   ```bash
   python3 scripts/extract_html_text.py <file.html|url> --compact
   ```

2. Usa il report compatto per:
   - classificare pagina;
   - stimare qualità generale;
   - scegliere reference da aprire;
   - individuare H2 problematici.

3. Genera il report completo solo quando serve riscrivere o verificare:

   ```bash
   python3 scripts/extract_html_text.py <file.html|url> --markdown
   ```

4. Per pagine lunghe, non caricare tutto il report completo in contesto: lavora per H2 o gruppi di H2.
5. Usa Gold examples via script con `--limit 3`; aumenta solo se il tono resta incerto.
6. Apri reference estese solo se attivate dall'analisi preliminare.
7. Metti il dettaglio nel `.preliminary-analysis.md` prima dell'approvazione e nel `.report.md` dopo la revisione; in chat dai solo sintesi e percorsi file.

## Cosa Comprimere

- ragionamenti intermedi;
- checklist ripetitive;
- descrizioni di problemi già chiari;
- report di estrazione prima del lavoro editoriale;
- risposta finale in chat.

## Cosa Non Comprimere

- testo revisionato della pagina;
- frasi `prima -> dopo` nel report;
- dati, numeri, link, CTA, prezzi, condizioni, fonti;
- istruzioni operative dove l'ordine è importante;
- warning su contenuto fattuale, legale o commerciale;
- sezioni del report necessarie a capire perché una modifica è stata fatta.

## Note Per AI

### Codex

- Usa strumenti locali (`--compact`, `rg`, `sed`, `diff`) prima di caricare testi lunghi in contesto.
- Salva report completi su file e leggi solo i blocchi necessari.
- Aggiorna l'utente in modo breve; lascia dettagli in `.preliminary-analysis.md` e `.report.md`.

### Claude

- Evita risposte intermedie lunghe.
- Usa scratch notes compatte: `H2`, `problema`, `azione`, `ref`.
- Mantieni normale il report e il testo finale; non usare tono caveman nella consegna editoriale.

### Antigravity

- Procedi per task brevi e verificabili.
- Mantieni la lista reference minima.
- Nel report finale espandi solo motivi e modifiche davvero utili.

## Soglie Pratiche

- Pagina sotto 1500 parole e pochi finding: compact + reference minime.
- Pagina 1500-2500 parole: compact first, full report salvato su file, lettura mirata.
- Pagina oltre 2500 parole o 6+ H2: lavoro per blocchi H2.
- Se ci sono problemi critici o tono molto debole, risparmia su chat/reference non necessarie, non sulla revisione.
