## ADDED Requirements

### Requirement: Documentazione principi outreach
La skill `outreach-hub` SHALL documentare il processo e i principi di outreach (come scegliere giornalisti, target over DR, regole email tier A/B/C, "MAI inventare email", tono pitch) come riferimento autorevole per le altre skill della suite.

#### Scenario: Lettura principi
- **WHEN** un agente o l'utente apre la skill `outreach-hub`
- **THEN** trova i principi di outreach e i puntatori alle skill peer (`outreach-planner`, `journalist-finder`) senza duplicarne la logica esecutiva

### Requirement: Daily-enrich del DB dashboard
La skill `outreach-hub` SHALL ri-lanciare la discovery (via `journalist-finder`) sui topic già lavorati e far confluire i candidati nel DB dashboard tramite il contratto `contact-db-enrichment`.

#### Scenario: Trigger frase manuale
- **WHEN** l'utente scrive `espandi il database di PR`
- **THEN** la skill itera sui topic già presenti, lancia la discovery e arricchisce il DB dashboard con dedup

#### Scenario: Nessun cron
- **WHEN** non viene digitato il trigger frase
- **THEN** la skill NON parte automaticamente (nessuna schedulazione cron prevista)

### Requirement: Orchestrazione in-place delle skill peer
La skill `outreach-hub` SHALL invocare `outreach-planner` e `journalist-finder` per riferimento, senza spostarne o duplicarne i file.

#### Scenario: Routing peer
- **WHEN** la suite viene consultata via `personal/skills/ROUTING.md`
- **THEN** le 3 skill compaiono come voci peer e `outreach-hub` rinvia alle altre due ai rispettivi path esistenti
