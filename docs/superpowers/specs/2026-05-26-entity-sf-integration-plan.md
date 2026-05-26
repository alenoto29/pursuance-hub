# Entity SF Integration — Fase 0+1+2 Deterministic Plan

**Data**: 2026-05-26
**Autore**: Alessandro + Claude Opus (grilling session)
**Esecuzione**: Sonnet/Haiku (cheap model) — questo piano è scritto per essere eseguito senza ulteriori decisioni di design
**Scope giornata**: Fase 0 (mattina) → Fase 1 (mattina) → Fase 2 (pomeriggio)

## Glossario (riferimento `CONTEXT.md`)

- **Grafo-sito CMS** = export WP, `entity/data/*_v2.json`
- **Grafo-sito crawl** = SF, da snapshot in `entity/export/sf/<date>/`
- **Internal linking database** = `work/internal-linking-database.md`

## Vincoli globali

- Python 3.9+, stdlib + `csv`, `sqlite3`, `pathlib`, `json`, `yaml` (PyYAML installato)
- Niente dipendenze nuove. Niente pandas (overkill, lento on import). Niente duckdb.
- Tutti gli script vivono in `work/entity/scripts/`. Prefisso `04_*.py`, `05_*.py`, ...
- Tutti gli output Fase 0+1 vivono in `work/entity/data/sf/<date>/` (NON in root `data/`).
- Checkpoint `entity/.tmp/` SOLO se step intermedio. Output finali in `data/sf/<date>/`.
- Snapshot data corrente: `2026-05-26`
- Date in path = `YYYY-MM-DD` (canonical, ADR `2026-05-19_costanti-snapshot-date-yyyymmdd.md`)

## URL canonicalization (USATA OVUNQUE)

Funzione `canonicalize(url: str) -> str` in `_sf_lib.py`:
1. Strip whitespace
2. Lowercase scheme + host
3. Rimuovere fragment (`#...`)
4. Rimuovere query string (`?...`)
5. Garantire trailing slash se path non vuoto e senza estensione (`.html`, `.pdf`, `.jpg`...)
6. Rimuovere `www.` → NO, mantieni `www.papernest.it` (papernest.it usa `www.`)
7. Return

Test deterministico:
- `https://www.papernest.it/luce-gas/bolletta/#section` → `https://www.papernest.it/luce-gas/bolletta/`
- `https://www.papernest.it/luce-gas/bolletta?utm=x` → `https://www.papernest.it/luce-gas/bolletta/`
- `https://www.papernest.it/sitemap.xml` → `https://www.papernest.it/sitemap.xml` (estensione, no slash)

## Filtro internal

`is_papernest(url: str) -> bool` = `url.startswith('https://www.papernest.it/')`. Lavoriamo SEMPRE su URL canonicizzati prima di filtrare.

---

# FASE 0 — SF Import + Tactical Audit

## Step 0.1 — SF Import → SQLite

**Script**: `entity/scripts/04_sf_import.py`

**Input**:
- `entity/export/sf/2026-05-26/internal_all.csv`
- `entity/export/sf/2026-05-26/all_inlinks.csv`
- `entity/export/sf/2026-05-26/all_outlinks.csv`
- `entity/export/sf/2026-05-26/external_all.csv`

**Output**:
- `entity/export/sf/2026-05-26/sf.db` (SQLite)

**Schema SQLite** (esatto):

```sql
CREATE TABLE pages (
  url TEXT PRIMARY KEY,          -- canonicalize(Address)
  url_raw TEXT NOT NULL,         -- raw Address da SF
  content_type TEXT,
  status_code INTEGER,
  indexability TEXT,
  title TEXT,
  h1 TEXT,
  word_count INTEGER,
  crawl_depth INTEGER,
  inlinks INTEGER,               -- count da SF
  unique_inlinks INTEGER,
  outlinks INTEGER,
  unique_outlinks INTEGER,
  external_outlinks INTEGER,
  is_papernest INTEGER NOT NULL  -- 1/0
);
CREATE INDEX idx_pages_status ON pages(status_code);
CREATE INDEX idx_pages_is_papernest ON pages(is_papernest);

CREATE TABLE inlinks (
  source TEXT NOT NULL,          -- canonicalize(Source)
  target TEXT NOT NULL,          -- canonicalize(Destination)
  source_raw TEXT NOT NULL,
  target_raw TEXT NOT NULL,
  type TEXT,                     -- "Hyperlink", "Image", etc.
  anchor TEXT,
  alt_text TEXT,
  status_code INTEGER,
  follow INTEGER,                -- 1/0
  link_position TEXT,            -- "Navigation", "Content", "Footer"
  link_path TEXT                 -- XPath
);
CREATE INDEX idx_inlinks_source ON inlinks(source);
CREATE INDEX idx_inlinks_target ON inlinks(target);
CREATE INDEX idx_inlinks_source_target ON inlinks(source, target);

CREATE TABLE outlinks (
  source TEXT NOT NULL,
  target TEXT NOT NULL,
  source_raw TEXT NOT NULL,
  target_raw TEXT NOT NULL,
  type TEXT,
  anchor TEXT,
  alt_text TEXT,
  status_code INTEGER,
  follow INTEGER,
  link_position TEXT,
  link_path TEXT
);
CREATE INDEX idx_outlinks_source ON outlinks(source);
CREATE INDEX idx_outlinks_target ON outlinks(target);

CREATE TABLE external (
  url TEXT PRIMARY KEY,
  content_type TEXT,
  status_code INTEGER,
  inlinks INTEGER
);
```

**Parsing notes**:
- `all_inlinks.csv` ha colonna unnamed posizione 4 (tra Destination e Size). Skippa nel parse (usa `csv.reader` non `DictReader`, mappa per posizione).
- Posizioni colonne `all_inlinks.csv`: `[0]=Type, [1]=Source, [2]=Destination, [3]=external_flag(SKIP), [4]=Size, [5]=Alt Text, [6]=Anchor, [7]=Status Code, [8]=Status, [9]=Follow, [10]=Target, [11]=Rel, [12]=Path Type, [13]=Link Path, [14]=Link Position, [15]=Link Origin`
- Posizioni colonne `all_outlinks.csv`: `[0]=Type, [1]=Source, [2]=Destination, [3]=Size, [4]=Alt Text, [5]=Anchor, [6]=Status Code, [7]=Status, [8]=Follow, [9]=Target, [10]=Rel, [11]=Path Type, [12]=Link Path, [13]=Link Position, [14]=Link Origin`
- `Follow` colonna: SF emette `"TRUE"`/`"FALSE"` → mappa a 1/0.
- `Status Code` vuoto → NULL.
- Encoding: UTF-8 con possibile BOM. Usa `encoding='utf-8-sig'`.

**Lib condivisa** `entity/scripts/_sf_lib.py`:
- `canonicalize(url) -> str`
- `is_papernest(url) -> bool`
- `parse_bool(s) -> int | None` per Follow
- `parse_int(s) -> int | None` per status_code/sizes

**Acceptance test** (script stesso, sezione `if __name__ == "__main__"` finale):
```
assert pages count == 1057 (header escluso da CSV row count)
assert inlinks count == 87450
assert outlinks count == 109986
assert external count == 2446
assert SELECT COUNT(*) FROM pages WHERE is_papernest=1 BETWEEN 1000 AND 1057
assert SELECT COUNT(*) FROM inlinks WHERE source LIKE 'https://www.papernest.it/%' > 80000
```

**Esecuzione**:
```bash
cd work/entity
python3 scripts/04_sf_import.py export/sf/2026-05-26/
```

---

## Step 0.2 — G4: DB Validation (linking DB ⨝ SF)

**Script**: `entity/scripts/05_sf_audit_g4_db_validation.py`

**Input**:
- `entity/export/sf/2026-05-26/sf.db`
- `work/internal-linking-database.md` (664 URL)

**Output**:
- `entity/data/sf/2026-05-26/g4_db_validation.json`
- `entity/data/sf/2026-05-26/g4_db_validation_report.md`

**Logica**:
1. Parse `internal-linking-database.md` per estrarre tutti gli `**URL:** \`<url>\`` (regex `\*\*URL:\*\*\s*\`(.+?)\``). Lista `db_urls`.
2. Canonicalize tutti.
3. Per ogni URL:
   - `exists_in_sf` = SELECT 1 FROM pages WHERE url = ? AND is_papernest=1
   - `status_code` = se exists, prendi status_code
   - `inlink_count_sf` = SELECT COUNT(DISTINCT source) FROM inlinks WHERE target = ?

**Output JSON schema**:
```json
{
  "snapshot": "2026-05-26",
  "db_total": 664,
  "summary": {
    "exists_and_200": 0,
    "exists_but_redirect": 0,
    "exists_but_404": 0,
    "missing_from_sf": 0,
    "orphan_in_sf": 0
  },
  "issues": [
    {"url": "...", "issue": "missing_from_sf"},
    {"url": "...", "issue": "redirect", "status_code": 301},
    {"url": "...", "issue": "404"},
    {"url": "...", "issue": "orphan", "inlink_count_sf": 0}
  ]
}
```

**Report MD**: tabella per categoria di issue, top 20 issue per ognuna, contatori.

**Acceptance**:
- File JSON + MD generati
- `summary.exists_and_200 + summary.exists_but_redirect + summary.exists_but_404 + summary.missing_from_sf == 664`

---

## Step 0.3 — G1: Orphan Detection

**Script**: `entity/scripts/06_sf_audit_g1_orphan.py`

**Input**: `sf.db`

**Output**:
- `entity/data/sf/2026-05-26/g1_orphan.json`
- `entity/data/sf/2026-05-26/g1_orphan_report.md`

**Logica** (query SQL):

```sql
-- Orphan severo: 0 inlink interni follow=1
SELECT p.url, p.title, p.crawl_depth
FROM pages p
LEFT JOIN inlinks i ON i.target = p.url AND i.follow = 1
WHERE p.is_papernest = 1 AND p.status_code = 200
GROUP BY p.url
HAVING COUNT(i.source) = 0
ORDER BY p.crawl_depth DESC;

-- Under-linked: 1-3 inlink
SELECT p.url, p.title, COUNT(DISTINCT i.source) AS uniq_inlinks
FROM pages p
LEFT JOIN inlinks i ON i.target = p.url AND i.follow = 1
WHERE p.is_papernest = 1 AND p.status_code = 200
GROUP BY p.url
HAVING uniq_inlinks BETWEEN 1 AND 3
ORDER BY uniq_inlinks ASC, p.crawl_depth DESC;
```

**Output JSON**:
```json
{
  "snapshot": "2026-05-26",
  "orphan_count": N,
  "underlinked_count": M,
  "orphans": [{"url": "...", "title": "...", "crawl_depth": 5}, ...],
  "underlinked": [{"url": "...", "title": "...", "unique_inlinks": 2}, ...]
}
```

**Report MD**: top 50 orphan, top 50 underlinked, raggruppati per cluster URL (`/luce-gas/<cluster>/`).

**Acceptance**: file generati, contatori coerenti.

---

## Step 0.4 — G3: Anchor Drift

**Script**: `entity/scripts/07_sf_audit_g3_anchor_drift.py`

**Input**:
- `sf.db`
- `work/internal-linking-database.md`

**Output**:
- `entity/data/sf/2026-05-26/g3_anchor_drift.json`
- `entity/data/sf/2026-05-26/g3_anchor_drift_report.md`

**Logica**:
1. Parse DB per estrarre `(target_url, [anchor_consigliato_1...6])`. Lista `prescribed_anchors`.
2. Per ogni target_url:
   ```sql
   SELECT anchor, COUNT(*) AS uses
   FROM inlinks
   WHERE target = ? AND follow = 1 AND source LIKE 'https://www.papernest.it/%'
   GROUP BY anchor
   ORDER BY uses DESC;
   ```
3. Calcola:
   - `prescribed_set` = lowercase + strip whitespace di anchor consigliati
   - `actual_set` = lowercase + strip whitespace di anchor reali
   - `drift_score` = % di inlink reali con anchor NON in prescribed_set
   - `top_offending_anchor` = anchor reale più usato non in prescribed_set
   - Flag `generic` se top_offending_anchor in `{"clicca qui", "qui", "leggi di più", "scopri di più", "link", "papernest", "papernest.it", "papernest.it/"}`

**Output JSON**:
```json
{
  "snapshot": "2026-05-26",
  "analyzed_targets": N,
  "high_drift": [
    {
      "target": "...",
      "total_inlinks": 47,
      "drift_score": 0.83,
      "top_offending_anchor": "clicca qui",
      "is_generic": true,
      "prescribed": ["..."],
      "actual_top5": [["clicca qui", 39], ["qui", 5], ["scopri", 2], ["...", 1]]
    }
  ]
}
```

**Soglie**:
- `high_drift` = drift_score >= 0.5 AND total_inlinks >= 5
- Sort desc per `total_inlinks * drift_score` (volume × severità)

**Acceptance**: file generati. `analyzed_targets` ~664 (escluso quelli con 0 inlinks reali).

---

## Step 0.5 — Esecuzione Fase 0 + commit

```bash
cd work/entity
python3 scripts/04_sf_import.py export/sf/2026-05-26/
python3 scripts/05_sf_audit_g4_db_validation.py
python3 scripts/06_sf_audit_g1_orphan.py
python3 scripts/07_sf_audit_g3_anchor_drift.py
```

**Sanity check finale**: tutti i 6 file di output esistono (`g4_*.json`, `g4_*.md`, `g1_*.json`, `g1_*.md`, `g3_*.json`, `g3_*.md`).

**Commit**:
```
add: SF crawl import + tactical linking audit (G4 G1 G3)

- Import 4 SF exports to sqlite (sf.db, 87k inlinks)
- G4: validate internal-linking-database.md against live crawl
- G1: orphan + underlinked detection
- G3: anchor drift vs prescribed anchors
```

---

# FASE 1 — `internal-linking-database.md` Diventa Derivato

## Step 1.1 — Schema Override YAML

**File**: `work/entity/data/sf/2026-05-26/linking_db_overrides.yaml`

Schema:
```yaml
# Override editoriali per linking DB autogenerato.
# Ogni entry: lista anchor preferite per URL target.
# Generator userà queste invece di derivate da SF/Title.

version: "1.0"
updated: "2026-05-26"

overrides:
  "https://www.papernest.it/luce-gas/bolletta/":
    preferred_anchors:
      - "Bolletta luce e gas: cosa ci troviamo dentro e come risparmiare!"
      - "Bolletta luce e gas"
    notes: "Anchor brand-aligned per top of funnel"

  # ... (aggiungere on-demand quando emergono casi)

exclusions:
  # URL da NON includere nel linking DB (es. pagine deprecate ma ancora 200)
  - "https://www.papernest.it/luce-gas/example-deprecated/"
```

**Init**: file creato VUOTO ma valido (sezioni `overrides: {}`, `exclusions: []`). Si popola in fase successiva quando emergono casi reali da step 1.3.

---

## Step 1.2 — Generator Script

**Script**: `entity/scripts/08_regen_linking_db.py`

**Input**:
- `entity/export/sf/2026-05-26/sf.db`
- `work/entity/data/sf/2026-05-26/linking_db_overrides.yaml`

**Output**:
- `work/internal-linking-database.md` (SOSTITUITO)
- `work/entity/data/sf/2026-05-26/linking_db_diff.md` (diff vs vecchio)

**Logica generator**:

1. Query SF: tutti URL `is_papernest=1 AND status_code=200 AND indexability='Indexable'`.
2. Per ogni URL:
   - Title = `pages.title`
   - H1 = `pages.h1`
   - Anchor reali top: query `SELECT anchor, COUNT(*) FROM inlinks WHERE target=? AND follow=1 GROUP BY anchor ORDER BY COUNT(*) DESC LIMIT 6`. Filtra anchor generici (vedi G3) + vuoti.
   - Anchor consigliati (lista finale, max 6):
     - Se URL in `overrides.preferred_anchors` → usa SOLO quelli
     - Altrimenti: unione (Title, H1, top 3 anchor reali non-generici), dedup case-insensitive, max 6.
3. Categorizzazione (per indice): primo segmento dopo `/luce-gas/` → cluster name. Tabella mapping cluster→emoji (riusare quella esistente, vedi `internal-linking-database.md` lines 13-30). Pagine fuori `/luce-gas/` → `Homepage / Pagine generali`.
4. Output formato identico al `.md` corrente (header, indice per categoria, sezioni per categoria, blocchi per URL con `**URL:**` + `**Anchor text consigliati:**`).
5. Header data update: "Ultimo aggiornamento: 2026-05-26 (auto-generato da SF crawl)".
6. Footer nuovo: "Generato da `entity/scripts/08_regen_linking_db.py`. Override editoriali in `entity/data/sf/2026-05-26/linking_db_overrides.yaml`. NON editare a mano questo file."

**Diff script** (parte stesso script o sub-funzione):
- Carica vecchio `internal-linking-database.md` (versione prima del replace, fai backup a `work/internal-linking-database.md.bak.2026-05-26`).
- Estrai vecchio set URL + anchor.
- Diff vs nuovo:
  - URL aggiunti
  - URL rimossi
  - URL con anchor cambiati (per ogni: vecchi vs nuovi)
- Scrivi `linking_db_diff.md` con sezioni.

**Acceptance**:
- `work/internal-linking-database.md.bak.2026-05-26` esiste
- Nuovo `work/internal-linking-database.md` ha header con data nuova
- `linking_db_diff.md` esiste e ha contatori `+N -M ~K`
- URL count nel nuovo file == count di pagine indexable papernest da SF

---

## Step 1.3 — Run + Review umano

**Esecuzione**:
```bash
cd work/entity
python3 scripts/08_regen_linking_db.py
```

**Review umano** (Alessandro, ~15 min):
1. Apri `work/entity/data/sf/2026-05-26/linking_db_diff.md`
2. Scorri URL rimossi → conferma siano deprecati legittimi. Se NO, aggiungi a `overrides.preferred_anchors` (saranno ri-inseriti se diventano 200) o nota.
3. Scorri URL aggiunti → conferma siano da indicizzare per linking. Se NO, aggiungili a `exclusions` in YAML.
4. Random sample 10 anchor cambiati → verifica qualità.
5. Re-run `08_regen_linking_db.py` se YAML modificato.

---

## Step 1.4 — ADR update

**File**: `vault/decisions/2026-05-26_linking-db-derived-from-sf.md`

Contenuto:
```markdown
# Internal linking database = derivato da SF crawl

**Data**: 2026-05-26
**Status**: accepted (supersedes 2026-04-17)
**Contesto**: drift manuale + ground truth crawl

`work/internal-linking-database.md` ora è OUTPUT auto-generato da `entity/scripts/08_regen_linking_db.py`. Sorgente:
1. SF crawl (URL indexable + anchor reali aggregati)
2. Override editoriali in `work/entity/data/sf/<date>/linking_db_overrides.yaml`

ADR 2026-04-17 (`internal-linking-database-single-source`) RIMANE valido sul concetto "single source of truth" — cambia solo COME si produce il file. Resta autoritativo per skill downstream.

## Perché supersedes

- File manuale ha drift visibile (5+ settimane dopo update). 12 URL rimossi/redirect emersi in audit G4.
- SF crawl = ground truth Googlebot. Manual hand-curated anchor list ≠ realtà.
- Manuale non scala: 664 → N pagine in futuro.

## Cosa cambia per chi consuma

- File `.md` resta path/format identici. Skill che parsano `**URL:** \`...\`` + `**Anchor text consigliati:**` continuano a funzionare.
- Aggiornamento ora = re-run script, non edit manuale.
- Override editoriali in YAML, NON nel `.md`.

## Re-run cadence

- Manuale dopo ogni nuovo crawl SF (raccomandazione: ogni 2 settimane).
- Trigger forzato: cambi strutturali sito (nuove categorie, rename URL).
```

**Edit**:
- `CLAUDE.md` root: aggiorna riferimento `internal-linking-database.md` aggiungendo "auto-generato da SF crawl, vedi ADR 2026-05-26".
- `CONTEXT.md`: aggiorna voce "Internal linking database" con "Output di `entity/scripts/08_regen_linking_db.py`".

**Commit Fase 1**:
```
update: regenerate internal-linking-database.md from SF crawl

- Derive from SF (URL + real anchors) + editorial overrides YAML
- Generator script entity/scripts/08_regen_linking_db.py
- ADR 2026-05-26 supersedes 2026-04-17 (single-source-of-truth concept stays, generation method changes)
```

---

# FASE 2 — Modulo `internal_linking/` + Skill Refactor

## Step 2.1 — Skill Consumer Discovery

**Script o manuale**: grep delle skill che parsano `internal-linking-database.md`.

```bash
grep -r "internal-linking-database" work/ personal/ --include="*.md" --include="*.py" -l | sort -u
```

Output atteso (da CLAUDE.md root e routing):
- `personal/skills/ROUTING.md`
- skill citate in routing che generano contenuti papernest.it
- candidate: `offer-page-generator`, `xy-page-builder`, `whale-offpage-seo`, `generate-supplier-page` (in `work/fornitori-vert/skills/`)

Salva lista in `work/entity/data/sf/2026-05-26/skill_consumers.txt`.

---

## Step 2.2 — Modulo `internal_linking/`

**Path**: `work/skills/internal-linking/` (skill condivisa cross-progetto, da ROUTING.md root)

Struttura:
```
work/skills/internal-linking/
├── SKILL.md             ← spec (Intent, Gotchas, Rules, ...)
├── query.py             ← API Python
├── data.py              ← Loader del .md file
└── tests/
    └── test_query.py
```

**File `query.py`**:

```python
"""
Internal linking API. Consumata da skill che generano contenuti papernest.it.

Source: work/internal-linking-database.md (auto-gen da entity/scripts/08_*).

Funzioni:
- load() -> dict[url, dict] — carica tutto il DB in memoria (~664 entry, ok in-mem).
- get_anchors(url) -> list[str] | None — anchor suggeriti per un URL target.
- suggest_links(source_url, topic_keywords, k=5) -> list[tuple[url, anchor, score]]
    Suggerisce k link target dato source + topic.
    Score: match keyword in title/anchor + same-cluster bonus + non-self penalty.
- url_exists(url) -> bool — URL canonicalizzato è nel DB.
- canonicalize(url) -> str — esposta per consumer.
"""
```

**File `data.py`**: parser markdown. Estrae per ogni blocco:
- Title (heading `### `)
- URL (regex `\*\*URL:\*\*\s*\`(.+?)\``)
- Anchors (lista sotto `**Anchor text consigliati:**`)
- Cluster (sezione `## ` di appartenenza, mapping emoji→nome cluster)

**File `SKILL.md`** (struttura standard skill):

```markdown
---
name: internal-linking
description: ...
---

# Internal Linking API

## Intent
Single API per scegliere link interni + anchor in contenuti generati papernest.it. Sostituisce parsing duplicato del .md da parte di ogni skill.

## Gotchas
- File DB è auto-generato (ADR 2026-05-26). NON modificare a mano.
- Cache in-memory: il loader carica una volta per processo. Refresh se DB cambia mid-sessione: `query.load(force=True)`.
- URL canonicalization OBBLIGATORIA prima di chiamare `get_anchors` / `url_exists`. Funzione `canonicalize` ESPORTATA.
- `suggest_links` torna max k, ma può tornare meno se topic non matcha. NESSUN fallback inventato (no hallucination).

## Runtime Rules (max 8)
1. SEMPRE `canonicalize(url)` prima di passare a `get_anchors`/`url_exists`.
2. Score di suggest_links = (keyword_match * 0.5) + (same_cluster * 0.3) + (anchor_brand_bonus * 0.2).
3. Penalità self-link: score = 0 se target == source.
4. Anchor returned: max 6 per URL (mirror del DB).
5. Output stabile/determinstico: stesso input → stesso output (no random).
6. Nessuna chiamata di rete. Nessuna LLM. Tutto in-process.
7. Errore se DB file mancante: raise FileNotFoundError con path atteso.
8. Logging silenzioso. Solo errori in stderr.

## Test Prompt
- Input: `get_anchors("https://www.papernest.it/luce-gas/bolletta/")`
- Expected: lista non vuota.
- Input: `suggest_links("https://www.papernest.it/luce-gas/contatore/", ["bolletta", "lettura"], k=3)`
- Expected: list di tuple, k<=3, primo elemento ha "bolletta" nel title o anchor.

## Input
- URL stringhe (qualsiasi formato; canonicalizzate internamente)
- Keyword list (lowercase consigliato)

## Workflow (per skill che la consuma)
1. `from work.skills.internal_linking.query import get_anchors, suggest_links, canonicalize`
2. Chiamare le funzioni
3. Mai parsare il .md direttamente

## Output
- `get_anchors`: `list[str]` (max 6) o `None` se URL non in DB
- `suggest_links`: `list[tuple[str, str, float]]` ordinato per score desc
- `url_exists`: `bool`

## QA Gates
- `pytest work/skills/internal-linking/tests/` deve passare
- Smoke test in `tests/test_query.py`: 5 URL noti devono ritornare anchor non vuoti
```

**Test file `tests/test_query.py`**:

```python
from work.skills.internal_linking.query import (
    canonicalize, get_anchors, suggest_links, url_exists
)

def test_canonicalize_strips_fragment():
    assert canonicalize("https://www.papernest.it/luce-gas/bolletta/#x") == "https://www.papernest.it/luce-gas/bolletta/"

def test_canonicalize_strips_query():
    assert canonicalize("https://www.papernest.it/luce-gas/bolletta/?utm=x") == "https://www.papernest.it/luce-gas/bolletta/"

def test_get_anchors_known():
    a = get_anchors("https://www.papernest.it/luce-gas/bolletta/")
    assert a is not None and len(a) > 0

def test_get_anchors_unknown():
    assert get_anchors("https://www.papernest.it/inesistente/") is None

def test_suggest_links_basic():
    res = suggest_links(
        source_url="https://www.papernest.it/luce-gas/contatore/",
        topic_keywords=["bolletta", "lettura"],
        k=3
    )
    assert len(res) <= 3
    assert all(len(t) == 3 for t in res)
    # Self-link non presente
    for url, _, _ in res:
        assert canonicalize(url) != canonicalize("https://www.papernest.it/luce-gas/contatore/")

def test_url_exists():
    assert url_exists("https://www.papernest.it/luce-gas/bolletta/")
    assert not url_exists("https://www.papernest.it/totally-fake/")
```

**Acceptance**:
- `pytest work/skills/internal-linking/tests/ -v` → 6 test pass.

---

## Step 2.3 — Pilot Refactor (1 skill)

**Skill scelta pilot**: `offer-page-generator` (più matura, più consumi linking DB).

**Trovare punti di consumo**:
```bash
grep -rn "internal-linking-database" personal/skills/offer-page-generator/ work/scheda-offerta/
```

Per ogni occorrenza:
- Se è dentro SKILL.md o reference markdown: aggiornare istruzione a "usa modulo `work/skills/internal-linking/query.py`, NON parsare il .md a mano"
- Se è dentro script Python: refactor import + chiamata API

**Aggiunta a SKILL.md di offer-page-generator** (nella sezione Workflow):
```
### Internal linking
- Import: `from work.skills.internal_linking.query import suggest_links, get_anchors, canonicalize`
- Mai parsare `work/internal-linking-database.md` direttamente.
- Per ogni paragrafo che vuole un link interno: chiamare `suggest_links(source_url=<scheda_url>, topic_keywords=<paragraph_keywords>, k=3)`.
- Inserire SOLO link da output API. Se output vuoto, no link in quel paragrafo (no fallback inventato).
```

**Acceptance**:
- Skill `offer-page-generator` istruzioni aggiornate
- Smoke test: generare scheda offerta di test → verifica che link interni inseriti vengano da `suggest_links` (loggati se SKILL prevede).

---

## Step 2.4 — Rollout altre skill

Per ognuna in `skill_consumers.txt` (da step 2.1) NON ancora refattorizzata:
1. Aggiornare SKILL.md sezione "Internal linking" stesso pattern.
2. Refactor script Python se applicabile.
3. Smoke test.

Skill candidate (verificare in step 2.1):
- `xy-page-builder`
- `whale-offpage-seo`
- `generate-supplier-page`
- altre da grep

**Acceptance Fase 2**:
- Tutte le skill in `skill_consumers.txt` puntano al modulo `internal_linking`.
- `pytest work/skills/internal-linking/tests/` passa.
- Random sample 3 skill: leggere SKILL.md, verifica niente parsing diretto del `.md`.

**Commit Fase 2**:
```
add: internal-linking shared module + skill refactor

- work/skills/internal-linking/ API (query.py, data.py, tests)
- Refactor offer-page-generator, xy-page-builder, whale-offpage-seo, generate-supplier-page
- Skill ora consumano API Python invece di parsing markdown
```

---

# Checklist finale giornata

- [ ] Step 0.1 — `04_sf_import.py` + `sf.db` generato
- [ ] Step 0.2 — `05_sf_audit_g4_*.py` + output `g4_*.json/md`
- [ ] Step 0.3 — `06_sf_audit_g1_*.py` + output `g1_*.json/md`
- [ ] Step 0.4 — `07_sf_audit_g3_*.py` + output `g3_*.json/md`
- [ ] Step 0.5 — commit Fase 0
- [ ] Step 1.1 — `linking_db_overrides.yaml` (vuoto, valido)
- [ ] Step 1.2 — `08_regen_linking_db.py`
- [ ] Step 1.3 — run + diff review
- [ ] Step 1.4 — ADR `2026-05-26_linking-db-derived-from-sf.md` + CONTEXT.md/CLAUDE.md update + commit Fase 1
- [ ] Step 2.1 — `skill_consumers.txt`
- [ ] Step 2.2 — `work/skills/internal-linking/` (SKILL.md, query.py, data.py, tests) + pytest pass
- [ ] Step 2.3 — pilot refactor `offer-page-generator`
- [ ] Step 2.4 — rollout altre skill + commit Fase 2

# Note per executor (Sonnet/Haiku)

- NON inventare path, file, schemi diversi da quelli sopra.
- Se incertezza su edge case: scegli opzione DETERMINISTICA + commento `# DECISION: chose X over Y because deterministic` nel codice.
- Errori di parse CSV → log riga, continua. Non crashare.
- Path con spazi → quotare in shell.
- Encoding sempre UTF-8.
- Niente refactor "while we're at it". Niente abstraction non richiesta.
- Tutti i test acceptance scritti sopra DEVONO passare prima di committare.
- Stop e chiedi solo se: file input mancante, schema CSV diverso da quello documentato, test fallisce dopo 2 tentativi.
