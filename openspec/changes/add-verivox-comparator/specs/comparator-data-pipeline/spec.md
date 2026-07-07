# Spec: comparator-data-pipeline

## ADDED Requirements

### Requirement: Dataset generato deterministicamente da fonti verificabili
Lo script `build_comparator_data.py` SHALL produrre `comparator_data.json` leggendo esclusivamente: ultimo snapshot ARERA non vuoto in `work/seo/arera/`, `Italy O&R __ Ops offers overview.xlsx`, `commenti social fornitori (2).xlsx`, e i file curati `curated/ratings.json`, `curated/providers.json`, `curated/radar_scores.json`. Due esecuzioni sugli stessi input MUST produrre output identico. Nessun valore numerico può essere generato fuori dallo script.

#### Scenario: Run riproducibile
- **WHEN** lo script viene eseguito due volte sugli stessi file di input
- **THEN** i due `comparator_data.json` sono byte-identici

#### Scenario: Snapshot ARERA vuoto
- **WHEN** la directory snapshot più recente non contiene XML MLIBERO
- **THEN** lo script la salta, usa la più recente non vuota e stampa un warning con la data usata

#### Scenario: Snapshot stale
- **WHEN** lo snapshot usato è più vecchio di 30 giorni
- **THEN** lo script stampa un warning ma completa il run

### Requirement: Selezione offerte curata e deterministica
Per ogni fornitore incluso, per ogni commodity (luce, gas) e pricing_type (fisso, variabile), lo script SHALL selezionare al massimo 1 offerta: quella domestica (residente, attivabile) con stima mensile più bassa calcolata con la formula materia+CCV sul consumo di riferimento. I fornitori inclusi sono l'intersezione tra presenza nello snapshot ARERA e disponibilità di recensioni/rating. Per i partner, prezzi e CCV MUST venire dal foglio O&R `Energy` (fonte di verità Ops), non dall'XML ARERA, quando entrambi presenti.

#### Scenario: Fornitore con molte varianti
- **WHEN** un fornitore ha 12 offerte luce fisse domestiche nello snapshot
- **THEN** nel dataset compare solo la più economica per la stima di riferimento

#### Scenario: Fornitore senza recensioni
- **WHEN** un fornitore è nello snapshot ARERA ma non ha né sheet commenti né rating raccolto
- **THEN** non compare nel dataset

#### Scenario: Prezzo partner divergente
- **WHEN** per un'offerta partner il prezzo O&R differisce dall'XML ARERA
- **THEN** il dataset usa il valore O&R e logga la divergenza

### Requirement: Dataset completo per il rendering client-side
`comparator_data.json` SHALL contenere per ogni offerta: fornitore, slug, partner flag, nome offerta, commodity, pricing_type, prezzo unitario (o spread), CCV mensile, fasce (monoraria/bioraria/multioraria), flag verde, condizioni contrattuali (durata, garanzia prezzo, modalità attivazione/pagamento — dalle descrizioni ARERA), URL offerta. E per ogni fornitore: rating medio + numero recensioni + voti per cluster (con URL pagina `/recensioni/` sorgente), top N commenti social normalizzati (testo, autore, piattaforma, URL fonte), scheda provider, punteggi radar (con campo source `xoy` o `derived`). Più il blocco config: PUN/PSV correnti, parametri componenti regolate (metodologia O&R), tariffa di riferimento benchmark, data snapshot.

#### Scenario: Colonne commenti disallineate
- **WHEN** uno sheet commenti usa TEXT/AUTHOR/PLATFORM e un altro commento/autore/social
- **THEN** la normalizzazione mappa entrambi allo stesso schema e nessun commento perde il link fonte

#### Scenario: Commento senza fonte
- **WHEN** un commento nello xlsx non ha SOURCE_URL
- **THEN** viene escluso dal dataset (mai recensioni non verificabili in pagina)

### Requirement: Dati curati datati e sourced
Ogni file `curated/*.json` SHALL avere `collected_at` (data raccolta) e, per ogni valore, l'URL o riferimento sorgente. Lo script MUST stampare un warning se `collected_at` è più vecchio di 90 giorni.

#### Scenario: Rating stale
- **WHEN** `ratings.json` ha collected_at di 4 mesi fa
- **THEN** il run completa con warning esplicito che invita a rinfrescare la raccolta

### Requirement: Iniezione nel bundle con guardie
Lo step di build SHALL iniettare `comparator_data.json` nel `<script>` del bundle e MUST fallire (exit 1) se il bundle risultante contiene il carattere `$` o supera 500KB.

#### Scenario: Dollaro nel dataset
- **WHEN** un nome offerta contiene `$`
- **THEN** la build fallisce con messaggio che indica il campo incriminato
