# Skill Routing

Tabella di routing: keyword/intent → skill da usare.

**Colonna Model**: tier consigliato per la skill. `opus-xhigh` = ragionamento/ambiguità/long-horizon, `sonnet` = esecuzione deterministica I/O→output, `haiku` = lookup/Q&A semplice. Parent orchestrator può comunque fare fan-out di step deterministici a `sonnet` anche dentro skill `opus-xhigh`.

| # | Trigger | Skill | Path | Model |
|---|---|---|---|---|
| 1 | Prompt lungo/ambiguo | **prompt-optimizer** | `personal/skills/prompt-optimizer/SKILL.md` | opus-xhigh |
| 2 | "Crea una skill" / "nuova skill per X" | **skill-builder** | `personal/skills/skill-builder/SKILL.md` | opus-xhigh |
| 3 | Problema da scomporre / debugging | **problem-solver** | `personal/skills/problem-solver/SKILL.md` | opus-xhigh |
| 4 | **Qualsiasi output HTML/CSS per papernest.it** | **ppn-design-system** | `personal/skills/ppn-design-system/SKILL.md` — gate obbligatorio, leggere `work/design-system/CLAUDE.md` prima di scrivere codice | opus-xhigh |
| 5 | Messaggio Telegram / "coffee" / "report" | **morning-coffee** | `personal/skills/morning-coffee/SKILL.md` — 5 digest: ai-breakthroughs, ai-philosophy, ai-neuroscience, arch-digest, seo-digest | sonnet |
| 6 | "Stato progetti" / "log" / "segretario" | **secretary** | `personal/skills/secretary/SKILL.md` | sonnet |
| 7 | "whale" / "offpage" / "articolo papernest" | **whale-offpage-seo** | `work/off-page/skills/off-page-skill/SKILL.md` | opus-xhigh |
| 8 | Task in `study/python/` | **exercise-reviewer** | `study/python/skills/exercise-reviewer/SKILL.md` — MAI scrivere codice per Alessandro | opus-xhigh |
| 9 | "aggiorna costanti" / "costanti updater" / "aggiorna prezzi costanti" / "sincronizza costanti ARERA" | **costanti-updater** | `work/costanti/skills/costanti-updater/SKILL.md` — pipeline 2 step: confronta CSV WP vs snapshot ARERA, produce 3 CSV (updates_only, added_only, costanti_full_updated) | sonnet |
| 10 | "genera scheda offerta" / "pagina offerta" | **offer-page-generator** | `work/spec_offerte_ready/skill_offerta.md` — pipeline obbligatoria: pre-analisi → approvazione → generazione (vedi `work/spec_offerte_ready/CLAUDE.md`) | opus-xhigh (orchestrator) + sonnet (step deterministici) |
| 11 | "arera" / "confronta snapshot" | **arera-comparator** | `work/skills/arera-comparator/SKILL.md` | sonnet |
| 12 | "nuova pagina x or y" / "crea confronto fornitori X vs Y" | **xy-page-builder** | `work/x or Y/skills/xy-page-builder/SKILL.md` — primaria per pagine nuove, codifica regole editoriali validate aprile 2026 | opus-xhigh |
| 12a | "rigenera carousel recensioni" / "aggiorna reviews block" | **xy-review-carousel** | `work/x or Y/skills/xy-review-carousel/SKILL.md` | sonnet |
| 12b | "prepub" / "pagina pronta?" / "audit x or y" | **xy-prepub-audit** | `work/x or Y/skills/xy-prepub-audit/SKILL.md` | sonnet |
| 13 | "giornalisti" / "publisher" / "planner" | **outreach-planner** | `work/new-off-page/outreach-publishers/skills/outreach-planner/SKILL.md` — suite outreach skill 2: batch+pitch da DB noto | opus-xhigh |
| 13a | "espandi il database con giornalisti che parlano di <topic>" / discovery topic-driven | **journalist-finder** | `work/new-off-page/PR/skills/journalist-finder/SKILL.md` — suite outreach skill 3: scopre giornalisti nuovi per topic, push DB dashboard (dedup+skip). Generalizza pr-db-sport-expander (riga 18) | sonnet |
| 13b | "espandi il database di PR" / principi outreach / daily-enrich | **outreach-hub** | `work/new-off-page/outreach-engine/skills/outreach-hub/SKILL.md` — suite outreach skill 1: hub principi + ri-gira discovery sui topic fatti → DB dashboard. Manuale (no cron). ADR 2026-06-01 | opus-xhigh |
| 14 | "audit pagina" / "revamp wp" / "migliori gas" | skill chain | `work/audit/migliori gas/skills/` (wp-page-modifier → ppn-ux-reviewer → ppn-fe-validator) | opus-xhigh (modifier+reviewer) + sonnet (fe-validator) |
| 15 | "design UX da zero" / "stili UI" / "palette" / "font pairing" / "best practice UX" per tool o pagine web nuove | **ui-ux-pro-max** | `personal/skills/ui-ux-pro-max/SKILL.md` — CLI Python BM25 su 161 palette, 57 font pair, 99 UX guideline. Usare come REFERENCE, NON sovrascrivere mai i design tokens Papernest (work/landing-risparmio/design-system/design_tokens.css) | sonnet |
| 16 | "grilla questo piano" / "stress-test piano" / pre-pipeline lunga / decisione hard-to-reverse / drift terminologico | **grill-with-docs** | `~/.claude/skills/grill-with-docs/SKILL.md` (globale) — interviste 1-Q/turn, aggiorna `CONTEXT.md` root + ADR in `vault/decisions/` inline | opus-xhigh |
| 17 | "dedup" / "controlla duplicati" / "differenzia contenuti" / "similarity check pagine" | **content-dedup-cluster-kit** | `work/team-kit/skills/content-dedup-cluster-kit/SKILL.md` — router auto-detect path → sub-skill `xy`/`pvo`/`site` annidate. Gate: dedup → proofreader+LanguageTool → page-checker text-only → lexicon-suggester (4-gram cross-pagina). Rate-limit conscious. | sonnet |
| 18 | "espandi DB calcio" / "espandi il DB per [evento]" / "nuovi contatti giornalisti sport" | **pr-db-sport-expander** | `personal/skills/pr-db-sport-expander/SKILL.md` — gate umano prima di email, max 8 contatti, blacklist generalisti, DR > 25 | opus-xhigh |
| 18a | "openspec" / "proponi una change" / "spec-driven" / "crea proposal+specs+tasks" | **openspec** | `personal/skills/openspec/SKILL.md` — wrapper CLI `@fission-ai/openspec` (globale `~/.local/bin`). Flusso init → propose → apply → archive. `init` per-progetto genera slash `/opsx:*` | opus-xhigh |
| 18b | "report-brief <topic>" / "advisor" off-page / "brief paper <topic>" / "consultant report" / angoli+analisi per report energia | **report-consultant** | `work/new-off-page/papers-references/SKILL.md` — topic energia → harvest paper free-API + 2 angoli distinti + 10 analisi feasible (feed open x metodo). MAI inventare numeri. Vertical = solo energia. Output `<TOPIC>/brief.md` → stage-3 writer = `report-writer` (righe 18c-e) | opus-xhigh |
| 18c | "report-draft <topic>" / "deep dive sul brief" / "primo draft report" / stage 3 report | **report-deep-draft** | `work/new-off-page/report-writer/skills/report-deep-draft/SKILL.md` — consuma brief + pick (1 angolo + 3-4 analisi) → numeri da tool Python deterministici (MAI LLM) → `draft1.docx` + appendice domande/commenti → trascrive feedback. Iron rule: numeri da tool, mai inventati | opus-xhigh |
| 18d | "secondo draft report" / "aggiungi grafici al report" / stage 4 report | **report-visual-draft** | `work/new-off-page/report-writer/skills/report-visual-draft/SKILL.md` — draft1 + feedback → grafici matplotlib branded (solo da numeri calcolati) + gate italian-proofreader → `draft2.docx` + appendice | opus-xhigh |
| 18e | "draft finale report" / "report definitivo" / stage 5 report | **report-final-draft** | `work/new-off-page/report-writer/skills/report-final-draft/SKILL.md` — draft2 + feedback → deliverable pulito (no appendice) + gate italian-proofreader finale → `report-final.docx` | opus-xhigh |
| 19 | Task specifico di un progetto | — | leggere il CLAUDE.md del progetto (molti progetti hanno skill locali proprie) | — |
