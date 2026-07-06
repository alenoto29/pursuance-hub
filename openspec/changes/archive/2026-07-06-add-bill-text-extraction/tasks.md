# Tasks: add-bill-text-extraction

## 1. Ricognizione fixture

- [x] 1.1 Verificare presenza fixture in `work/conversion-harness/.tmp/raw-bills/` (se assenti, recuperarle prima di procedere — sono la base di tutto)
- [x] 1.2 Generare output `pdftotext` di riferimento per ogni fixture in `.tmp/extracted-text/<slug>.txt` (ground truth per l'harness)
- [x] 1.3 Ispezionare struttura PDF delle fixture (xref classico vs xref stream, filtri usati, font CID sì/no) e annotare in nota tecnica — risolve Open Question D2 e dimensiona il parser

## 2. Estrattore standalone

- [x] 2.1 Creare `landing/extract_pdf_text.js`: parsing xref/oggetti + FlateDecode via DecompressionStream (scrittura `$`-free fin da subito, regole design D5)
- [x] 2.2 Aggiungere parsing content stream: operatori Tj/TJ/'/" con stringhe `(...)` e `<hex>`
- [x] 2.3 Aggiungere supporto ToUnicode CMap (bfchar/bfrange) per font CID/Type0
- [x] 2.4 Creare harness Node locale (`landing/test_extract_pdf_text.mjs`) che gira su ogni fixture e confronta con ground truth 1.2; fixture mancanti → messaggio chiaro, niente falsi verdi
- [x] 2.5 Verde su tutte le fixture testuali; `bolletta-luce-fac-simile.pdf` deve fallire il gate (caso negativo atteso)

## 3. Inventory campi (decide COSA tirare da ciascuna bolletta)

- [x] 3.1 Compilare `references/bill-fixtures-inventory.md`: per fixture → supplier, luce/gas, text-extractable, campi visibili nel testo estratto, pattern regex proposto per campo (senza anchor `$`)
- [x] 3.2 Review con Alessandro: confermare quali campi prefillare (max: fornitore, tipo fornitura, consumo annuo, spesa) — gate umano prima del mapping → **deciso: tipo fornitura + consumo annuo + fornitore; spesa solo Iren (annua/12)**

## 4. Gate qualità + mapping

- [x] 4.1 Implementare gate qualità nell'estrattore: soglia lunghezza testo + label àncora (POD/PDR/kWh/Smc/consumo) + limite dimensione file + feature-detect DecompressionStream
- [x] 4.2 Implementare mapping testo → campi con i soli pattern confermati in 3.2; campo senza match = vuoto, mai stimato
- [x] 4.3 Estendere harness Node con casi mapping per fixture (valori attesi espliciti per campo)

## 5. Integrazione bundle

- [x] 5.1 Aggiungere marker `SWF_EXTRACTOR_START`/`SWF_EXTRACTOR_END` in `switch-funnel.html` e script di iniezione (`landing/build_extractor.py`, riuso pattern `build_catalog.py`) che copia il modulo standalone tra i marker
- [x] 5.2 Sostituire lo stub OCR: dropzone → `analyzeBill` → schermata conferma `swf-s-bill` (tipo+consumo editabili) → prefill form spesa (fornitore, spesa se Iren), oppure degrado a manuale; nessun auto-advance su dati estratti
- [x] 5.3 Aggiornare copy percorso upload (rimosso "sarà disponibile a breve"; messaggio onesto su fallimento lettura) — gate ppn-design-system su stati/messaggi visibili
- [x] 5.4 Check vincoli bundle: `grep -c '\$' landing/switch-funnel.html` → 0; zero fetch a runtime (0 richieste durante analyzeBill, verificato con performance resource timing); JS sintassi OK (node --check sui 3 blocchi); prefisso `swf-`; gate ppn-design-system PASS (nessun CSS nuovo)

## 6. Verifica end-to-end + docs

- [x] 6.1 Test manuale browser (desktop + mobile 390px): Iren → bill screen 4314 kWh/Luce → spesa 87€ + fornitore Iren prefillati → offerte con "4314 kWh"; E.ON luce/gas + Plenitude corretti (49-94ms); fixture immagine → gate respinge + messaggio + percorso manuale; zero errori console
- [x] 6.2 Aggiornare `landing/README.md` (sezione upload: come funziona, come rigenerare l'inline, peso bundle, harness locale) e `NEXT_STEPS.md` (step 1-2-4-5 assorbiti da questa change)
- [x] 6.3 Quiz report per Alessandro (throwaway, non committare): cosa è cambiato nel bundle, come funziona l'estrattore, perché i vincoli → `.tmp/quiz-report-add-bill-text-extraction.md`
