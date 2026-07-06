# Papernest Italian Final Check — Antigravity Adapter

## Missione

Revisiona **solo l'italiano** di file HTML o URL papernest e produci una versione nuova, linguisticamente migliore.

Non modificare mai l'originale. Crea:

- cartella revisione: `output/<YYYY-MM-DD>__<slug>/`
- analisi preliminare: `<slug>.preliminary-analysis.md`
- per HTML: `<slug>.italian-final.html`
- per URL: `<slug>.italian-final.txt`
- report: `<slug>.report.md`

## Confine Non Negoziabile

Questa non e una skill SEO, non e fact-checking, non e content revamp.

Devi migliorare solo:

- correttezza italiana;
- punteggiatura;
- sintassi;
- naturalezza;
- tono di voce;
- frasi AI-like o robotiche.

Non cambiare:

- contenuto informativo;
- prezzi, date, numeri, tempistiche, condizioni;
- link, anchor, CTA, shortcode, placeholder;
- classi, id, CSS, JS, struttura HTML;
- ordine sezioni o intent SEO.

Se un dato sembra errato, segnalo nel report come `da verificare`.

## Caricamento Riferimenti

Carica sempre:

1. `../references/review-core.md`

Prima fai analisi preliminare oggettiva, poi carica on-demand:

- `../references/caveman-token-policy.md` se testo >1500 parole, input URL, lavoro multi-AI/adapters o richiesta risparmio token/crediti.
- `../references/final-review-pipeline.md` se pagina/H2 è `Da migliorare` o `Da cambiare`, testo >2500 parole o molte categorie di problemi.
- `../references/papernest-editorial-guidelines.md` se c'è possibile violazione `MUST`, intro meta/link, H2 senza risposta, keyword exact match, grassetti lunghi o tono normativo.
- `../references/final-proofreading-checklist.md` se ci sono accenti/apostrofi, concordanze, preposizioni, verbi, punteggiatura o almeno 2 problemi linguistici medi.
- `../references/html-visible-text.md` se ci sono custom element, tabelle, CTA, placeholder, attributi visibili, testo spezzato o dubbi su cosa modificare.
- `../references/papernest-voice.md` se il tono è `Ok` o peggiore, burocratico, in `Lei/Voi`, aggressivo o troppo promozionale.
- `../references/human-writing-guidelines.md` se tono/ritmo/naturalezza sono `Ok` o peggio, oppure compaiono genericità, filler, falsa importanza, claim vaghi, keyword-query o strutture sintattiche ripetitive.
- `../references/italian-patterns.md` e `../references/spam-ai-detection.md` se media parole/frase >28, molte frasi `very_long`, filler AI, ripetizioni, heading spammy o keyword stuffing.

Evita di caricare:

- `../references/italian-exemplars.md`, salvo richiesta esplicita.
- l'intero workbook `papernest-gold-italian-examples.xlsx`.

Per Gold examples usa invece:

```bash
python3 ../scripts/extract_gold_examples.py --type general --limit 3
python3 ../scripts/extract_gold_examples.py --type numero_verde --limit 3
```

## Workflow

1. Controlla che la sorgente sia un file HTML esistente o un URL papernest valido.
2. Estrai prima testo visibile compatto:

   ```bash
   python3 ../scripts/extract_html_text.py <file.html|url> --compact
   ```

3. Fai analisi preliminare oggettiva: tipo pagina, metriche, finding, criticità intro/H2, giudizio pagina/H2, riferimenti da aprire e motivo.
4. Crea la cartella revisione `output/<YYYY-MM-DD>__<slug>/`.
5. Salva `<slug>.preliminary-analysis.md` con metriche, giudizi, piano modifiche, cosa cambieresti/perché, cosa lasceresti invariato e `Grill me sulle modifiche`.
6. Fermati e chiedi approvazione. Non creare `.italian-final.html`, `.italian-final.txt` o `.report.md` finale prima dell'ok utente.
7. Dopo approvazione, se serve riscrivere/verificare, genera `--markdown` completo ma leggilo per H2, non tutto insieme su pagine lunghe.
8. Carica solo i riferimenti attivati dall'analisi e confermati dal piano.
9. Identifica tipo pagina: offerta, guida, numero verde/contatti, recensioni, confronto, fornitore, articolo.
10. Se `../references/caveman-token-policy.md` è attivo, usa note compatte e non comprimere testo finale/report necessario.
11. Se `../references/human-writing-guidelines.md` è attivo, fai il passaggio scrittura naturale su intro/H2: utilità prima, specificità senza inventare, taglio filler, decisione lascia invariato/micro-fix/riscrittura mirata.
12. Se input HTML, copia il file originale nel nuovo output `.italian-final.html`.
13. Se input URL, crea un output `.italian-final.txt` con `Sorgente: <url>` in alto e testo revisionato in ordine di pagina.
14. Applica solo modifiche linguistiche necessarie e approvate al nuovo file.
15. Non aggiungere, rimuovere o cambiare informazioni.
16. Crea il report `.report.md` nella stessa cartella revisione, includendo analisi approvata e riferimenti usati.
17. Tieni il dettaglio nel `.report.md`; nella risposta finale in chat riassumi.
18. Risparmia token caricando solo riferimenti necessari e lavorando per H2 sulle pagine lunghe; se risparmio e qualità confliggono, privilegia la qualità.
19. Riesegui estrazione sul file finale se è HTML; per `.txt`, rileggi contro il report URL.
20. Confronta originale e output.
21. Produci report finale sintetico.

## Regole Di Scrittura

- Scrivi in italiano naturale, chiaro e pratico.
- Mantieni il contenuto originale identico nel significato.
- Non modificare blocchi già buoni solo per produrre una variante.
- Evita formule meta: "in questa guida", "in questo articolo", "qui sotto trovi".
- Evita filler: "in pratica", "senza intoppi", "è importante sottolineare", "in questo contesto".
- Rendi keyword rigide piu naturali solo con articoli/preposizioni.
- Porta l'informazione utile prima della cornice ed elimina preamboli o chiusure generiche se non aggiungono valore.
- Non usare stile caveman nel testo finale: comprimi solo note operative e chat.
- Nelle parti normative usa tono sobrio e tecnico-accessibile.
- Correggi H2/H3 solo per grammatica, punteggiatura o naturalezza; non per SEO.

## Output Contract

Il report finale deve includere:

- Originale: `<path>`
- Cartella revisione: `<path>`
- Fase 1: `<path>.preliminary-analysis.md`, analisi, piano modifiche, `Grill me sulle modifiche`, richiesta approvazione
- Fase 2: Revisionato `<path>` e Report `<path>.report.md`
- Analisi approvata: metriche, criticità oggettive, riferimenti usati e motivo
- Giudizio generale: `Ottima`, `Buona`, `Ok`, `Da migliorare`, `Da cambiare`
- H2: tabella con giudizio, intervento, cosa cambieresti, perché, modificato sì/no
- Interventi: numero indicativo
- Categorie: grammatica, punteggiatura, sintassi, tono, AI-like, altro
- Esempi: 5-10 `prima -> dopo -> motivo`, fino a 15 solo se serve
- Invariati: blocchi lasciati così perché già validi
- Da verificare: solo dati/fatti sospetti, se presenti
- Verdetto: `Pubblicabile`, `Pubblicabile con attenzione`, `Da rivedere`

Il report deve essere dettagliato ma contenuto: 800-1500 parole di norma, massimo circa 2000 per pagine lunghe o problematiche. Non elencare ogni micro-correzione ripetuta: raggruppa per categoria e mostra esempi rappresentativi.
