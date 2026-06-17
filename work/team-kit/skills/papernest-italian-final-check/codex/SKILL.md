---
name: papernest-italian-final-check
description: "Controllo finale dell'italiano su HTML completi o URL papernest.it. Usa questa skill per proofreading pre-pubblicazione, revisione tono di voce, punteggiatura, grammatica, sintassi, naturalezza, segnali AI/spam e qualità generale della scrittura visibile."
---

# Papernest Italian Final Check

## Intent

- **Obiettivo**: revisionare solo l'italiano di un HTML papernest completo o di una pagina papernest fornita via URL, producendo un nuovo file linguisticamente migliore e lasciando intatta la sorgente.
- **Ottimizza per**: correttezza italiana, chiarezza, ritmo editoriale, tono pratico papernest, assenza di copy AI o keyword stuffing.
- **Sacrifica**: interventi SEO, fact-check, arricchimento contenuto, cambio informazioni e refactor HTML.
- **Successo fase 1**: cartella `output/<YYYY-MM-DD>__<slug>/` con `.preliminary-analysis.md`, piano modifiche e sezione `Grill me`, poi stop in attesa di approvazione.
- **Successo fase 2**: dopo approvazione, file `.italian-final.html` per input HTML oppure `.italian-final.txt` per input URL, piu report `.report.md`, senza modifiche a dati, link, CTA o codice.
- **Fallimento**: correzioni che cambiano contenuto, significato, prezzi, condizioni commerciali, markup o struttura della pagina.

## Gotchas

- **Testo visibile, non codice**: correggi copy in heading, paragrafi, liste, CTA testuali, `alt`, `title`, `aria-label`, `placeholder`; ignora classi, CSS, JS, URL, id e commenti tecnici.
- **HTML fragile**: non riformattare l'intero file. Modifica solo porzioni testuali circoscritte.
- **Accenti ed entity**: se il file usa entity HTML, mantieni quello stile dove possibile; altrimenti usa caratteri accentati corretti.
- **Dati intoccabili**: non modificare prezzi, date, numeri verdi, formule, fonti, link, brand, sigle, placeholder WordPress o shortcode.
- **Solo italiano**: non aggiungere informazioni, non rimuovere informazioni, non cambiare l'ordine logico dei contenuti e non riscrivere per SEO. Migliora solo forma, grammatica, chiarezza e naturalezza.
- **Non cambiare per forza**: se un blocco è già corretto, naturale e coerente, lascialo invariato e segnala nel report che non richiede interventi.
- **Report dettagliato ma contenuto**: il `.report.md` deve spiegare giudizio, modifiche e motivi; non deve elencare ogni micro-correzione se non serve.
- **Registro papernest**: il tono standard è pratico, chiaro, vicino all'utente e prevalentemente in "tu"; evita "Lei", burocratese e marketing aggressivo.
- **AI detection**: una frase pulita non è automaticamente AI. Intervieni quando ci sono cluster di filler, struttura meccanica, ripetizioni o genericità.

## Runtime Rules

1. Se manca una sorgente, chiedi un percorso HTML o un URL papernest e fermati.
2. Prima analisi: estrai testo visibile compatto con `python3 ../scripts/extract_html_text.py <file.html|url> --compact`.
3. Leggi sempre `../references/review-core.md`: contiene confini, scala giudizi, analisi preliminare e matrice riferimenti.
4. Segui `../references/caveman-token-policy.md` quando il testo supera 1500 parole, l'input è URL, lavori con più AI/adapters, oppure l'utente chiede risparmio token/crediti.
5. Produci un'analisi preliminare oggettiva: tipo pagina, metriche, finding, criticità per intro/H2, giudizio pagina/H2 e riferimenti necessari.
6. Per la fase preliminare, apri solo i riferimenti diagnostici attivati dall'analisi; non riscrivere ancora.
7. Apri `../references/final-review-pipeline.md` quando pagina o almeno un H2 è `Da migliorare`/`Da cambiare`, quando il testo supera circa 2500 parole, oppure quando l'analisi segnala molte categorie di problemi.
8. Apri `../references/papernest-editorial-guidelines.md` quando l'analisi segnala possibile violazione `MUST`: intro meta/link, H2 senza risposta, keyword exact match, grassetti lunghi, tono normativo o struttura editoriale.
9. Apri `../references/final-proofreading-checklist.md` quando compaiono finding su accenti/apostrofi, dubbi di concordanza, preposizioni, verbi, punteggiatura o almeno 2 problemi linguistici medi.
10. Apri `../references/html-visible-text.md` quando ci sono custom element, tabelle, CTA, placeholder, attributi visibili, testo spezzato o dubbi su cosa sia testo modificabile.
11. Apri `../references/papernest-voice.md` quando il tono è `Ok` o peggiore, oppure compaiono burocratese, registro `Lei/Voi`, CTA aggressive o marketing troppo spinto.
12. Apri `../references/human-writing-guidelines.md` quando tono/ritmo/naturalezza sono `Ok` o peggio, oppure compaiono genericità, claim vaghi, filler, keyword-query, falsa importanza o strutture sintattiche ripetitive.
13. Apri `../references/italian-patterns.md` e `../references/spam-ai-detection.md` quando media parole/frase > 28, molte frasi `very_long`, filler AI, ripetizioni, heading spammy o keyword stuffing.
14. Genera `--markdown` completo solo quando serve riscrivere/verificare e, su pagine lunghe, leggilo per H2 invece di caricarlo tutto in contesto.
15. Per esempi Gold, non aprire tutto il workbook: usa `python3 ../scripts/extract_gold_examples.py --type general --limit 3`; usa `--type numero_verde --limit 3` se pagina numero verde/contatti/assistenza.
16. Non caricare `../references/italian-exemplars.md` salvo richiesta esplicita o dubbio serio sul ritmo italiano generale dopo core + Gold/reference mirate.
17. Crea la cartella `output/<YYYY-MM-DD>__<slug>/` e salva `<slug>.preliminary-analysis.md` con piano modifiche, cosa cambieresti/perché, cosa lasceresti invariato e sezione `Grill me sulle modifiche`.
18. Fermati dopo l'analisi preliminare: non creare `.italian-final.html`, `.italian-final.txt` o report finale finché l'utente non approva il piano.
19. Dopo approvazione, non modificare l'originale: per HTML salva un file `.italian-final.html`, per URL un file `.italian-final.txt`.
20. Per ogni modifica, conserva contenuto, significato, intent SEO gia presente, link interni, CTA, dati commerciali e struttura HTML.
21. Crea sempre un report Markdown `.report.md` nella stessa cartella revisione, includendo l'analisi approvata e la ragione dei riferimenti usati.
22. Tieni il dettaglio nel `.report.md` e la risposta chat finale sintetica.
23. Risparmia token comprimendo processo e note interne, mai testo revisionato o report necessario; se risparmio e qualità confliggono, privilegia la qualità.
24. Dopo le modifiche, riesegui l'estrazione sul nuovo file e confronta originale/output.

## Workflow

Usa `../references/review-core.md` come procedura canonica compatta.

Sintesi:

1. Estrarre testo visibile compatto dall'HTML originale o dall'URL.
2. Caricare prima `review-core.md`; aprire riferimenti estesi solo quando attivati dall'analisi preliminare.
3. Applicare la token policy Caveman quando attivata: note compatte, reference minime, dettaglio solo su file/report.
4. Fare analisi preliminare oggettiva prima di scegliere reference estese e prima di riscrivere.
5. Creare `.preliminary-analysis.md`, includendo piano modifiche e `Grill me sulle modifiche`.
6. Fermarsi e chiedere approvazione.
7. Dopo approvazione, aprire solo i riferimenti attivati dall'analisi.
8. Se `../references/human-writing-guidelines.md` è attivo, fare il passaggio scrittura naturale su intro/H2 prima della riscrittura finale.
9. Auditare italiano, tono, intro, H2, linking, punteggiatura, morfosintassi, AI/spam e integrità dati, senza proporre cambi contenutistici.
10. Generare report visibile completo solo se serve alla riscrittura/verifica.
11. Creare un nuovo file `.italian-final.html` se l'input è HTML, oppure `.italian-final.txt` se l'input è URL.
12. Riscrivere solo dove serve davvero e secondo piano approvato, senza cambiare contenuto, struttura, link, CTA, prezzi, date o fonti.
13. Creare il report `.report.md` nella stessa cartella.
14. Riestrarre il testo dal nuovo file se l'output è HTML; per output testuale, rileggere il `.txt` contro il report di estrazione URL.
15. Confrontare originale e output.
16. Consegnare cartella revisione, nuovo file e report sintetico con giudizio generale e valutazione per ogni H2.

## Output

Rispondi in italiano con:

- Fase 1: cartella revisione, sorgente originale e file `.preliminary-analysis.md`; non indicare file revisionato se non esiste ancora.
- Fase 1: analisi preliminare, piano modifiche, riferimenti previsti, `Grill me sulle modifiche` e richiesta approvazione.
- Fase 2: nuovo file revisionato e report `.md`.
- Giudizio generale pagina: `Ottima`, `Buona`, `Ok`, `Da migliorare`, oppure `Da cambiare`.
- Tabella per ogni H2 con giudizio, intervento necessario, cosa cambieresti, perché e se è stato modificato.
- Numero e tipologia dei problemi corretti.
- Lista delle correzioni più importanti: posizione, originale, correzione e motivo.
- Blocchi lasciati invariati perché già validi.
- Eventuali punti lasciati come "da verificare" perché fattuali, SEO o commerciali.
- Verdetto finale: `Pubblicabile`, `Pubblicabile con attenzione`, oppure `Da rivedere`.

Nel `.report.md` usa un dettaglio medio: 800-1500 parole di norma, massimo circa 2000 su pagine lunghe o problematiche; 5-10 esempi rappresentativi, fino a 15 solo se serve.

## QA Gates

| # | Check | Pass/Fail |
|---|---|---|
| 1 | Originale preservato | Nessuna modifica al file sorgente salvo richiesta esplicita |
| 2 | Cartella revisione | `output/<YYYY-MM-DD>__<slug>/` presente |
| 3 | Analisi preliminare | Output `.preliminary-analysis.md` presente prima della riscrittura |
| 4 | Approvazione | Nessun file finale creato prima dell'ok utente |
| 5 | Nuovo file creato | Output `.italian-final.html` o `.italian-final.txt` presente dopo approvazione |
| 6 | Report creato | Output `.report.md` presente dopo approvazione |
| 7 | Testo visibile estratto | Heading, paragrafi, liste e attributi visibili inclusi |
| 8 | Regole editoriali | `MUST` rispettate, `SHOULD` considerate |
| 9 | Accenti e grammatica | Apostrofi, concordanze, preposizioni e verbi corretti |
| 10 | Punteggiatura e sintassi | Frasi leggibili, niente spaziatura errata o virgole meccaniche |
| 11 | Tono papernest | Registro pratico, chiaro, non aggressivo, coerente con il "tu" |
| 12 | Anti AI/spam | Filler, keyword stuffing e pattern robotici rimossi o segnalati |
| 13 | Integrità HTML/source | Nessuna modifica non linguistica a codice, link, prezzi, date o CTA; per URL, nessuna alterazione del contenuto informativo |
| 14 | Necessità intervento | Nessuna modifica fatta solo per cambiare |
| 15 | Report editoriale | Giudizio generale e giudizio per ogni H2 presenti |
| 16 | Diff finale | Modifiche circoscritte e spiegabili |
