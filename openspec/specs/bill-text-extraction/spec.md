# bill-text-extraction Specification

## Purpose
Estrazione client-side del text-layer da PDF bolletta nel bundle Gutenberg switch-funnel (`work/seo/conversion-harness/landing/`): gate di qualità con degrado al percorso manuale, mapping dei soli campi confermati dall'inventory verso il prefill del wizard consumi. Il PDF non lascia mai il browser.
## Requirements
### Requirement: Estrazione text-layer client-side
Il bundle Gutenberg SHALL estrarre il testo da PDF bolletta con text-layer interamente nel browser, in vanilla JS senza librerie esterne, senza alcuna richiesta di rete: il file selezionato non SHALL mai lasciare il browser. L'estrattore MUST supportare stream FlateDecode (via `DecompressionStream` nativo), operatori testo Tj/TJ/'/" e mapping ToUnicode per font CID/Type0.

#### Scenario: PDF testuale valido
- **WHEN** lo user seleziona o trascina un PDF bolletta con text-layer (es. fixture Iren/E.ON/Plenitude)
- **THEN** l'estrattore produce testo leggibile in memoria senza che alcun byte del file venga inviato in rete

#### Scenario: Browser senza DecompressionStream
- **WHEN** il browser non espone `DecompressionStream`
- **THEN** il percorso upload degrada immediatamente al wizard manuale senza errori visibili in console

### Requirement: Gate qualità con degrado a manuale
L'estrazione SHALL passare un gate di qualità prima di qualsiasi prefill: lunghezza minima del testo estratto e presenza di almeno una label àncora di dominio (POD, PDR, kWh, Smc, consumo). Se il gate fallisce (foto, scansione, testo garbage da font senza ToUnicode, PDF corrotto, file sovradimensionato), il funnel SHALL instradare lo user al wizard manuale esistente senza vicolo cieco e senza promettere funzionalità future.

#### Scenario: PDF non testuale
- **WHEN** lo user carica un PDF immagine (es. `bolletta-luce-fac-simile.pdf`) o una foto
- **THEN** il funnel comunica che la lettura automatica non è riuscita e apre il wizard manuale con tutti i campi vuoti

#### Scenario: Testo estratto senza label di dominio
- **WHEN** il testo estratto supera la soglia di lunghezza ma non contiene alcuna label àncora
- **THEN** il gate fallisce e il funnel degrada al wizard manuale

### Requirement: Inventory campi per fixture prima del mapping
Il progetto SHALL documentare in `references/bill-fixtures-inventory.md`, per ogni fixture di `.tmp/raw-bills/`, quali campi sono presenti nel testo estratto e con quale pattern sono catturabili. Il mapping runtime MUST implementare esclusivamente pattern confermati dall'inventory su almeno una fixture reale.

#### Scenario: Pattern non confermato
- **WHEN** un campo non ha un pattern confermato nell'inventory
- **THEN** quel campo non viene estratto né prefillato, e resta compilabile solo manualmente nel wizard

### Requirement: Prefill editabile dei soli campi confermati
Sui campi confermati (al massimo: fornitore attuale, tipo fornitura luce/gas, consumo annuo, spesa), il funnel SHALL precompilare il wizard consumi con i valori estratti, mostrandoli come modificabili. Un campo senza match SHALL restare vuoto: il sistema non SHALL mai inventare o stimare valori a partire da un'estrazione fallita. Il funnel non SHALL avanzare automaticamente oltre la schermata su dati estratti non confermati dallo user.

#### Scenario: Estrazione parziale
- **WHEN** l'estrattore riconosce fornitore e consumo annuo ma non la spesa
- **THEN** il wizard si apre con fornitore e consumo precompilati e modificabili, spesa vuota, e lo user conferma prima di avanzare

#### Scenario: Correzione dello user
- **WHEN** lo user modifica un valore precompilato
- **THEN** il valore corretto sostituisce quello estratto in tutti i calcoli a valle (stima consumi, ranking offerte)

### Requirement: Vincoli bundle invariati
Il codice dell'estrattore inline SHALL rispettare i vincoli del bundle: zero carattere `$` nell'intero file (niente template literal, niente anchor `$` nelle regex), zero fetch, prefisso `swf-` su classi/ID, JS dentro `setTimeout` + try/catch. Il check `grep -c '\$' switch-funnel.html` MUST restituire 0.

#### Scenario: Check pre-deploy
- **WHEN** si esegue `grep -c '\$' landing/switch-funnel.html` dopo l'integrazione dell'estrattore
- **THEN** il risultato è 0 e il bundle non effettua alcuna richiesta di rete a runtime

### Requirement: Estrattore sviluppato e testato fuori dal bundle
L'estrattore SHALL esistere come modulo standalone committato (`landing/extract_pdf_text.js`) con harness di test locale che gira sulle fixture `.tmp/raw-bills/` confrontando l'output con `pdftotext` di riferimento. La versione inline nel bundle MUST essere generata copiando il modulo tra marker dedicati (`SWF_EXTRACTOR_START`/`SWF_EXTRACTOR_END`), mai editata a mano.

#### Scenario: Fixture assenti sul laptop
- **WHEN** l'harness di test gira senza `.tmp/raw-bills/` popolata
- **THEN** l'harness segnala le fixture mancanti e termina senza falsi verdi

#### Scenario: Aggiornamento estrattore
- **WHEN** il modulo standalone cambia
- **THEN** il blocco tra i marker nel bundle viene rigenerato dal modulo e i due non divergono
