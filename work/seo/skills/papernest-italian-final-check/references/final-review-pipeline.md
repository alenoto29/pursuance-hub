# Final Review Pipeline

Questa pipeline serve a revisionare l'italiano di un HTML completo papernest o di una pagina papernest fornita via URL e produrre un nuovo file linguisticamente migliore, lasciando intatta la sorgente salvo richiesta esplicita.

## Obiettivo

Produrre una versione revisionata in cui il testo visibile sia:

- corretto in italiano;
- piu naturale e fluido;
- coerente con il tono papernest;
- meno robotico o AI-like;
- piu chiaro per l'utente;
- invariato nel contenuto informativo, nei dati fattuali, link, CTA, prezzi, date e struttura HTML.

## Confine Della Skill

Questa e una skill solo per l'italiano. Deve migliorare come il contenuto e scritto, non cosa dice.

Puoi modificare:

- grammatica, accenti, apostrofi, preposizioni, concordanze;
- punteggiatura e fluidita sintattica;
- frasi troppo lunghe o meccaniche;
- formulazioni robotiche, burocratiche o poco naturali;
- ordine interno di una frase, se il significato resta identico;
- micro-riscritture per rendere il testo piu chiaro senza aggiungere informazioni.

Non puoi modificare:

- fatti, prezzi, date, numeri, condizioni, tempistiche o fonti;
- link, anchor, CTA, shortcode, placeholder o markup strutturale;
- H2/H3 per ragioni SEO, salvo micro-correzioni grammaticali;
- ordine delle sezioni o contenuto informativo;
- claim commerciali, legali o tecnici;
- esempi, tabelle o formule se la modifica cambia il dato o la logica.

Se un passaggio sembra fattualmente sbagliato o incompleto, segnalo nel report come `da verificare`, ma non lo correggo nella riscrittura linguistica.

Non è obbligatorio modificare ogni blocco. Se una frase, un H2 o una sezione sono già buoni, vanno lasciati invariati e valutati nel report come `Ottima` o `Buona`.

Output standard:

- ogni revisione vive in `output/<YYYY-MM-DD>__<slug>/`;
- analisi preliminare: file Markdown con suffisso `.preliminary-analysis.md`;
- input HTML: file revisionato con suffisso `.italian-final.html`;
- input URL: file testuale con suffisso `.italian-final.txt`, mantenendo ordine e gerarchia dei contenuti visibili;
- report: file Markdown con suffisso `.report.md`.

Esempio:

- input HTML: `codice_testo.html`
- analisi preliminare: `output/2026-06-10__codice-testo/codice-testo.preliminary-analysis.md`
- output HTML: `output/2026-06-10__codice-testo/codice-testo.italian-final.html`
- report: `output/2026-06-10__codice-testo/codice-testo.report.md`
- input URL: `https://www.papernest.it/.../numero-verde-contatti-assistenza/`
- analisi preliminare: `output/2026-06-10__numero-verde-contatti-assistenza/numero-verde-contatti-assistenza.preliminary-analysis.md`
- output testo: `output/2026-06-10__numero-verde-contatti-assistenza/numero-verde-contatti-assistenza.italian-final.txt`
- report: `output/2026-06-10__numero-verde-contatti-assistenza/numero-verde-contatti-assistenza.report.md`

## Gerarchia Dei Riferimenti

Segui i riferimenti in questo ordine. Se due reference entrano in conflitto, vince quella piu alta.

1. **Richiesta dell'utente e sorgente HTML/URL**
   - Il contenuto fattuale della sorgente e il perimetro richiesto dall'utente sono la fonte primaria.
   - Non cambiare dati, prezzi, date, nomi offerta, link, CTA, fonti, condizioni commerciali o contenuto informativo.

2. **`references/papernest-editorial-guidelines.md`**
   - Fonte primaria per regole editoriali Papernest.
   - Applica sempre le regole `MUST`.
   - Usa le regole `SHOULD` come guida, motivando implicitamente eventuali eccezioni.
   - Usale solo per migliorare la forma linguistica, non per cambiare strategia SEO o contenuto.

3. **`references/html-visible-text.md`**
   - Fonte primaria per decidere cosa e testo visibile da controllare e cosa va ignorato/protetto.

4. **`references/caveman-token-policy.md`**
   - Fonte operativa per risparmiare token/crediti senza comprimere la qualità editoriale.
   - Usala per pagine lunghe, input URL, lavoro multi-AI o quando il risparmio crediti e richiesto.

5. **`references/final-proofreading-checklist.md`**
   - Fonte primaria per accenti, apostrofi, grammatica, punteggiatura, sintassi e micro-errori.

6. **`references/papernest-voice.md`**
   - Fonte primaria per tono: pratico, chiaro, vicino all'utente, responsabile, non aggressivo.

7. **`references/human-writing-guidelines.md`**
   - Fonte mirata per rendere il testo meno generico e piu naturale quando l'analisi segnala ritmo meccanico, filler, claim vaghi o keyword-query.
   - Serve solo per forma, densita e naturalezza: non autorizza aggiunte di contenuto.

8. **`references/papernest-gold-italian-examples.xlsx`**
   - Benchmark reale di tono e struttura.
   - Usa `gold_examples` per esempi generali.
   - Usa `numero_verde_examples` e `numero_verde_chunks` quando la pagina riguarda numero verde, contatti o assistenza.
   - Serve a imitare ritmo e naturalezza, non a copiare contenuti o aggiungere informazioni.

9. **`references/italian-patterns.md`**
   - Benchmark quantitativo per ritmo, lunghezza frasi, connettori, punteggiatura e naturalezza.

10. **`references/spam-ai-detection.md`**
   - Regole per rilevare filler AI, heading spammy, keyword stuffing e struttura troppo meccanica.

11. **`references/italian-exemplars.md`**
   - Solo calibrazione di ritmo italiano generale. Non usarlo come fonte normativa o brand.

## Pipeline Operativa

### 1. Input E Setup

1. Ricevi uno o piu file HTML oppure uno o piu URL papernest.
2. Se la sorgente manca o un file non esiste, fermati e chiedi il percorso o URL corretto.
3. Decidi il nome output:
   - slug da nome file o segmento finale URL;
   - cartella revisione: `output/<YYYY-MM-DD>__<slug>/`;
   - analisi preliminare: `<slug>.preliminary-analysis.md`;
   - input HTML: `<slug>.italian-final.html`;
   - input URL: `<slug>.italian-final.txt`;
   - report: `<slug>.report.md`;
   - estrazione opzionale: `<slug>.visible-text.md`;
   - se la cartella esiste gia, usa `-v2` o chiedi conferma prima di sovrascrivere.
4. Non modificare l'originale o la sorgente, salvo richiesta esplicita.

### 2. Estrazione Testo Visibile

Esegui prima:

```bash
python3 scripts/extract_html_text.py <file.html|url> --compact
```

Usa il report per:

- mappare righe e blocchi;
- vedere heading, aperture H2, liste, CTA testuali e attributi visibili principali;
- intercettare finding deterministici;
- capire lunghezza frasi, connettori e punteggiatura.

Genera il report completo solo quando serve riscrivere o verificare:

```bash
python3 scripts/extract_html_text.py <file.html|url> --markdown
```

Su pagine lunghe, salva il report completo su file e consulta solo i blocchi H2 coinvolti.

### 3. Analisi Preliminare Oggettiva

Prima di aprire riferimenti estesi e prima di scrivere, compila l'analisi preliminare. Deve determinare in modo osservabile:

- tipo pagina;
- metriche principali: parole, frasi, media parole/frase, distribuzione frasi, heading, finding deterministici;
- giudizio generale pagina;
- giudizio per ogni H2, considerando titolo H2 e blocco fino all'H2 successivo;
- necessità reale di intervento: nessuna, micro, media, forte;
- riferimenti estesi da aprire e motivo.

Classifica il tipo pagina:

- scheda offerta;
- guida operativa;
- pagina numero verde/contatti;
- recensioni;
- confronto;
- pagina fornitore;
- articolo informativo.

Questa scelta determina quali esempi usare nel workbook Gold. Per numero verde/contatti, consulta il set `numero_verde_*`.

Trigger riferimenti:

- `final-review-pipeline.md`: pagina o H2 `Da migliorare`/`Da cambiare`, testo >2500 parole, molte categorie di problemi.
- `caveman-token-policy.md`: testo >1500 parole, input URL, lavoro multi-AI/adapters, richiesta risparmio token/crediti.
- `papernest-editorial-guidelines.md`: possibile violazione `MUST`, intro meta/link, H2 senza risposta, keyword exact match, grassetti lunghi, tono normativo, struttura editoriale.
- `final-proofreading-checklist.md`: accenti/apostrofi, concordanze, preposizioni, verbi, punteggiatura o almeno 2 problemi linguistici medi.
- `html-visible-text.md`: custom element, tabelle, CTA, placeholder, attributi visibili, testo spezzato o dubbi su cosa modificare.
- `papernest-voice.md`: tono `Ok` o peggiore, burocratese, registro `Lei/Voi`, CTA aggressive, marketing troppo spinto.
- `human-writing-guidelines.md`: tono/ritmo/naturalezza `Ok` o peggiore, genericità, filler, falsa importanza, claim vaghi, keyword-query o strutture sintattiche ripetitive.
- `italian-patterns.md` e `spam-ai-detection.md`: media parole/frase >28, molte frasi `very_long`, filler AI, ripetizioni, heading spammy, keyword stuffing.
- Gold examples via script: sempre mirati al tipo pagina; `numero_verde` per contatti/assistenza, `general` per calibrazione tono.
- `italian-exemplars.md`: solo dubbio serio sul ritmo dopo core + Gold/reference mirate.

### 4. Gate Analisi Preliminare

Dopo l'analisi preliminare, fermati e non modificare ancora il contenuto.

Crea `<slug>.preliminary-analysis.md` nella cartella revisione. Struttura consigliata:

1. `Sintesi`
   - sorgente;
   - cartella revisione;
   - stato: `In attesa approvazione`;
   - giudizio preliminare;
   - livello intervento proposto: nessuno, micro, medio, forte.

2. `Base oggettiva`
   - metriche principali;
   - finding deterministici;
   - criteri usati per assegnare giudizi.

3. `Valutazione H2`
   - tabella con H2, giudizio, evidenza osservabile, tipo problema, reference attivata, intervento previsto.

4. `Cosa cambierei e perché`
   - proposte raggruppate per intro/H2/blocco;
   - per ogni proposta indica problema, motivo, livello intervento e rischio di alterare il senso.

5. `Cosa non cambierei`
   - blocchi già validi o modifiche non necessarie.

6. `Grill me sulle modifiche`
   - domande/obiezioni critiche sulle proposte;
   - esempi: modifica troppo invasiva, rischio SEO, rischio tono, possibile dato da verificare, blocco forse già buono.

7. `Decisione richiesta`
   - approvare tutto;
   - approvare solo alcune modifiche;
   - correggere il piano;
   - fermarsi.

Nel messaggio chat, consegna il file `.preliminary-analysis.md`, riassumi le proposte e chiedi esplicitamente conferma. Non creare `.italian-final.html`, `.italian-final.txt` o `.report.md` finale finché l'utente non approva il piano.

### 5. Audit Prima Della Riscrittura

Leggi il testo visibile e annota mentalmente o in scratch:

- errori certi di italiano;
- frasi lunghe, goffe o tradotte;
- intro troppo generiche o meta;
- H2 o aperture di sezione scritti in modo poco naturale;
- link in intro, da segnalare senza rimuoverli automaticamente;
- keyword exact match rigide;
- ripetizioni locali;
- filler AI;
- tono troppo colloquiale, burocratico o promozionale;
- dati sospetti da segnalare ma non correggere.

### 6. Passaggio Scrittura Naturale

Esegui questo passaggio solo se `human-writing-guidelines.md` e stato attivato dall'analisi preliminare.

Per intro e blocchi H2 con problemi di tono, ritmo o naturalezza:

1. individua cosa l'utente deve sapere o fare;
2. verifica se l'apertura porta subito informazione utile o resta su cornice generica;
3. segnala filler, claim vaghi, falsa importanza, keyword-query e strutture ripetitive;
4. scegli l'intervento minimo: lascia invariato, micro-fix o riscrittura mirata;
5. riscrivi solo la frase o il blocco necessario, conservando identico contenuto informativo.

Se il blocco e gia naturale, non modificarlo e segnalo nel report come invariato.

### 7. Regole Di Riscrittura

Scrivi come editor Papernest:

- frasi concrete, orientate all'utente;
- informazione utile prima, dettaglio dopo;
- specificita senza inventare e senza gonfiare l'importanza di passaggi semplici;
- registro naturale in "tu" quando la pagina parla all'utente;
- tono formale ma leggibile nelle parti normative;
- niente marketing aggressivo o promesse non dimostrate;
- niente "in questa guida", "qui sotto trovi", "in questo articolo";
- niente anglicismi superflui;
- keyword integrate con articoli e preposizioni naturali;
- connettivi semplici e fluidi;
- grassetti solo su nuclei informativi brevi;
- paragrafi non uniformi e non meccanici.
- stesso contenuto informativo dell'originale, espresso meglio.

Prima di modificare, chiediti se il nuovo testo è davvero migliore. Se la risposta è no o il miglioramento è solo estetico/personale, non modificare.

Non fare:

- fact-check esterno non richiesto;
- nuove sezioni;
- modifiche strutturali a HTML/CSS/JS;
- aggiunta o rimozione di link;
- cambio di prezzi, date, numeri, fonti, sigle o CTA;
- parafrasi che alterano vincoli commerciali o legali.

### 8. Creazione Del Nuovo File

Per input HTML:

1. Crea la cartella revisione in `output/<YYYY-MM-DD>__<slug>/`.
2. Copia l'HTML originale nel nuovo file output `.italian-final.html`.
3. Applica le modifiche solo nel file output.
4. Intervieni solo su testo visibile e attributi visibili.
5. Conserva markup, classi, id, shortcode, placeholder e struttura.
6. Se una modifica richiede cambiare dati o struttura, non farla: segnala nel report.

Per input URL:

1. Crea la cartella revisione in `output/<YYYY-MM-DD>__<slug>/`.
2. Crea un file `.italian-final.txt`.
3. Inserisci in alto `Sorgente: <url>`.
4. Mantieni heading e ordine delle sezioni come nel report di estrazione.
5. Scrivi il testo revisionato in forma leggibile, usando righe vuote fra blocchi e sezioni.
6. Non trasformare il testo in nuovo contenuto editoriale: è una revisione linguistica della pagina live, non un brief o una sintesi.

### 9. Verifica Tecnica E Linguistica

Dopo la revisione:

1. Riesegui l'estrazione sul file output se è HTML.
2. Controlla finding deterministici residui o, per `.txt`, rileggi contro il report URL.
3. Confronta originale e output con `diff` o `git diff --no-index` se utile e applicabile.
4. Verifica che le modifiche siano solo linguistiche.
5. Rileggi almeno:
   - intro;
   - tutti gli H1/H2/H3;
   - prime 2 frasi dopo ogni H2;
   - CTA testuali e attributi visibili;
   - sezioni normative o commercialmente delicate.

### 10. Report Finale

Il report `.report.md` deve essere dettagliato quanto basta per capire cosa è stato modificato e perché, senza diventare una replica completa della pagina.

Struttura consigliata:

1. `Sintesi`
   - sorgente;
   - file revisionato;
   - analisi preliminare approvata;
   - giudizio generale;
   - verdetto;
   - numero indicativo di interventi.

2. `Giudizio generale`
   - 2-4 motivi del giudizio;
   - principali punti forti;
   - principali problemi corretti o lasciati invariati.

3. `Valutazione H2`
   - tabella con tutti gli H2;
   - una riga per H2, con giudizio, intervento, cosa cambierei, perché, modificato sì/no.

4. `Modifiche principali`
   - raggruppa per categoria: grammatica, punteggiatura, sintassi, tono, naturalezza/densita, keyword innaturali, AI-like, altro;
   - non elencare ogni virgola o micro-fix ripetuto;
   - includi esempi `prima -> dopo` rappresentativi.

5. `Blocchi invariati`
   - segnala le sezioni buone lasciate intatte;
   - spiega brevemente perché non richiedevano intervento.

6. `Da verificare`
   - solo dati, fatti, prezzi, date, CTA, fonti o aspetti SEO/commerciali sospetti;
   - non correggere nel testo se non è un problema linguistico.

7. `QA finale`
   - originale preservato;
   - contenuto informativo invariato;
   - link/CTA/dati invariati;
   - interventi solo linguistici;
   - report H2 completo.

Limiti:

- report normale: 800-1500 parole;
- report per pagina molto lunga o problematica: massimo indicativo 2000 parole;
- esempi `prima -> dopo`: 5-10, massimo 15 se necessario;
- se non ci sono modifiche rilevanti, il report deve spiegare perché la pagina è già valida.

Nel messaggio finale all'utente, non incollare tutto il report: indica i file generati e riassumi i punti principali.

Restituisci nel report:

- file o URL originale;
- nuovo file revisionato;
- report Markdown creato in cartella revisione;
- giudizio generale pagina: `Ottima`, `Buona`, `Ok`, `Da migliorare`, oppure `Da cambiare`;
- numero indicativo di interventi;
- categorie corrette;
- tabella H2 con giudizio, intervento, cosa cambierei e perché;
- 5-10 esempi rappresentativi originale -> nuovo, solo se ci sono modifiche rilevanti;
- sezioni lasciate invariate perché già buone;
- eventuali dati o passaggi da verificare manualmente;
- verdetto.

Scala giudizi:

- `Ottima`: italiano naturale, corretto, chiaro e coerente con Papernest; nessuna modifica.
- `Buona`: testo valido, con eventuali micro-fix locali.
- `Ok`: pubblicabile, ma migliorabile per ritmo, punteggiatura o naturalezza.
- `Da migliorare`: serve revisione linguistica evidente.
- `Da cambiare`: testo non adeguato per forma, tono, chiarezza o segnali AI/spam.

Formato consigliato tabella H2:

| Sezione | Giudizio | Intervento | Cosa cambierei | Perché | Modificato |
|---|---|---|---|---|---|
| H2: ... | Buona | Nessuno | Nulla | Testo chiaro e naturale | No |
| H2: ... | Da migliorare | Medio | Snellire apertura e togliere ripetizione | Frase lunga e tono meccanico | Sì |

Verdetti:

- `Pubblicabile`: solo micro-correzioni o nessun residuo importante.
- `Pubblicabile con attenzione`: testo migliorato, ma ci sono dati/fatti da verificare.
- `Da rivedere`: problemi strutturali di tono, chiarezza o qualità che richiedono intervento editoriale piu ampio.

## Checklist Finale

- [ ] Originale o sorgente non modificati.
- [ ] Nuovo file creato.
- [ ] Modifiche fatte solo dove migliorano davvero il testo.
- [ ] Report con giudizio generale e tabella per ogni H2.
- [ ] Testo visibile estratto prima e dopo se HTML; per URL, testo finale controllato contro estrazione.
- [ ] Regole `MUST` rispettate.
- [ ] Accenti, apostrofi, grammatica e punteggiatura controllati.
- [ ] Intro concreta e senza formule meta.
- [ ] H2 rispondono rapidamente alla promessa del titolo.
- [ ] Link non aggiunti o rimossi.
- [ ] Dati, prezzi, date, CTA e fonti invariati.
- [ ] Tono Papernest naturale e non AI-like.
- [ ] Diff coerente con una revisione linguistica.
