# Runbook — Esecuzione SF Integration

**Compagno di**: `2026-05-26-entity-sf-integration-plan.md`
**Audience**: Alessandro. Copy-paste i prompt nelle sessioni Claude. Check dopo ogni step prima di proseguire.

---

## Pre-flight (Opus o Sonnet, sessione corrente OK — 1 min)

### Prompt 0.0 — scrivi ADR layer split

```
Crea il file vault/decisions/2026-05-26_grafo-sito-three-layer-split.md con questo contenuto:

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
```

### Check 0.0
- File esiste: `ls vault/decisions/2026-05-26_grafo-sito-three-layer-split.md`
- Commit:
```bash
git add vault/decisions/2026-05-26_grafo-sito-three-layer-split.md CONTEXT.md docs/superpowers/specs/2026-05-26-entity-sf-integration-plan.md docs/superpowers/specs/2026-05-26-entity-sf-runbook.md
git commit -m "docs: three-layer split grafo-sito + SF integration plan"
```

---

## Fase 0 — Mattina (~3h, Sonnet)

### Prompt 0.1 — Import SF in SQLite

**Sessione**: nuova, `/model sonnet`

```
Leggi docs/superpowers/specs/2026-05-26-entity-sf-integration-plan.md sezione "Step 0.1 — SF Import → SQLite".

Esegui SOLO lo Step 0.1:
1. Crea entity/scripts/_sf_lib.py con canonicalize, is_papernest, parse_bool, parse_int
2. Crea entity/scripts/04_sf_import.py
3. Run: cd work/entity && python3 scripts/04_sf_import.py export/sf/2026-05-26/
4. Verifica acceptance test (asserts in piano)

Ferma qui. Riporta:
- Output del run
- Path sf.db generato
- Risultato di sqlite3 sf.db "SELECT COUNT(*) FROM pages; SELECT COUNT(*) FROM inlinks; SELECT COUNT(*) FROM outlinks; SELECT COUNT(*) FROM external;"

NON proseguire ad altri step.
```

### Check 0.1
- `sf.db` esiste in `work/entity/export/sf/2026-05-26/`
- Counts: pages ~1057, inlinks ~87450, outlinks ~109986, external ~2446
- Se conta diverge >5%: stop, indaga

---

### Prompt 0.2 — G4 DB Validation

**Sessione**: stessa Sonnet sopra

```
Stessa sessione. Esegui Step 0.2 dal piano (G4 db validation).

1. Crea entity/scripts/05_sf_audit_g4_db_validation.py
2. Run e produci output in entity/data/sf/2026-05-26/
3. Mostrami contenuto di g4_db_validation_report.md (intero se < 200 righe, altrimenti prime 100)

Ferma.
```

### Check 0.2
- File `g4_db_validation.json` + `.md` esistono in `entity/data/sf/2026-05-26/`
- `summary` sums to 664
- Leggi report: nota numero URL `missing_from_sf` (se > 50 = problema upstream linking DB o canonicalization bug, indagare)

---

### Prompt 0.3 — G1 Orphan Detection

```
Stessa sessione. Step 0.3 (G1 orphan detection).

1. Crea entity/scripts/06_sf_audit_g1_orphan.py
2. Run
3. Mostrami g1_orphan_report.md (prime 100 righe se più lungo)

Ferma.
```

### Check 0.3
- File `g1_orphan.json/md` esistono
- Numero orphan: se > 100, sospetto canonicalization mismatch tra `pages` e `inlinks` — verifica con: `sqlite3 sf.db "SELECT COUNT(*) FROM pages WHERE is_papernest=1 AND status_code=200 AND url NOT IN (SELECT DISTINCT target FROM inlinks);"`

---

### Prompt 0.4 — G3 Anchor Drift

```
Stessa sessione. Step 0.4 (G3 anchor drift).

1. Crea entity/scripts/07_sf_audit_g3_anchor_drift.py
2. Run
3. Mostrami g3_anchor_drift_report.md (prime 100 righe)

Ferma.
```

### Check 0.4
- File `g3_anchor_drift.json/md` esistono
- Top high_drift dovrebbe contenere URL hub con anchor generici tipo "papernest.it", "qui"

---

### Prompt 0.5 — Commit Fase 0

```
Stessa sessione. Commit Fase 0.

git add work/entity/scripts/04_sf_import.py work/entity/scripts/05_sf_audit_g4_db_validation.py work/entity/scripts/06_sf_audit_g1_orphan.py work/entity/scripts/07_sf_audit_g3_anchor_drift.py work/entity/scripts/_sf_lib.py work/entity/data/sf/

Verifica con git status che sf.db (in entity/export/sf/) NON sia staged (è dato grezzo binario, potrebbe essere committato o ignorato — vedi .gitignore). Se .gitignore non lo esclude e tu lo vuoi committare per share cross-PC, includilo.

Commit message:
add: SF crawl import + tactical linking audit (G4 G1 G3)

- Import 4 SF exports to sqlite (sf.db, 87k inlinks)
- G4: validate internal-linking-database.md vs live crawl
- G1: orphan + underlinked detection
- G3: anchor drift vs prescribed anchors

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>

Push.
```

### Check 0.5
- `git log -1` mostra commit
- `git status` clean
- Push successful

**Fine Fase 0. Tempo stimato: ~2h con Sonnet.**

---

## Fase 1 — Pranzo (~2h, Sonnet)

### Prompt 1.1+1.2 — Override YAML + Generator

**Sessione**: stessa o nuova `/model sonnet`

```
Leggi docs/superpowers/specs/2026-05-26-entity-sf-integration-plan.md sezione FASE 1.

Esegui Step 1.1 + 1.2:
1. Crea work/entity/data/sf/2026-05-26/linking_db_overrides.yaml (vuoto valido come da piano)
2. Crea entity/scripts/08_regen_linking_db.py
3. Fai backup: cp work/internal-linking-database.md work/internal-linking-database.md.bak.2026-05-26
4. Run: cd work/entity && python3 scripts/08_regen_linking_db.py
5. Mostrami:
   - Contenuto di entity/data/sf/2026-05-26/linking_db_diff.md (intero)
   - Prime 80 righe del nuovo work/internal-linking-database.md

Ferma. Aspetta mio review.
```

### Check 1.1+1.2 (Alessandro, ~15 min review umano)
- Backup file esiste
- Diff: scorri URL rimossi (deprecation legittima? Se no, candidato override)
- Diff: scorri URL aggiunti (da indicizzare? Se no, candidato exclusion)
- Sample 10 anchor cambiati: qualità ok?

**Se modifichi YAML**: prompt "Riesegui 08_regen_linking_db.py e mostrami diff aggiornato".

---

### Prompt 1.4 — ADR + CONTEXT/CLAUDE update + commit

```
Step 1.4 dal piano.

1. Crea vault/decisions/2026-05-26_linking-db-derived-from-sf.md con il contenuto specificato nel piano.
2. Edit CLAUDE.md root: nella sezione "Dipendenze cross-progetto", aggiorna bullet "Internal linking papernest.it" aggiungendo "(auto-generato da SF crawl, vedi ADR 2026-05-26)".
3. Edit CONTEXT.md voce "Internal linking database": aggiungere "Output di `entity/scripts/08_regen_linking_db.py`."
4. Commit:

git add work/internal-linking-database.md work/internal-linking-database.md.bak.2026-05-26 work/entity/scripts/08_regen_linking_db.py work/entity/data/sf/2026-05-26/linking_db_overrides.yaml work/entity/data/sf/2026-05-26/linking_db_diff.md vault/decisions/2026-05-26_linking-db-derived-from-sf.md CLAUDE.md CONTEXT.md

Commit message:
update: regenerate internal-linking-database.md from SF crawl

- Derive from SF crawl (URL + real anchors) + editorial overrides YAML
- Generator entity/scripts/08_regen_linking_db.py
- ADR 2026-05-26 supersedes 2026-04-17 (generation method changes, single-source concept stays)

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>

Push.
```

### Check 1.4
- `git log -1` mostra commit
- ADR file leggibile

**Fine Fase 1. Tempo stimato: ~1.5h.**

---

## Fase 2 — Pomeriggio (~4h, Sonnet)

### Prompt 2.1 — Skill consumer discovery

**Sessione**: nuova `/model sonnet` (context fresco)

```
Leggi docs/superpowers/specs/2026-05-26-entity-sf-integration-plan.md sezione FASE 2.

Esegui Step 2.1:
1. grep -r "internal-linking-database" work/ personal/ --include="*.md" --include="*.py" -l | sort -u
2. Per ogni file trovato, mostrami 3 righe di contesto attorno al match
3. Salva lista file in work/entity/data/sf/2026-05-26/skill_consumers.txt

Riporta: lista skill consumer + se ognuna parsa il .md (Python) o lo cita (.md).

Ferma.
```

### Check 2.1
- File `skill_consumers.txt` esiste
- Lista contiene almeno: offer-page-generator, xy-page-builder, whale-offpage-seo, generate-supplier-page (verificare)

---

### Prompt 2.2 — Modulo internal-linking

```
Stessa sessione. Esegui Step 2.2 (modulo internal-linking).

1. Crea work/skills/internal-linking/ con:
   - SKILL.md (template nel piano)
   - query.py (API: load, get_anchors, suggest_links, url_exists, canonicalize)
   - data.py (parser markdown)
   - tests/test_query.py (6 test dal piano)
   - tests/__init__.py (vuoto)
2. Run: cd work/skills/internal-linking && python3 -m pytest tests/ -v
3. Riporta output pytest

Se test falliscono, fixa e ri-runna max 2 volte. Se ancora rotto, stop e chiedi.
```

### Check 2.2
- `pytest` 6/6 pass
- File `SKILL.md`, `query.py`, `data.py` esistono

---

### Prompt 2.3 — Pilot refactor offer-page-generator

```
Stessa sessione. Step 2.3 (pilot refactor offer-page-generator).

1. Leggi personal/skills/offer-page-generator/SKILL.md (o path corretto)
2. Trova sezioni che istruiscono di leggere/parsare work/internal-linking-database.md
3. Sostituiscile con istruzione di chiamare API work/skills/internal-linking/query.py (vedi piano Step 2.3 per template)
4. Se la skill ha script Python, refactor anche quelli
5. Mostrami diff (git diff)

Ferma per mia review.
```

### Check 2.3
- Diff plausibile, nessun cambio fuori scope
- SKILL.md dell'offer-page-generator menziona ora `work.skills.internal_linking.query`

---

### Prompt 2.4 — Rollout altre skill

```
Stessa sessione. Step 2.4 (rollout).

Per ogni skill in work/entity/data/sf/2026-05-26/skill_consumers.txt che NON è offer-page-generator:
1. Apply stesso refactor pattern Step 2.3
2. Lista skill toccate

Mostra git diff complessivo. Niente commit ancora.
```

### Check 2.4
- Tutte le skill consumer aggiornate
- Diff totale ispezionabile

---

### Prompt 2.5 — Commit Fase 2

```
Commit Fase 2.

git add work/skills/internal-linking/ <tutti i file skill modificati>

Commit message:
add: internal-linking shared module + skill refactor

- work/skills/internal-linking/ API (query.py, data.py, tests)
- Refactor offer-page-generator + altre skill consumer (vedi skill_consumers.txt)
- Skill ora consumano API Python invece di parsing markdown
- Test pytest 6/6 pass

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>

Push.
```

### Check 2.5
- Commit + push ok
- `pytest work/skills/internal-linking/tests/ -v` ancora 6/6

**Fine Fase 2. Tempo stimato: ~3h.**

---

## Totale giornata

- Pre-flight: 5 min Opus
- Fase 0: 2h Sonnet
- Fase 1: 1.5h Sonnet
- Pranzo: 1h
- Fase 2: 3h Sonnet
- **TOT**: ~7.5h compreso pranzo

## Se vai oltre tempo

**Priorità di stop**:
1. Fase 0 obbligatoria (audit utilizzabile da solo)
2. Fase 1 obbligatoria (sblocca scaling linking DB)
3. Fase 2 SPLITTABILE: Step 2.2 (modulo) + 2.3 (pilot) = MVP. Step 2.4 (rollout) può slittare a domani senza danni.

## Recovery se errore in step

- **Step 0.x fallisce**: ricontrolla CSV exports (potrebbero avere encoding/columns diverse da assunti). Verifica con `head -3 file.csv`.
- **Step 1.2 produce diff strano**: probabilmente canonicalization bug. Esegui `sqlite3 sf.db "SELECT url FROM pages WHERE url LIKE '%//%' OR url LIKE '%?%' OR url LIKE '%#%';"` — deve essere vuoto.
- **Step 2.2 test fallisce**: probabilmente parser markdown è strict su edge case. Aggiungere skip o fix puntuale, NON rewrite massivo.

## Quando interrompere e tornare a Opus

- Modulo `query.py` API design risulta più complesso del previsto (es. suggest_links score function debole)
- Skill consumer in 2.1 è più di 6 → architettura modulo va ripensata
- Drift report 1.2 mostra cambi >40% degli URL → indica problema sistemico (canonicalization)

In questi casi: stop, screenshot output, sessione nuova Opus, chiedi review.
