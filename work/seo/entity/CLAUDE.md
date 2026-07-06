# CLAUDE.md — progetto `entity`

## Scopo

Ottimizzazione SEO tecnica e semantica di papernest.it. Visione finale: una dashboard
live auto-aggiornante con dati strutturati, codice e backend testati, pubblicabile open
source su GitHub. Il lavoro procede step-by-step.

## Stato

Step corrente: **step 3 — v3 ibrida crawl+CMS, full domain** (current).

- **v3 = current** (default per consumi downstream). Sorgente LINK = Screaming Frog crawl (ground truth), MENTION = CMS body text (WP export). Scope esteso a tutto papernest.it (era solo `/luce-gas/` in v2). Include topic cluster semantici (sentence-transformers + HDBSCAN) e KG entità con `confidence` validato (FP rate 4%, sample 50/3305, seed=42).
- **v2 = audit-only** (NON cancellare, mantenuto come riferimento). Scope `/luce-gas/`, sorgente solo export WP.
- **v1 = storico**, dati in `data/` con suffisso `_v1`.

Pipeline v3 scripts: `10_discover_clusters → 10b_cluster_map_v3 → 11_entity_catalog → 11b_kg_entity_v3 → 12_overview_v3 → 12b_viz_v3 → 13_topic_embeddings → 13b_topic_cluster → 13c_annotate_topic → 14_kg_validation_sample → 14b_kg_validation_aggregate`.

Decisioni: vedi ADR `vault/decisions/2026-05-26_*.md` (3 ADR: three-layer split, linking DB derivato da SF, entity v3 default).

Step futuri: snapshot-diff (al prossimo crawl SF), GSC layer, schema.org, dashboard live.

**HANDOFF 2026-05-29**: design del generatore structured data fatto in sessione grill (14 Tipi di pagina → 8 pattern schema.org, success criterion 50/50 rich+GEO) → **`structured-data-design.md`**. Structured data ora **in PAUSA** (Ale fa analisi dati prima). **Focus prossima sessione = DASHBOARD** (vedi § Dashboard handoff in `structured-data-design.md`). Nuovo termine canonico **"Tipo di pagina"** aggiunto a `CONTEXT.md`.

Contesto storico e decisioni iniziali: vedi `RECAP.md`.

Contesto storico e decisioni iniziali: vedi `RECAP.md`.

## Struttura cartella

```
work/seo/entity/
├── CLAUDE.md            ← questo file
├── RECAP.md             ← storia/contesto
├── export/              ← export grezzo sito (xlsx), robots.txt, sitemap.xml
├── data/                ← input v1 + output JSON pipeline
├── scripts/             ← pipeline v2: 00_parse_export → 01_fornitori_subset → 02_report → 02b_overview → 03_viz, + _lib.py + tests/
├── reports/             ← report markdown findings
├── viz/                 ← visualizzazioni HTML statiche
└── .tmp/                ← checkpoint tra step (non committato)
```

## Convenzioni

- Pipeline di tool numerati (`00_*.py` → `03_*.py`), checkpoint in `.tmp/`.
- Output versionati (`_v1`, `_v2`...) a ogni nuovo export del sito. La pipeline non cambia:
  cambia l'input e si ri-esegue.
- Ogni script: una funzione pura testabile + un `main()` che fa I/O.

## Model-routing

Quale modello usare in base alla task e al consumo di limiti:

| Azione | Consumo | Modello |
|---|---|---|
| Design / brainstorming / review / scrittura codice pipeline | Alto, serve giudizio | Claude Opus / Sonnet |
| Run script + lettura output, edit piccoli | Basso | Claude Sonnet |
| Batch autonomo notturno (crawl, parsing ripetitivo, URL curation) con moderazione umana | Alto volume, basso giudizio | DeepSeek v4 Flash |
| Ragionamento pesante / second opinion / task complessi mirati | Variabile | ChatGPT 5.5 |

Caveat: **DeepSeek NON per classificazione/labeling** (mislabel storico 67-96%) — sì per
crawl, URL curation, batch deterministico. Moderazione umana sempre sull'output notturno.

## Limit-guard

Prima di ogni task pesante (stima >~15 tool call, crawl batch, parsing di molti file,
generazione lunga, pipeline multi-step lunga): **fermarsi, avvisare Alessandro, raccomandare
il modello** in base alla task (tabella sopra). Alessandro è su Claude Pro (non Max) —
limiti stretti.
