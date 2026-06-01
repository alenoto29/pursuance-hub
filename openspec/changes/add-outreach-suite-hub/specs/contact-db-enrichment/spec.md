## ADDED Requirements

### Requirement: Upsert con dedup pre-insert
Il backend di `outreach-publishers` SHALL esporre un'operazione di upsert che, prima di ogni INSERT, verifica l'esistenza del contatto per email E per nome+cognome contro le righe esistenti, e salta l'inserimento se già presente.

#### Scenario: Contatto nuovo
- **WHEN** arriva un candidato la cui email e nome+cognome non sono nel DB
- **THEN** viene inserita una nuova riga giornalista

#### Scenario: Contatto già presente per email
- **WHEN** arriva un candidato con email già presente nel DB
- **THEN** l'inserimento è saltato (skip, nessun UPDATE della riga esistente)

#### Scenario: Contatto già presente per nome+cognome
- **WHEN** arriva un candidato senza match email ma con nome+cognome già presenti
- **THEN** l'inserimento è saltato

### Requirement: Idempotenza della run di enrichment
L'operazione di enrichment SHALL essere idempotente: ri-eseguire la stessa run non crea righe duplicate né altera contatti curati a mano.

#### Scenario: Re-run identica
- **WHEN** la stessa enrichment viene eseguita due volte di fila
- **THEN** la seconda esecuzione non aggiunge nuove righe

### Requirement: Tracciamento provenienza auto-added
Ogni riga inserita dall'engine di enrichment SHALL essere marcata via `enrichment_source = 'journalist-finder'` (colonna esistente); `created_at` (default DB) funge da data di aggiunta. Nessuna migrazione schema. Le righe curate a mano NON sono modificate.

#### Scenario: Marcatura riga auto-aggiunta
- **WHEN** l'engine inserisce un nuovo contatto
- **THEN** la riga ha `enrichment_source = 'journalist-finder'` e `created_at` valorizzata all'inserimento

#### Scenario: Endpoint dedicato
- **WHEN** l'engine chiama `POST /api/journalists/enrich`
- **THEN** l'upsert applica dedup+skip e marca la provenienza, distinto dal `POST /api/import/csv` manuale

### Requirement: Output unificato della discovery
`journalist-finder` SHALL far confluire i candidati nel DB dashboard tramite questo contratto, mantenendo la CSV per-topic come artefatto intermedio.

#### Scenario: Discovery topic-specifica
- **WHEN** l'utente lancia `espandi il database con giornalisti che parlano di <topic>`
- **THEN** i candidati popolano la CSV per-topic E confluiscono nel DB dashboard via upsert con dedup
