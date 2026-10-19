# model-box-providers Specification

## Purpose
TBD - created by archiving change add-model-box-v0. Update Purpose after archive.
## Requirements
### Requirement: Adapter per livello
La scatola SHALL avere un adapter per ogni provider: T1 Ollama locale (modello dal config), T3 Codex via `codex exec`, T4 Claude via `claude -p`; ogni adapter MUST restituire testo, token in/out e durata, e MUST NOT eseguire tool, comandi o scritture di file per conto del modello. Ollama cloud e provider cloud gratuiti MUST NOT essere usati in v0.

#### Scenario: Provider non installato
- **WHEN** Ollama non è in esecuzione
- **THEN** il tier T1 risulta non disponibile e il job prosegue sul tier successivo della classe senza errore

### Requirement: Codex sempre in sandbox esplicita
L'adapter T3 SHALL lanciare `codex exec` con `--sandbox read-only`, `--ephemeral` e `--skip-git-repo-check`, con prompt su stdin, `CODEX_HOME` dell'account scelto e cartella di lavoro temporanea vuota; MUST rifiutare di partire se gli argomenti non contengono la sandbox esplicita, MUST rimuovere `OPENAI_API_KEY` dall'ambiente figlio e MUST NOT usare il login con device code.

#### Scenario: Argomenti senza sandbox
- **WHEN** il comando costruito per Codex non contiene `--sandbox read-only`
- **THEN** l'adapter solleva un errore prima di avviare il processo

#### Scenario: Ambiente figlio pulito
- **WHEN** la shell dell'utente ha `OPENAI_API_KEY` impostata
- **THEN** il processo `codex exec` parte senza quella variabile

### Requirement: Claude senza tool e solo su abbonamento
L'adapter T4 SHALL lanciare `claude -p` con `--output-format stream-json`, `--tools ""`, configurazione MCP vuota e rigorosa, slash command disattivati, nessuna sorgente di impostazioni e nessuna persistenza di sessione; MUST rimuovere `ANTHROPIC_API_KEY` dall'ambiente figlio e MUST fermare il job con errore `billing` se la CLI dichiara un'autenticazione diversa dal login abbonamento.

#### Scenario: Autenticazione a pagamento
- **WHEN** la riga `init` dello stream riporta una sorgente di API key diversa da `none`
- **THEN** il job si ferma con errore `billing` e nessuna risposta viene usata

#### Scenario: Limite abbonamento raggiunto
- **WHEN** la CLI risponde con il messaggio di limite raggiunto
- **THEN** l'errore è classificato `quota_exhausted`

### Requirement: Pool di account con cooldown
La scatola SHALL ordinare gli account di un provider mettendo in fondo quelli in cooldown (il più vicino alla scadenza per primo), MUST mettere in cooldown un account su errore `rate_limit` o `quota_exhausted` per il tempo di reset letto dall'errore oppure 5 minuti, con tetto di 1 ora, e MUST conservare i cooldown tra un run e l'altro.

#### Scenario: Primo account esaurito
- **WHEN** l'account ChatGPT A riceve `quota_exhausted` durante un job T3
- **THEN** lo stesso job prova l'account B e i run successivi entro il cooldown partono da B

#### Scenario: Reset dichiarato assurdo
- **WHEN** l'errore dichiara un reset tra 9.999.999 secondi
- **THEN** il cooldown dura al massimo 1 ora

### Requirement: Classificazione errori
Ogni errore di provider SHALL essere classificato in un motivo (`auth`, `billing`, `rate_limit`, `quota_exhausted`, `overloaded`, `server_error`, `timeout`, `context_overflow`, `model_not_found`, `content_policy_blocked`, `format_error`, `local_memory`, `local_error`, `unknown`) con le azioni `retryable`, `should_rotate_credential`, `should_fallback`, come nella tabella StarNet portata; solo i motivi transitori MUST essere ritentati, al massimo una volta sullo stesso provider.

#### Scenario: Quota settimanale esaurita
- **WHEN** Codex risponde 429 con codice `usage_limit_reached`
- **THEN** il motivo è `quota_exhausted`, non viene ritentato sullo stesso account e l'account viene ruotato

#### Scenario: Timeout transitorio
- **WHEN** Ollama va in timeout
- **THEN** il tentativo viene ripetuto una volta sullo stesso provider prima di considerare il tier non disponibile

### Requirement: Quota osservata
La scatola SHALL registrare limiti e tempi di reset solo quando un provider li comunica (eventi JSON di `codex exec`, messaggi di limite di Codex o Claude), interpretando i formati di reset RFC3339, durata stile Go, epoch secondi ed epoch millisecondi; una quota mai comunicata MUST risultare «ignota», mai disponibile.

#### Scenario: Reset in formato durata
- **WHEN** un errore di limite riporta un reset di `6m0s`
- **THEN** il reset registrato è 6 minuti dopo l'osservazione e il cooldown dell'account dura fino a quel momento

#### Scenario: Nessuna informazione
- **WHEN** nessuna chiamata ha mai comunicato limiti per un account
- **THEN** `box stats` mostra quota «ignota» per quell'account

### Requirement: Attribuzione MIT
Ogni file portato da StarNet SHALL riportare in testa il file d'origine e il commit, e `machine/box/NOTICE` MUST contenere copyright e testo della licenza MIT di StarNet.

#### Scenario: Revisione dei file portati
- **WHEN** si apre `machine/box/box/credpool.py`
- **THEN** l'intestazione cita `sidecar/credpool.js` di androoAGI/starnet e il NOTICE contiene la licenza MIT

