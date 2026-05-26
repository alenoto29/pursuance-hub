# Grafo-sito: split in tre layer (CMS, crawl, editorial)

**Data**: 2026-05-26
**Status**: accepted
**Contesto**: integrazione Screaming Frog crawl in entity/

CONTEXT.md ora distingue tre rappresentazioni della struttura papernest.it:
1. **Grafo-sito CMS** — export WordPress (entity/data/*_v2.json), descrittivo "cosa WP dichiara"
2. **Grafo-sito crawl** — Screaming Frog (entity/export/sf/<date>/sf.db), descrittivo "cosa Googlebot vede"
3. **Internal linking database** — work/internal-linking-database.md, prescrittivo "cosa dovremmo linkare"

## Perché

- CMS layer è cieco al rendering (plugin, JS, lazy load) → diverge da realtà
- Linking DB manuale ha drift (5+ settimane sguarnito al 2026-05-26)
- SF crawl è ground truth per Googlebot ma costoso (crawl manuale)
- Tre layer rispondono a tre domande diverse — collassarli = perdita info

## Alternative considerate

- Solo CMS (status quo pre-2026-05-26): rifiutato per cecità rendering
- Solo SF: rifiutato perché perdiamo intent CMS + history WP body diff
- SF rimpiazza linking DB: rifiutato perché anchor brand-aligned servono override editoriali

## Conseguenze

- CONTEXT.md "Lingua — Grafo-sito" splittata in 3 voci (fatto 2026-05-26)
- Skill che generano contenuti consumano `internal-linking-database` (output derivato — ADR 2026-05-26 separata)
- `entity/` ospita entrambi CMS pipeline (00-03) e SF pipeline (04+)
- Re-discutere SOLO se: appare quarta sorgente (es. GSC URL inspection API) o fusione con KG-codice
