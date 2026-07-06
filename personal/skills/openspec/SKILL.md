---
name: openspec
description: Spec-driven development via OpenSpec CLI. Attiva quando l'utente dice "openspec", "proponi una change", "spec-driven", "crea proposal/spec/tasks", o vuole gestire change proposals strutturate (proposal + specs + design + tasks) prima di scrivere codice. NON attivare per generazione skill interne (usa skill-builder) o spec ADR vault.
---

# openspec

## Intent
Gestire change spec-driven con la CLI `@fission-ai/openspec` (installata globale, `~/.local/bin/openspec`, v1.3.1). Ogni feature = cartella `openspec/changes/<nome>/` con `proposal.md` + `specs/` + `design.md` + `tasks.md`. Allinearsi su COSA costruire prima di scrivere codice.

## Gotchas
- Node ≥ 20.19 richiesto. Macchina ok (v25.6.0).
- `openspec init` è **per-progetto**: scrive slash command (`/opsx:propose`, `/opsx:apply`, `/opsx:archive`, `/opsx:new`, `/opsx:continue`, `/opsx:verify`, `/opsx:onboard`) + istruzioni AI dentro il progetto. NON globale.
- Dopo upgrade pacchetto → `openspec update` in ogni progetto per rigenerare slash command.
- Telemetria anonima attiva di default. Opt-out: `export OPENSPEC_TELEMETRY=0` o `export DO_NOT_TRACK=1`.
- Pacchetto npm = `@fission-ai/openspec` (scoped). NPM prefix utente = `~/.local` (no sudo). `openspec` plain su registry = 0.0.0 (sbagliato).
- Lo slash command `/opsx:*` lo invoca l'utente in chat dopo `init` — NON è una Skill di questo repo. Questa skill guida la CLI + spiega il flusso.
- NON usare per skill interne del repo (→ skill-builder) né per ADR (`vault/decisions/`).

## Runtime Rules (max 8)
1. Verificare se progetto ha già `openspec/` (`ls openspec/`). Se no e l'utente vuole iniziare → `openspec init` nella root del progetto.
2. Mai reinizializzare se `openspec/` esiste già — usare `openspec update`.
3. Flusso change: **propose → apply → archive**. Non saltare la proposal.
4. Prima di implementare leggere `openspec/changes/<nome>/proposal.md` + `tasks.md`.
5. `openspec validate` prima di apply/archive per change con spec.
6. `openspec list` / `openspec list --specs` per stato corrente.
7. Output CLI = fonte di verità su path generati: leggerlo, non assumere.
8. High-reasoning model raccomandato (Opus) per propose/apply.

## Test Prompt
"Inizializza openspec in work/seo/lead-gen e proponi una change per aggiungere export CSV"
→ atteso: `openspec init` in `work/seo/lead-gen/`, poi guida a `/opsx:propose` o creazione manuale `openspec/changes/add-csv-export/`.

## Input
- Progetto target (path) + idea della feature/change.

## Workflow
1. **Detect**: `ls <progetto>/openspec/ 2>/dev/null`. Assente → step 2. Presente → step 3.
2. **Init**: `cd <progetto> && openspec init` (genera scaffold + slash command per Claude Code).
3. **Propose**: utente lancia `/opsx:propose "<idea>"` in chat → crea `openspec/changes/<nome>/` (proposal.md, specs/, design.md, tasks.md).
4. **Review**: leggere proposal + tasks, allineare con utente (gate umano).
5. **Apply**: `/opsx:apply` → implementa tasks da `tasks.md`.
6. **Validate**: `openspec validate <change>` (no errori spec).
7. **Archive**: `/opsx:archive` → sposta in `openspec/changes/archive/<data>-<nome>/`, aggiorna spec principali.

## CLI reference
```bash
openspec init [path]              # scaffold + slash command nel progetto
openspec update [path]            # rigenera istruzioni/slash command (post-upgrade)
openspec list                     # change attive
openspec list --specs             # spec
openspec view                     # dashboard interattiva
openspec show <item>              # mostra change o spec
openspec validate [item]          # valida change/spec
openspec change                   # gestione proposte
openspec archive [change]         # archivia change completata
openspec config                   # config globale (es. profile)
```

## Output
- Scaffold `openspec/` nel progetto + change cartelle. Niente output in questo repo se non richiesto.

## QA Gates
- [ ] `openspec/` esiste nel progetto target (init eseguito una sola volta).
- [ ] proposal.md rivisto con utente prima di apply (gate umano).
- [ ] `openspec validate` passa prima di archive.
- [ ] Path generati letti dall'output CLI, non assunti.
