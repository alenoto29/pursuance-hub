# Spec: contract-data-steps

## ADDED Requirements

### Requirement: Step 1 — Intestatario
Dopo la selezione dell'offerta, lo step 1 SHALL raccogliere: nome e cognome intestatario, indirizzo di fornitura, flag "intestatario residente all'indirizzo di fornitura?" (sì/no) e ruolo intestatario (proprietario / affittuario / altro).

#### Scenario: Completamento step 1
- **WHEN** lo user compila tutti i campi e sceglie il ruolo
- **THEN** il funnel avanza allo step 2 conservando i dati nello stato

#### Scenario: Validazione step 1
- **WHEN** un campo obbligatorio è vuoto
- **THEN** il campo viene evidenziato con errore e il funnel non avanza

### Requirement: Step 2 — Conto corrente condizionale
Lo step 2 SHALL chiedere "il conto corrente è intestato all'intestatario della bolletta?": se sì SHALL richiedere solo l'IBAN; se no SHALL richiedere nome intestatario del conto + IBAN. L'IBAN SHALL essere validato client-side (formato IT, lunghezza, checksum mod-97).

#### Scenario: Conto intestato allo stesso
- **WHEN** lo user risponde sì
- **THEN** appare il solo campo IBAN

#### Scenario: Conto intestato ad altri
- **WHEN** lo user risponde no
- **THEN** appaiono campo nome intestatario del conto + campo IBAN

#### Scenario: IBAN invalido
- **WHEN** lo user inserisce un IBAN che fallisce il checksum mod-97
- **THEN** appare un errore specifico e il funnel non avanza

### Requirement: Step 3 — Documenti e codice fiscale
Lo step 3 SHALL far scegliere il tipo documento (carta d'identità / passaporto / patente) e raccogliere numero documento, data rilascio, data scadenza e codice fiscale. Il codice fiscale SHALL essere validato client-side con l'algoritmo ufficiale del carattere di controllo (nessuna tabella comuni richiesta).

#### Scenario: Scelta documento
- **WHEN** lo user seleziona un tipo documento
- **THEN** appaiono i campi numero, data rilascio, data scadenza

#### Scenario: Documento scaduto
- **WHEN** la data scadenza è nel passato
- **THEN** appare un errore e il funnel non avanza

#### Scenario: Codice fiscale invalido
- **WHEN** il CF inserito fallisce pattern o carattere di controllo
- **THEN** appare un errore specifico sotto il campo CF

### Requirement: Submit finale stub
Il completamento dello step 3 SHALL portare a una schermata di riepilogo con submit stub: validazione completa client-side, stato di conferma simulato, nessuna richiesta di rete e nessuna persistenza dei dati fuori dalla pagina. Lo stato finale NON SHALL dichiarare che l'attivazione è avvenuta.

#### Scenario: Submit
- **WHEN** lo user conferma il riepilogo
- **THEN** appare uno stato di presa in carico ("un esperto ti contatterà" o equivalente onesto) senza alcuna richiesta di rete

#### Scenario: Nessuna fuga di dati sensibili
- **WHEN** si ispeziona il network durante l'intero funnel
- **THEN** IBAN, dati documento e CF non compaiono in alcuna richiesta (né Google Apps Script, né Sheet, né altri endpoint)
