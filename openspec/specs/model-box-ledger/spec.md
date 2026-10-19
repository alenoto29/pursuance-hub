# model-box-ledger Specification

## Purpose
TBD - created by archiving change add-model-box-v0. Update Purpose after archive.
## Requirements
### Requirement: Tabella jobs
La scatola SHALL scrivere una riga nella tabella SQLite `jobs` per ogni tentativo, inclusi cache hit, tier saltati e run fermati dal tetto, con: `run_id`, `attempt`, `created_at` UTC, `class`, `tier`, `provider`, `account`, `model`, `status` (`ok`, `rejected`, `error`, `cached`, `budget`, `skipped`), `tokens_in`, `tokens_out`, `duration_ms`, `error_reason`, `error` e `prompt_hash`.

#### Scenario: Run con escalation
- **WHEN** un job è rifiutato su T1 e accettato su T3
- **THEN** la tabella contiene due righe con lo stesso `run_id`, `attempt` 1 e 2, stati `rejected` e `ok`

### Requirement: Niente contenuti nel ledger
La tabella `jobs` MUST NOT contenere il testo dei prompt né delle risposte, né credenziali o percorsi delle home degli account; il prompt è identificato solo dal suo hash e l'account da un'etichetta (es. `A`, `B`).

#### Scenario: Ispezione del ledger
- **WHEN** si legge una riga di `jobs` per un job personale
- **THEN** compaiono solo hash, etichette e numeri, nessun testo del prompt

### Requirement: Primo pezzo del DB condiviso
Il ledger SHALL vivere in un file SQLite unico della macchina fuori da git, in modalità WAL, dove la scatola possiede solo le tabelle `jobs`, `box_cache` e `box_cooldown`; la scatola MUST creare le sue tabelle se mancano e MUST NOT modificare tabelle di altri.

#### Scenario: Primo avvio
- **WHEN** `box run` parte e il file del DB non esiste
- **THEN** il file viene creato con le tre tabelle della scatola e il job prosegue

### Requirement: Consumo visibile
Il comando `box stats` SHALL mostrare, da ledger e registro di quota, i token per tier e per account di oggi e degli ultimi 7 giorni, le chiamate T4 di oggi rispetto al tetto, gli account in cooldown con la scadenza e l'ultima quota osservata per provider; una quota mai osservata MUST apparire come «ignota».

#### Scenario: Codex senza dati di quota
- **WHEN** nessuna chiamata Codex ha mai restituito informazioni sui limiti
- **THEN** `box stats` mostra i token consumati dagli account A e B e quota «ignota» per entrambi

