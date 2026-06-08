# report-journalist-finder: solo email reali scraped, no tier B pattern

**Data**: 2026-06-08
**Status**: accepted
**Contesto**: `work/team-kit/skills/report-journalist-finder/` (skill standalone team off-page, cross-market IT/ES/FR)

La skill recupera SOLO email tier A (scraped dal DOM di author page / pagina contatti, 100% reali). Esclude deliberatamente il **tier B** (pattern-predicted `nome.cognome@dominio`) che invece il PR engine accanto (`journalist-finder`) include. Se l'email non è trovata nel DOM → `email = "not_found"`, mai inventata.

## Perché

Trade-off precision vs recall risolto verso precision assoluta. La skill va a un team off-page **cross-market** (IT, ES, FR) che non ha il contesto per giudicare la confidence di un'email predetta: un tier B con `confirmed=false` rischia di essere mandato come se fosse verificato. Meglio `not_found` esplicito + ricerca manuale via LinkedIn che un indirizzo dedotto. Richiesta esplicita di Alessandro: "voglio mail 100% esistenti".

## Conseguenze

- Yield email basso atteso (testate big quasi mai pubblicano email autore) — le righe `not_found` restano nel CSV come target validi per ricerca manuale.
- Niente `02_email_patterns.py` (presente nel PR engine) in questa skill.
- Diverge dal modello Email tier A/B/C (CONTEXT.md): qui solo A o niente.

## Alternative considerate

- **Tier B come fallback** (modello PR engine): scartato — più recall ma rischio di email predette spacciate per reali da chi non conosce il modello tier.
- **Hunter.io free tier**: scartato a monte (Q2 brainstorming) — quota 25/mese + dipendenza API key per un team.

## Link

- Spec: `docs/superpowers/specs/2026-06-08-report-journalist-finder-design.md`
- Modello tier originale: `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`
