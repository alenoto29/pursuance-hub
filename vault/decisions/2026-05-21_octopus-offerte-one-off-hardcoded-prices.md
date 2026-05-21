# Octopus offerte: one-off page + hardcoded competitor prices

**Data**: 2026-05-21
**Status**: accepted
**Contesto**: `work/octopus-energy-offerte/` (nuova **Pagina offerte fornitore** Octopus, URL `/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/`)

Decisi due punti hard-to-reverse:

1. **Scope = one-off Octopus**, NON skill replicabile, NON dentro `fornitori-vert/` (categoria diversa, 4 sibling fissi `/luce/`, `/gas/`, `/luce-e-gas/`, `/contatti/`). Repo path top-level `work/octopus-energy-offerte/`. Skill-ify deferred a quando arriva 2° fornitore. Regola CLAUDE.md "three similar lines is better than premature abstraction".

2. **Source prezzi comparatore = yaml hardcoded curato manualmente**, NON pull da ARERA snapshot né da `costanti/` CSV. 16 offerte concorrenti (8 fornitori × fissa+variabile) in `_data/competitor_offers.yaml` con stima mensile calcolata su profilo canonical `225 kWh/mese luce + 117 Smc/mese gas` (riusato da `fornitori-vert/eni/` + `sorgenia/`). Refresh = manuale, ownership Alessandro.

## Alternative considerate

- **Pull ARERA raw XML + match nomi commerciali**: rifiutato, fuzzy match rischio + complessità mapping `display_name → arera_codes` non giustificata per 16 offerte stabili.
- **Skill `generate-fornitore-offerte` parametrizzata**: rifiutato, premature abstraction (1 solo fornitore richiesto).
- **5° sibling sotto `fornitori-vert/octopus-energy/`**: rifiutato, `fornitori-vert` ha sibling pattern fisso 4-URL (ADR `2026-05-06_fornitori-vert-4-sibling-pattern.md`).

## Conseguenze

- Prezzi drift se non refreshati. Setup proattivo: nota in `CLAUDE.md` locale del progetto con frequenza refresh consigliata (mensile o ad ogni cambio costanti).
- Se arriva 2° fornitore (Eni, A2A, ...) → re-evaluate skill-ification. Probabilmente il copia-incolla è OK fino a 3°. Oltre, skill.
- URL `/octopus-flex/` non ancora in `internal-linking-database.md` (override esplicito utente 2026-05-21); aggiungere a DB al go-live pagina.

## Link

- CONTEXT.md "Pagina offerte fornitore" (line 39-41)
- ADR `2026-05-06_fornitori-vert-4-sibling-pattern.md` (sibling categoria diversa)
- Memory `feedback_xy_links_must_be_in_db` (eccezione registrata: `/octopus-flex/` override)
