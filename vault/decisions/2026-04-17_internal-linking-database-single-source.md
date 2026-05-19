# Internal linking database = single source of truth

**Data**: 2026-04-17
**Status**: accepted
**Contesto**: link interni papernest.it cross-skill

File `work/internal-linking-database.md` (664 pagine, anchor suggeriti) è la **fonte autorevole unica** per scegliere link interni in qualsiasi contenuto generato verso papernest.it (schede offerta, pagine verticali, x-or-y, off-page, whale).

Ogni skill che inserisce link interni DEVE verificare URL esiste in questo file prima di scrivere il link.

## Perché

- Drift storico: pagine x-or-y avevano 9 URL papernest.it errati (404 o cannibalizzazione) — corretti 2026-05-18
- Skill multiple generano contenuti in parallelo → senza fonte unica = link rotti + cannibalizzazione
- 664 pagine = troppe per memoria umana o LLM scarse

## Alternative considerate

- Link pool dentro `spec_offerte_ready/references/link_pool.md` → rifiutato come single source (scope è solo schede offerta, non cross-skill)
- Crawl live papernest.it ad ogni run → rifiutato (latenza + rate limit + URL ≠ canonical)
- LLM-suggested links → rifiutato (hallucination rate alto, vedi memory `feedback_xy_links_must_be_in_db`)

## Conseguenze

- Skill in `personal/skills/ROUTING.md` che generano contenuti papernest.it devono leggere `internal-linking-database.md` come pre-step
- File è authoritative — aggiornato manualmente quando papernest.it cambia struttura
- ADR superseda solo con migrazione a sorgente automatizzata (es. sitemap.xml + crawl curato)
