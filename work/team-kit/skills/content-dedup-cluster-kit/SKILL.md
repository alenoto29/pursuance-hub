---
name: content-dedup-cluster-kit
description: "Macro skill team-kit per auditare e differenziare contenuti italiani SEO Papernest. Router auto-detect path-based che instrada verso sub-skill specializzate (xy / pvo / site). Ogni sub-skill esegue dedup similarity → italian-proofreader esteso con LanguageTool → page-checker text-only → lexicon-suggester con DB linguistico per fix concreti. Rate-limit conscious: zero ref MD caricate in contesto, zero LLM call, fetch HTTP opt-in."
---

# Content Dedup Cluster Kit

Macro skill unica per i controlli di duplicazione/differenziazione contenuti Papernest. Auto-detect path-based: instrada verso la sub-skill specializzata in base al tipo di pagina (Pagina x-or-y, Pagina verticale, fallback site).

## Intent

Quando l'editor scrive batch di pagine SEO simili (verticali offerte, x-or-y, schede), il rischio di duplicati cross-pagina è alto e la diversificazione manuale costa tempo. Questa skill quantifica la duplicazione su testo + heading + grassetti + anchor, propone **alternative concrete dal lexicon** quando trova N-grammi ripetuti, e gira un'analisi sintattico/grammaticale rigorosa via LanguageTool locale.

## Gotchas

1. **Path-based detection è case-insensitive ma rispetta gli spazi**: `work/x or Y` matcha xy anche con casing diverso. Path fuori dai canonici → fallback `site` automatico, niente errore.
2. **LanguageTool richiede Java + download model alla prima run** (~200MB). Se non installato, lo script logga `WARN: LanguageTool unavailable, skipping syntactic analysis` e continua con i check deterministici esistenti. Mai blocca la pipeline.
3. **Lexicon DB caricato dagli script Python, non da Claude**: corpus Paisa (`page-checker/references/italian-exemplars.md`, 200KB) e i `lexicon-*.md` per-sub-skill NON vanno mai caricati in contesto via Read. Solo script li attraversano.
4. **4-gram threshold = 3+ occorrenze cross-pagina**: sotto questa soglia il lexicon-suggester non flag. Soglia non configurabile da CLI per evitare drift tra run.
5. **Page-checker text-only di default**: nessun fetch HTTP. URL live solo se `--page-check-url` esplicito. Su batch grossi questo evita 200+ request a papernest.it.
6. **Sub-skill annidate, non sorelle**: invocare sempre via macro runner, mai direttamente. Il router garantisce coerenza Output Contract.
7. **Auto-rewrite muta i file sorgente** (a differenza dell'audit). Sempre opt-in via `--auto-rewrite`. Backup automatico in `.stash-backup/` prima di scrivere. L'audit puro (senza flag) resta read-only e zero-LLM.

## Runtime Rules

1. Auto-detect path-based prima di tutto. Override esplicito solo con `--cluster {xy,pvo,site}`.
2. Ogni sub-skill esegue gate nell'ordine: **dedup → proofreader+LanguageTool → page-checker text-only → lexicon-suggester**.
3. Lexicon a strati: `references/lexicon-common.md` sempre caricato; delta `sub-skills/{xy,pvo}/lexicon-{xy,pvo}.md` aggiunto solo nel ramo attivo.
4. LanguageTool severity mapping: `GRAMMAR + TYPOS` = blocking (fail), `STYLE + REPETITIONS + PUNCTUATION + REDUNDANCY` = warning, `TYPOGRAPHY` = filtrata fuori.
5. Output Contract: JSON con `lexicon_suggestions[]` + `languagetool_findings[]` top-level. Markdown con sezioni dedicate top-3 per pagina + counter aggregato.
6. Mai modificare il sorgente: prezzi, CTA, placeholder, dati ARERA, schema, fonti, recensioni e citazioni restano intatti.
7. Report finale in `reports/content-dedup-cluster-kit-YYYY-MM-DD.md`. Exit code 1 se almeno un cluster ha `verdict: FAIL`.

## Test Prompt

```
Esegui content-dedup-cluster-kit su work/x or Y/.
Attesa: rileva path → routa a sub-skill xy → dedup similarity + proofreader+LT + page-checker text-only + lexicon-suggester.
Report in skills/content-dedup-cluster-kit/reports/ con sezioni per pagina e suggerimenti concreti dal lexicon-xy.
```

## Input

- **Path**: cartella o file singolo. Se omesso, usa `--root` o default del cluster.
- **Cluster override** (opzionale): `--cluster {xy,pvo,site,all}`. Senza flag → auto-detect.
- **URL live** (opzionale): `--page-check-url https://...`. Default: nessun fetch.
- **Skip flag**: `--skip-proofread-output`, `--skip-languagetool`, `--skip-lexicon-suggester`.

## Workflow

```
                  ┌── path? ──┐
                  │           │
        work/x or Y           work/pag-verticali-offerte/{offerte,fornitori}-vert
                  │           │
                  ▼           ▼
            sub-skill xy   sub-skill pvo            else → sub-skill site (fallback)
                  │           │                          │
                  └──────┬────┴──────────────────────────┘
                         ▼
              dedup similarity check
                         ▼
              italian-proofreader + LanguageTool
                         ▼
              page-checker text-only (no fetch)
                         ▼
              lexicon-suggester (4-gram 3+ cross-page → alternative)
                         ▼
              report markdown + JSON
```

## Comandi

Auto-detect (raccomandato):

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --path "work/x or Y"
```

Override esplicito:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster xy
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster pvo
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster all
```

Cartella custom (fallback site):

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster site --root work/export-sito
```

Con URL live:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster site --page-check-url https://www.papernest.it/offerte-luce/
```

### Auto-rewrite (opt-in — motore = agente host)

Differenzia automaticamente le pagine di un fornitore finché ogni coppia scende
sotto soglia (0.15 Jaccard). Lo script è LLM-free: la prosa la scrive l'agente
host (Claude/GPT/Gemini) via handoff JSON. **Default OFF.**

```bash
# 1. avvia: audit + primo task
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster pvo --path "work/pag-verticali-offerte/fornitori-vert/iren" \
  --auto-rewrite --fornitore iren

# 2. LOOP (agente host): leggi .tmp/rewrite_task.json → scrivi .tmp/rewrite_response.json
#    → apply → ripeti finché "next": false
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py apply --fornitore iren
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py prepare --fornitore iren
# ... (apply/prepare alternati) ...

# 3. report finale
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py report --fornitore iren
```

**Regole per l'agente in `rewrite_response.json`** (una entry per `node_key`):
- Mantieni invariati: prezzi, `€/kWh`, `€/Smc`, `%`, codici ARERA, `$IT_NRJ_*$`, `href` dei link, nomi fornitori.
- Conserva i tag inline (`<strong>`, `<a href>`); riscrivi solo il testo.
- Spezza i `forbidden_ngrams`; diverdi da `anchor_reference_text`; registro "tu".
- Nodi che droppano un token protetto vengono **rifiutati** da `apply` (riprova all'iterazione dopo).

Anchor (pagina intatta) scelta per priorità SEO da `sub-skills/pvo/autorewrite-config.yaml`.
Backup originali in `.stash-backup/auto-rewrite/<data>/<fornitore>/<asse>/`. Cap `max_iter` poi best-effort + WARN.

Bootstrap iniziale lexicon (one-shot):

```bash
python3 skills/content-dedup-cluster-kit/scripts/bootstrap_lexicon.py
```

## Output

### File

- Report markdown: `reports/content-dedup-cluster-kit-YYYY-MM-DD.md`
- JSON interno: stdout dei checker, sintetizzato dal router

### Sezioni report markdown

1. **Sintesi** — verdetto per cluster + counter
2. **Regola editoriale comune** — guardrail invariabili
3. **Lexicon Suggestions** — per pagina, top-3 N-grammi ripetuti con alternative concrete dal DB (riga origine inclusa)
4. **LanguageTool Findings** — per pagina, top-3 finding più severi + counter aggregato
5. **Italian Proofreader QA** — accenti/registro come oggi
6. **Page Checker Gate** — text-only, MANUAL_REQUIRED se manca URL

### Output Contract (JSON top-level)

```json
{
  "cluster": "xy",
  "verdict": "FAIL|WARN|PASS",
  "pairs": [...],
  "violations": [...],
  "lexicon_suggestions": [
    {
      "ngram": "prezzo bloccato per",
      "occurrences": 4,
      "pages": ["enel-vs-iren.html", "edison-vs-eni.html"],
      "alternatives": ["prezzo garantito per", "tariffa fissa per", "costo immutato per"],
      "source": "lexicon-xy.md:24"
    }
  ],
  "languagetool_findings": [
    {
      "page": "enel-vs-iren.html",
      "line": 42,
      "rule_id": "AGREEMENT_SENT_START",
      "category": "GRAMMAR",
      "severity": "blocking",
      "message": "Concordanza soggetto-verbo errata",
      "replacements": ["..."]
    }
  ],
  "italian_proofreader": {...},
  "page_checker": {...}
}
```

## QA Gates

| Check | Target |
|---|---|
| Text 4-gram Jaccard | `<= 0.15` |
| Difference | `>= 0.85` |
| Heading sequence | `<= 0.55` |
| Bold similarity | `<= 0.35` |
| Anchor similarity | `<= 0.35` |
| LanguageTool blocking findings (GRAMMAR+TYPOS) | `0` |
| LanguageTool warning findings | report only, no fail |
| Lexicon-suggester 4-gram ripetuti | `0` cross-pagina sopra threshold |
| Italian Proofreader QA | PASS o finding espliciti |
| Page Checker Gate | PASS/WARN/FAIL o MANUAL_REQUIRED se manca URL |

## Architettura interna

```
content-dedup-cluster-kit/
├── SKILL.md                          ← questo file
├── references/
│   ├── lexicon-common.md             ← sinonimi energia base condivisi
│   ├── openers-common.md             ← aperture H2 alternative base
│   ├── clusters.md                   ← mappa cluster (legacy, in uso)
│   ├── italian-proofreader.md        ← reference proofreader (legacy)
│   └── page-checker.md               ← reference page-checker (legacy)
├── sub-skills/
│   ├── xy/
│   │   ├── SKILL.md                  ← spec sub-skill x-or-y
│   │   ├── lexicon-xy.md             ← delta lessicale comparativi
│   │   └── openers-xy.md             ← H2 aperture x-or-y
│   ├── pvo/
│   │   ├── SKILL.md                  ← spec sub-skill verticali offerte
│   │   ├── lexicon-pvo.md            ← delta lessicale verticali
│   │   └── openers-pvo.md            ← H2 aperture verticali
│   └── site/
│       └── SKILL.md                  ← spec fallback generico
├── scripts/
│   ├── run_content_dedup_cluster.py  ← router auto-detect path-based
│   ├── check_xy_similarity.py        ← checker xy (esistente)
│   ├── check_pvo_similarity.py      ← checker pvo (esistente)
│   ├── check_site_similarity.py      ← checker site (esistente)
│   ├── proofread_output.py           ← proofreader leggero (esistente)
│   ├── page_checker_gate.py          ← gate text-only (refactor)
│   ├── languagetool_check.py         ← wrapper LanguageTool locale (nuovo)
│   ├── lexicon_suggester.py          ← detect 4-gram + suggest alternative (nuovo)
│   └── bootstrap_lexicon.py          ← estrazione iniziale DB da corpus Paisa (nuovo)
└── reports/                          ← output finale markdown + JSON
```

## Vedi anche

- ADR architettura: `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md`
- Glossario termini: `CONTEXT.md` (Lexicon, Openers, Page Checker text-only)
- Skill page-checker standalone (3 pilastri completi, con fetch): `work/team-kit/skills/page-checker/`
