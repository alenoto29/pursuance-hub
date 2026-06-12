# Review Core

Reference compatta da caricare sempre per revisionare l'italiano di HTML o URL papernest. Usa gli altri file solo quando questa core non basta.

## Confine

Migliora solo la forma linguistica. Non cambiare cosa dice la pagina.

Puoi modificare:

- grammatica, accenti, apostrofi, concordanze, articoli, preposizioni;
- punteggiatura, sintassi, fluidita e ordine interno della frase;
- formulazioni goffe, robotiche, burocratiche o troppo colloquiali;
- micro-riscritture che mantengono identico contenuto informativo.

Non puoi modificare:

- fatti, dati, prezzi, date, numeri, condizioni, tempistiche, fonti;
- link, anchor, CTA, shortcode, placeholder, classi, id, CSS, JS;
- ordine sezioni, struttura HTML o intent SEO gia presente;
- claim commerciali, legali o tecnici.

Se un dato sembra sbagliato, segnalo `da verificare`; non lo correggo.

## Politica Di Intervento

Non cambiare per forza. Una modifica va fatta solo se migliora chiaramente correttezza, naturalezza, chiarezza, tono o ritmo senza cambiare contenuto.

Se un blocco è già buono, lascialo invariato e scrivi nel report `nessuna modifica necessaria`.

Scala giudizi oggettiva:

Valuta pagina e singoli H2 su prove osservabili, non su gusto personale. Usa:

- finding deterministici dello script;
- regole `MUST` di `papernest-editorial-guidelines.md`;
- controlli di `final-proofreading-checklist.md`;
- tono di `papernest-voice.md`;
- naturalezza e densita di `human-writing-guidelines.md` quando emergono segnali osservabili;
- benchmark Gold mirati;
- segnali di `italian-patterns.md` e `spam-ai-detection.md` quando emergono pattern meccanici.

Classifica problemi:

- `Critico`: errore certo di grammatica, accento, concordanza, apostrofo o formulazione che rende il testo non pubblicabile; violazione `MUST` evidente; ambiguità linguistica che altera o oscura il senso.
- `Medio`: frase molto lunga o contorta, keyword exact match innaturale, ripetizione forzata, tono non Papernest, filler AI, H2 che non riceve risposta chiara nell'apertura.
- `Minore`: micro-punteggiatura, scelta lessicale migliorabile, piccola rigidità, ritmo non ideale ma comprensibile.

Assegna giudizio:

- `Ottima`: 0 critici, 0 medi, massimo 1 minore; tono e struttura coerenti con riferimenti Papernest/Gold; nessun intervento necessario.
- `Buona`: 0 critici, massimo 1 medio o 3 minori; eventuali micro-fix locali.
- `Ok`: 0 critici, 2-3 medi o diversi minori ricorrenti; testo pubblicabile ma migliorabile.
- `Da migliorare`: almeno 1 critico linguistico, oppure 4+ medi, oppure apertura/H2 poco chiari rispetto alle regole Papernest; revisione necessaria.
- `Da cambiare`: piu critici, testo AI/spam evidente, keyword stuffing marcato, tono non pubblicabile o frasi ambigue in modo esteso; riscrivere la forma conservando il contenuto.

Se un problema è fattuale, SEO o commerciale, non usarlo per riscrivere: segnalo `da verificare`.

## Analisi Preliminare Oggettiva

Prima di riscrivere o scegliere riferimenti estesi, fai un'analisi iniziale basata sul report estratto.

Deve includere:

- tipo pagina: offerta, guida, numero verde/contatti, recensioni, confronto, fornitore, articolo;
- metriche principali: parole, frasi, media parole/frase, distribuzione frasi, heading, finding deterministici;
- segnali per intro: formule meta, link, concretezza, risposta immediata;
- segnali per H2: titolo naturale, risposta nei primi 2 paragrafi, keyword rigide, apertura;
- segnali linguistici: accenti, apostrofi, concordanze, preposizioni, punteggiatura, frasi lunghe;
- segnali tono: registro in "tu", burocratese, promozionalità, CTA aggressive;
- segnali AI/spam: filler, ripetizioni, strutture uniformi, keyword stuffing;
- giudizio preliminare pagina e per ogni H2 con motivi;
- lista dei riferimenti da aprire e motivo oggettivo.

Questa analisi guida cosa caricare e cosa modificare.

## Gate Di Approvazione

Dopo l'analisi preliminare, fermati. Non creare ancora il file `.italian-final.html` o `.italian-final.txt` e non applicare modifiche.

Crea prima:

- `<slug>.preliminary-analysis.md`

Il file deve includere:

- sorgente e cartella revisione proposta;
- metriche e giudizio preliminare;
- tabella H2 con giudizio, evidenza osservabile, livello intervento previsto e reference da usare;
- lista `Cosa cambierei e perché`, divisa per intro/H2/blocchi;
- lista `Cosa lascerei invariato e perché`;
- lista `Da verificare`, solo per dubbi fattuali/SEO/commerciali;
- sezione `Grill me sulle modifiche`: obiezioni, rischi e domande critiche sulle modifiche proposte;
- decisione richiesta: approvare tutto, approvare solo alcune modifiche, correggere il piano o fermarsi.

Nel messaggio chat, indica il file `.preliminary-analysis.md`, riassumi le proposte e chiedi conferma. Procedi alla riscrittura solo dopo approvazione esplicita dell'utente.

## Output Standard

- Originale intatto.
- Ogni revisione va in `output/<YYYY-MM-DD>__<slug>/`.
- Analisi preliminare obbligatoria: `<slug>.preliminary-analysis.md`.
- Input HTML: `<slug>.italian-final.html`.
- Input URL: `<slug>.italian-final.txt`, con testo revisionato in ordine di pagina.
- Report obbligatorio: `<slug>.report.md`.
- Estrazione visibile opzionale ma consigliata: `<slug>.visible-text.md`.
- Se la cartella esiste gia, usare `-v2` o chiedere conferma.

## Report E Token Budget

Il report deve essere abbastanza dettagliato da spiegare giudizio, modifiche e motivi, ma non deve diventare il focus del lavoro.

Includere sempre:

- nel report preliminare: analisi, piano modifiche, reference previste, `Grill me` e richiesta approvazione;
- sintesi pagina e verdetto;
- file generati;
- giudizio generale con 2-4 motivi;
- tabella di tutti gli H2 con giudizio, intervento, motivo e stato modificato/non modificato;
- modifiche principali raggruppate per categoria;
- esempi `prima -> dopo` rappresentativi, non ogni micro-correzione;
- blocchi lasciati invariati perché già validi;
- punti `da verificare`;
- QA finale.

Limiti consigliati:

- report normale: 800-1500 parole;
- pagine lunghe o problematiche: fino a 2000 parole;
- esempi: 5-10, fino a 15 solo se la pagina ha molti problemi diversi;
- per micro-fix ripetuti, raggruppare invece di elencare tutto.

Risparmio token/crediti:

- caricare sempre solo questa core all'inizio;
- usare `extract_html_text.py --compact` per analisi preliminare e scelta riferimenti;
- generare `--markdown` completo solo quando serve riscrivere/verificare, leggendo per H2 sulle pagine lunghe;
- aprire `caveman-token-policy.md` quando pagina >1500 parole, input URL, uso multi-AI o richiesta esplicita di risparmio crediti;
- aprire riferimenti estesi solo quando attivati dall'analisi preliminare;
- usare gli script per estrazione e Gold examples, senza incollare interi HTML/workbook in contesto;
- lavorare per sezioni/H2 sulle pagine lunghe;
- nella risposta chat finale riassumere, lasciando il dettaglio nel `.report.md`.

Se c'è conflitto tra risparmio token e qualità della revisione, vince la qualità.

## Procedura Minima

1. Estrarre testo visibile compatto:

   ```bash
   python3 scripts/extract_html_text.py <file.html|url> --compact
   ```

2. Eseguire analisi preliminare oggettiva.
3. Se serve dettaglio, salvare report completo senza caricarlo tutto in contesto:

   ```bash
   python3 scripts/extract_html_text.py <file.html|url> --markdown
   ```

4. Decidere quali riferimenti estesi aprire usando la matrice sotto.
5. Classificare pagina: offerta, guida, numero verde/contatti, recensioni, confronto, fornitore, articolo.
6. Creare la cartella revisione in `output/<YYYY-MM-DD>__<slug>/`.
7. Scrivere `<slug>.preliminary-analysis.md` con piano modifiche e sezione `Grill me sulle modifiche`.
8. Fermarsi e chiedere approvazione. Non riscrivere ancora.
9. Dopo approvazione, aprire solo i riferimenti confermati/necessari.
10. Se `human-writing-guidelines.md` e attivo, fare il passaggio scrittura naturale su intro/H2: utilita prima, specificita senza inventare, taglio filler, decisione lascia invariato/micro-fix/riscrittura mirata.
11. Se input HTML, copiare l'originale nel file output `.italian-final.html` dentro la cartella revisione.
12. Se input URL, creare un `.italian-final.txt` strutturato con titolo, heading/sezioni e testo revisionato; non ricostruire HTML.
13. Riscrivere solo testo visibile e attributi visibili approvati, senza cambiare il contenuto.
14. Rieseguire estrazione sul nuovo file se HTML; se URL, rileggere il `.txt` contro il report di estrazione.
15. Confrontare originale/output e verificare che le modifiche siano solo linguistiche.
16. Consegnare file output + report `.md` con analisi, giudizio generale e giudizio per ogni H2.

## Riferimenti

Gerarchia:

1. Richiesta utente + HTML/URL sorgente: fonte primaria del contenuto.
2. Questo file `review-core.md`: procedura e regole minime.
3. `caveman-token-policy.md`: aprire per pagine >1500 parole, input URL, lavoro multi-AI/adapters o richiesta di risparmio token/crediti.
4. `papernest-editorial-guidelines.md`: aprire quando l'analisi segnala possibile violazione `MUST`, intro/meta/link, H2 che non risponde, keyword exact match, grassetti, tono normativo o struttura editoriale.
5. `final-proofreading-checklist.md`: aprire quando ci sono finding su accenti/apostrofi, dubbi di concordanza, preposizioni, punteggiatura o almeno 2 problemi linguistici medi.
6. `html-visible-text.md`: aprire quando ci sono custom element, tabelle, CTA, attributi visibili, placeholder, testo spezzato o dubbi su cosa vada modificato.
7. `papernest-voice.md`: aprire quando il giudizio tono è `Ok` o peggiore, compaiono burocratese, registro `Lei/Voi`, CTA aggressive o tono troppo promozionale.
8. `human-writing-guidelines.md`: aprire quando il testo e corretto ma generico, il ritmo e uniforme, compaiono filler, falsa importanza, claim vaghi, keyword-query o strutture sintattiche ripetitive.
9. `papernest-gold-italian-examples.xlsx`: usare via script dopo la classificazione pagina; `numero_verde` per contatti/assistenza, `general` per calibrazione tono. Non caricare il workbook intero.
10. `italian-patterns.md` e `spam-ai-detection.md`: aprire quando media parole/frase > 28, molte frasi `very_long`, AI_PHRASES/filler, ripetizioni, heading spammy o keyword stuffing.
11. `italian-exemplars.md`: aprire solo se, dopo core + Gold/reference mirate, resta un dubbio serio sul ritmo italiano generale.

## Regole Editoriali Minime

- Intro: niente formule meta tipo "in questa guida", "in questo articolo", "qui sotto trovi".
- Intro: deve essere concreta, ma non aggiungere nuove informazioni rispetto al sorgente.
- Link in intro: segnala se problematici, ma non rimuoverli automaticamente.
- H2/H3: correggi solo grammatica, naturalezza e punteggiatura; non cambiare strategia SEO.
- Tono: pratico, chiaro, vicino all'utente, non aggressivo.
- Scrittura naturale: informazione utile prima della cornice, specificita senza inventare, niente preamboli o chiusure generiche.
- Normativa: tono sobrio e tecnico-accessibile.
- Keyword: se rigida, rendila naturale con articoli/preposizioni senza cambiare intent.
- Punteggiatura: due punti solo per elenco o schema "termine: spiegazione"; dopo `:` niente maiuscola salvo nomi propri/sigle.
- Grassetti: non aggiungere o rimuovere formattazione salvo micro-fix interno al testo.
- Evita filler: "in pratica", "senza intoppi", "è importante sottolineare", "nell'attuale panorama", "in questo contesto".

## Controlli Linguistici

1. Accenti e apostrofi: perché, poiché, però, può, più, già, qualità, qual è, un po'.
2. Concordanze: soggetto-verbo, nome-aggettivo, singolare/plurale.
3. Preposizioni e articoli: evitare frasi tronche o keyword secche.
4. Verbi: modo/tempo coerente, niente costrutti ambigui.
5. Sintassi: spezzare o riordinare frasi lunghe solo se il significato resta uguale.
6. Punteggiatura: niente virgole meccaniche, due punti abusati o punti e virgola bruschi.
7. Naturalezza: eliminare traduzioni letterali, ripetizioni locali, struttura troppo uniforme.

## Uso Dei Gold Examples

Non aprire tutto il workbook se non serve.

Usa:

```bash
python3 scripts/extract_gold_examples.py --type numero_verde --limit 3
```

oppure:

```bash
python3 scripts/extract_gold_examples.py --type general --limit 3
```

Serve solo per ritmo e tono, non per copiare contenuti.

## QA Finale

- [ ] Originale non modificato.
- [ ] Cartella revisione creata in `output/<YYYY-MM-DD>__<slug>/`.
- [ ] Nuovo file revisionato creato.
- [ ] Report `.md` creato.
- [ ] Analisi preliminare `.preliminary-analysis.md` creata e approvata prima della riscrittura.
- [ ] Nessuna modifica inventata solo per cambiare.
- [ ] Report con giudizio generale e giudizio per ogni H2.
- [ ] Nessun dato/fatto/link/CTA cambiato.
- [ ] Solo testo visibile modificato.
- [ ] Regole minime rispettate.
- [ ] Estrazione post-revisione eseguita se output HTML; controllo manuale contro report se output `.txt`.
- [ ] Diff coerente con revisione linguistica.
