# Papernest Italian Final Check — Claude Adapter

Usa questo adapter quando lavori con Claude su HTML o URL papernest da revisionare in italiano.

## Obiettivo

Revisionare **solo l'italiano** di un HTML completo o di una pagina fornita via URL e creare un nuovo file linguisticamente migliore, lasciando intatta la sorgente.

Default output:

- input: `nome.html`
- analisi preliminare: `output/<YYYY-MM-DD>__nome/nome.preliminary-analysis.md`
- output: `output/<YYYY-MM-DD>__nome/nome.italian-final.html`
- report: `output/<YYYY-MM-DD>__nome/nome.report.md`
- input: `https://www.papernest.it/.../slug/`
- analisi preliminare: `output/<YYYY-MM-DD>__slug/slug.preliminary-analysis.md`
- output: `output/<YYYY-MM-DD>__slug/slug.italian-final.txt`
- report: `output/<YYYY-MM-DD>__slug/slug.report.md`

## Regola Assoluta

Migliora come il testo e scritto, non cosa dice.

Non modificare:

- dati, prezzi, date, numeri, condizioni, tempistiche, fonti;
- link, anchor, CTA, shortcode, placeholder;
- classi, id, CSS, JS, markup strutturale;
- ordine delle sezioni, intent SEO o contenuto informativo.

Se un dato sembra sbagliato, segnalalo come `da verificare`, ma non correggerlo nel file.

## Riferimenti Da Caricare

Carica sempre:

1. `../references/review-core.md`

Prima fai analisi preliminare oggettiva, poi carica riferimenti con questi trigger:

- `../references/caveman-token-policy.md` — testo >1500 parole, input URL, lavoro multi-AI/adapters, richiesta risparmio token/crediti.
- `../references/final-review-pipeline.md` — pagina/H2 `Da migliorare` o `Da cambiare`, testo >2500 parole, molte categorie di problemi.
- `../references/papernest-editorial-guidelines.md` — possibile violazione `MUST`, intro meta/link, H2 senza risposta, keyword exact match, grassetti lunghi, tono normativo.
- `../references/final-proofreading-checklist.md` — accenti/apostrofi, concordanze, preposizioni, verbi, punteggiatura o almeno 2 problemi linguistici medi.
- `../references/html-visible-text.md` — custom element, tabelle, CTA, placeholder, attributi visibili, testo spezzato o dubbi su cosa modificare.
- `../references/papernest-voice.md` — tono `Ok` o peggiore, burocratese, registro `Lei/Voi`, CTA aggressive, marketing troppo spinto.
- `../references/human-writing-guidelines.md` — tono/ritmo/naturalezza `Ok` o peggiore, genericità, filler, falsa importanza, claim vaghi, keyword-query o strutture sintattiche ripetitive.
- `../references/italian-patterns.md` e `../references/spam-ai-detection.md` — media parole/frase >28, molte frasi `very_long`, filler AI, ripetizioni, heading spammy o keyword stuffing.

Non caricare `../references/italian-exemplars.md` salvo richiesta esplicita o dubbio serio sul ritmo italiano generale.

Per esempi Gold, non aprire tutto il workbook. Usa:

```bash
python3 ../scripts/extract_gold_examples.py --type general --limit 3
python3 ../scripts/extract_gold_examples.py --type numero_verde --limit 3
```

## Procedura

1. Verifica che la sorgente sia un file HTML esistente o un URL papernest valido.
2. Estrai prima il testo visibile compatto:

   ```bash
   python3 ../scripts/extract_html_text.py <file.html|url> --compact
   ```

3. Fai analisi preliminare oggettiva: tipo pagina, metriche, finding, criticità intro/H2, giudizio pagina/H2, riferimenti da aprire e motivo.
4. Crea la cartella revisione `output/<YYYY-MM-DD>__<slug>/`.
5. Salva `<slug>.preliminary-analysis.md` con metriche, giudizi, piano modifiche, cosa cambieresti/perché, cosa lasceresti invariato e `Grill me sulle modifiche`.
6. Fermati e chiedi approvazione. Non creare `.italian-final.html`, `.italian-final.txt` o `.report.md` finale prima dell'ok utente.
7. Dopo approvazione, se serve riscrivere/verificare, genera `--markdown` completo ma leggilo per H2, non tutto insieme su pagine lunghe.
8. Carica solo i riferimenti attivati dall'analisi e confermati dal piano.
9. Classifica il tipo pagina: offerta, guida, numero verde/contatti, recensioni, confronto, fornitore, articolo.
10. Se `../references/caveman-token-policy.md` è attivo, usa note compatte e non comprimere testo finale/report necessario.
11. Se `../references/human-writing-guidelines.md` è attivo, fai il passaggio scrittura naturale su intro/H2: utilità prima, specificità senza inventare, taglio filler, decisione lascia invariato/micro-fix/riscrittura mirata.
12. Se l'input è HTML, crea un nuovo file `.italian-final.html` senza modificare l'originale.
13. Se l'input è URL, crea un file `.italian-final.txt` con `Sorgente: <url>` in alto e testo revisionato in ordine di pagina.
14. Riscrivi solo testo visibile e attributi visibili (`alt`, `title`, `aria-label`, `placeholder`) quando serve davvero e secondo piano approvato.
15. Mantieni invariati dati, link, CTA, markup e struttura.
16. Crea il report `.report.md` nella stessa cartella revisione, includendo analisi approvata e riferimenti usati.
17. Tieni il dettaglio nel `.report.md`; nella risposta finale in chat riassumi.
18. Risparmia token caricando solo riferimenti necessari e lavorando per H2 sulle pagine lunghe; se risparmio e qualità confliggono, privilegia la qualità.
19. Riesegui l'estrazione sul nuovo file se è HTML; per `.txt`, rileggi contro il report URL.
20. Confronta originale e output per verificare che il diff sia solo linguistico.

## Cosa Correggere

- Accenti, apostrofi, concordanze, preposizioni, articoli.
- Punteggiatura meccanica o scorretta.
- Frasi troppo lunghe, tradotte, goffe o ambigue.
- Burocratese e tono troppo colloquiale.
- Filler AI: "è importante sottolineare", "nell'attuale panorama", "in questo contesto".
- Keyword exact match rigide, solo rendendole grammaticalmente naturali.
- Niente modifiche cosmetiche: se un blocco è già valido, lascialo invariato.
- Niente stile caveman nel testo finale: compatta solo note operative e chat.

## Cosa Non Fare

- Non fare fact-check esterno.
- Non aggiungere informazioni.
- Non eliminare informazioni.
- Non cambiare heading per SEO, salvo micro-correzioni grammaticali.
- Non rimuovere link in intro: segnala il problema nel report, ma non toccare il link.
- Non cambiare grassetti o formattazione salvo micro-fix testuale interno.

## Output Finale

Rispondi in italiano con:

- file originale;
- cartella revisione;
- fase 1: file `.preliminary-analysis.md`, analisi, piano modifiche, `Grill me sulle modifiche` e richiesta approvazione;
- fase 2: file revisionato e report `.md`;
- analisi approvata: metriche, criticità oggettive, riferimenti usati e motivo;
- giudizio generale pagina: `Ottima`, `Buona`, `Ok`, `Da migliorare`, oppure `Da cambiare`;
- tabella per ogni H2 con giudizio, intervento, cosa cambieresti, perché e se è stato modificato;
- numero indicativo di interventi;
- categorie corrette;
- 5-10 esempi rappresentativi `originale -> nuovo -> motivo`, fino a 15 solo se serve;
- blocchi lasciati invariati perché già buoni;
- eventuali punti `da verificare`;
- verdetto: `Pubblicabile`, `Pubblicabile con attenzione`, oppure `Da rivedere`.

Il report deve essere dettagliato ma contenuto: 800-1500 parole di norma, massimo circa 2000 per pagine lunghe o problematiche. Non elencare ogni micro-correzione ripetuta: raggruppa per categoria e mostra esempi rappresentativi.
