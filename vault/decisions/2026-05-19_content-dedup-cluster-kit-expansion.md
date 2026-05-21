# Content Dedup Cluster Kit — Espansione con router + sub-skill annidate + DB linguistico

**Date**: 2026-05-19
**Status**: Accepted
**Owner**: Alessandro

## Context

`work/team-kit/skills/content-dedup-cluster-kit` esisteva come macro con 3 cluster (pvo, xy, site) + 2 gate finali (italian-proofreader, page-checker). Limitazione attuale:

- Nessun DB linguistico per suggerire alternative concrete quando dedup rileva similarity alta.
- Gate proofreader/page-checker vivono al livello macro: errori italiani vengono fuori dopo aver speso cicli sul dedup.
- Nessuna analisi sintattica/grammaticale/del periodo (solo accenti + registro).
- Page-checker attuale può fetch HTTP + carica references MD pesanti in contesto Claude → costa token + rate limit.

Obiettivo: skill generale per qualsiasi pagina, con routing automatico verso sub-skill specializzate per Pagina x-or-y e Pagina verticale (offerte/fornitori), DB lessicale per diversificazione attiva, analisi linguistica rigorosa senza bruciare token.

## Decision

1. **Nome invariato**: `content-dedup-cluster-kit`. Una sola entry in ROUTING.md. Zero breaking change per consumer esistenti.

2. **Layout = sub-skill annidate** dentro `content-dedup-cluster-kit/sub-skills/{xy,pvo,site}/SKILL.md`. NON skill sorelle separate. Stessa skill autorevole, sub-spec per ramo. Pattern simile a `seo-audit-bundle`.

3. **Detection = path-based auto-detect** dal router:
   - `work/x or Y` → sub-skill `xy`
   - `work/pag-verticali-offerte/{offerte,fornitori}-vert` → sub-skill `pvo`
   - Else → sub-skill `site` (fallback universale)

4. **DB linguistico per-sub-skill, strati `common + delta`**:
   - `references/lexicon-common.md` + `openers-common.md` (base condivisa)
   - `sub-skills/xy/lexicon-xy.md` + `openers-xy.md` (delta x-or-y: confronto, vs, scegliere)
   - `sub-skills/pvo/lexicon-pvo.md` + `openers-pvo.md` (delta verticali: cluster, podio, fornitori)
   - Site = solo `common`, niente delta

5. **Ordine gate dentro sub-skill** (post-dedup):
   1. Dedup similarity check
   2. Italian Proofreader QA (esteso con LanguageTool locale per analisi sintattica/grammaticale/del periodo)
   3. Page Checker text-only (heading + AI signal, NO fetch HTTP, NO ref MD caricata)
   4. Lexicon suggester (estrae N-grammi duplicati, propone alternative concrete dal DB con riga di origine)

6. **Rate-limit conscious**:
   - Page-checker text-only è script Python sottile da CLI. Claude non legge `references/italian-exemplars.md` (200KB) in contesto.
   - LanguageTool gira locale (JVM, ~200MB jar). Zero API call.
   - `--page-check-url` opzionale e default OFF. HTTP fetch solo on-demand.

7. **Bootstrap DB**: script `bootstrap_lexicon.py` legge corpus Paisa esistente (`page-checker/references/italian-exemplars.md`) + scansiona output reali in `work/x or Y/output/` e `work/pag-verticali-offerte/`. Estrae termini frequenti settore energia + opener H2. Genera stub iniziali per i 3 lexicon. Cura manuale successiva.

## Alternatives considered

**A. Skill separate sorelle** (`content-dedup-xy`, `content-dedup-pvo`, `content-dedup-cluster-kit` router). Pro: sub-skill invocabili stand-alone. Contro: 3 entry ROUTING.md, duplicazione references condivise, drift versione tra skill. Scartato perché coerenza Output Contract è prioritaria.

**B. Sub-skill flat senza DB linguistico, solo dedup migliorato**. Scartato: senza DB il dedup segnala duplicati ma editor deve cercare alternative a mano → tempo manuale alto, batch grossi impraticabili.

**C. Gate proofreader+page-checker al livello router invece che sub-skill**. Scartato: errori italiani vengono fuori dopo aver girato dedup su tutto il batch. Spreco cicli.

**D. spaCy parser dipendenze + script custom** invece di LanguageTool. Scartato: copertura limitata, dobbiamo scrivere noi le regole. LanguageTool ha 3000+ regole IT pronte.

**E. Regex puro + pattern Paisa-based** per analisi sintattica. Scartato: proxy quantitativo, niente vera "analisi del periodo" (subordinate/coordinate/agreement).

## Consequences

**Positive**:
- 1 skill mantenuta, semantica più ricca senza esplosione superficie.
- Sub-skill xy/pvo possono evolvere indipendentemente (lexicon/openers separati) restando coerenti via `common`.
- Gate post-dedup dentro sub-skill = feedback granulare per pagina.
- Zero token Claude bruciati su corpus Paisa (script Python lo attraversa offline).

**Negative**:
- Dipendenza nuova: `language-tool-python` (~200MB JVM, prima run lenta per download model).
- Bootstrap DB richiede tempo iniziale (estrazione automatica + cura manuale).
- Path-based detection fragile se Alessandro lavora fuori dai path canonici (mitigato: site fallback funziona sempre).

**Migration**:
- Nessuna migration. Skill resta backwards-compatible: comandi `--cluster pvo|xy|site|all` continuano a funzionare. Espansione è additiva.

## Implementation parameters (grilled 2026-05-19)

**Lexicon-suggester threshold**:
- 4-gram, 3+ occorrenze cross-pagina = flag come "ripetuto problematico".
- Bilancia precisione (4-gram evita falsi positivi su stop-word) e recall (3 occorrenze = cattura presto).

**LanguageTool severity mapping**:
- Blocking (fail QA): categorie `GRAMMAR` + `TYPOS`.
- Warning (report ma non fail): `STYLE`, `REPETITIONS`, `PUNCTUATION`, `REDUNDANCY`.
- Filtrata fuori: `TYPOGRAPHY` (accenti curly/dritti = troppi falsi positivi su HTML papernest).

**Output Contract estensione**:
- JSON top-level: array `lexicon_suggestions[]` + `languagetool_findings[]` completi (audit + script downstream).
- Markdown: 2 sezioni dedicate per pagina, top-3 finding più severi + counter aggregato (es. "+ altri 12 finding").
- Editor vede priorità subito senza scrollare. JSON resta autoritativo per consumo programmatico.

## Related

- Skill esistente: `work/team-kit/skills/content-dedup-cluster-kit/`
- Corpus riusato: `work/team-kit/skills/page-checker/references/italian-exemplars.md`
- Glossario: `CONTEXT.md` (termini Lexicon, Openers, Page Checker text-only aggiunti 2026-05-19)

## Addendum 2026-05-20 — Auto-rewrite opt-in (agent-in-the-loop)

Estensione: modalità `--auto-rewrite` (default OFF) che riscrive le pagine
non-anchor di un fornitore finché ogni coppia < 0.15 Jaccard.

- **Eccezione a "zero LLM call"**: vale solo per il path opt-in. L'audit-by-default
  resta zero-LLM. Lo script `auto_rewrite.py` NON chiama alcun LLM: la prosa la
  genera l'**agente host** (Claude/GPT/Gemini) via handoff `.tmp/rewrite_task.json`
  → `.tmp/rewrite_response.json`. Nessun SDK vendor, nessuna API key, nessun
  modello hardcoded → kit resta cross-platform.
- **Anchor + riscrivi le altre**: 1 pagina intatta (priorità SEO da config), le
  altre scese sotto soglia vs anchor E vs già-riscritte.
- **Loop control**: `max_iter` per pagina (default 4), poi best-effort + WARN.
- **Preservazione**: validatore token (prezzi/ARERA/CTA/href/nomi fornitori);
  nodi che droppano un token protetto rifiutati. Dashboard/schema/recensioni mai estratti.
- **Pilota**: solo Iren. Generalizzazione fornitori = follow-up.
- **Spec/Plan**: `docs/superpowers/specs/2026-05-20-content-dedup-auto-rewrite-design.md`,
  `docs/superpowers/plans/2026-05-20-content-dedup-auto-rewrite.md`.
